from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import IntegrityError, transaction
from django.db.models import Count, Q, Sum, Avg, Min, Max, F
from django.http import HttpResponseRedirect
from django.shortcuts import get_object_or_404, redirect
from django.utils import timezone
from django.views.generic import ListView, DetailView
from .forms import BookingForm, TrainingFilterForm
from .models import Training, Booking

class TrainingListView(ListView):
    model = Training
    template_name = "bookings/schedule.html"
    context_object_name = "trainings"

    def get_queryset(self):
        qs = Training.objects.filter(starts_at__gt=timezone.now())
        self.form = TrainingFilterForm(self.request.GET or None, directions=Training.objects.values_list("direction", flat=True).distinct().order_by("direction"))
        if self.form.is_valid():
            q = self.form.cleaned_data.get("q")
            direction = self.form.cleaned_data.get("direction")
            if q:
                qs = qs.filter(title__icontains=q)
            if direction:
                qs = qs.filter(direction=direction)
        return qs.annotate(active_bookings=Count("bookings", filter=Q(bookings__status=Booking.Status.ACTIVE))).order_by("starts_at")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        qs = self.object_list
        context["filter_form"] = self.form
        context["summary"] = qs.aggregate(
            training_count=Count("id"), places_sum=Sum("available_places"),
            places_avg=Avg("available_places"), places_min=Min("available_places"),
            places_max=Max("available_places"),
        )
        return context

class TrainingDetailView(DetailView):
    model = Training
    template_name = "bookings/training_detail.html"
    context_object_name = "training"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["booking_form"] = BookingForm()
        context["already_booked"] = self.request.user.is_authenticated and Booking.objects.filter(
            training=self.object, user=self.request.user, status=Booking.Status.ACTIVE
        ).exists()
        return context

@login_required
def create_booking(request, pk):
    training = get_object_or_404(Training, pk=pk)
    if request.method != "POST":
        return redirect("training_detail", pk=pk)
    form = BookingForm(request.POST)
    if not form.is_valid():
        messages.error(request, "Проверьте поле комментария.")
        return redirect("training_detail", pk=pk)
    try:
        with transaction.atomic():
            locked_training = Training.objects.select_for_update().get(pk=pk)
            if locked_training.starts_at <= timezone.now():
                messages.error(request, "Тренировка уже началась или завершилась.")
            elif locked_training.available_places <= 0:
                messages.error(request, "Свободных мест больше нет.")
            elif Booking.objects.filter(training=locked_training, user=request.user, status=Booking.Status.ACTIVE).exists():
                messages.error(request, "У вас уже есть активная запись на эту тренировку.")
            else:
                booking = form.save(commit=False)
                booking.training = locked_training
                booking.user = request.user
                booking.status = Booking.Status.ACTIVE
                booking.save()
                Training.objects.filter(pk=locked_training.pk, available_places__gt=0).update(available_places=F("available_places") - 1)
                messages.success(request, "Вы успешно записались на тренировку!")
    except IntegrityError:
        messages.error(request, "У вас уже есть активная запись на эту тренировку.")
    return redirect("training_detail", pk=pk)

class MyBookingsView(ListView):
    model = Booking
    template_name = "bookings/my_bookings.html"
    context_object_name = "bookings"

    def get_queryset(self):
        return Booking.objects.filter(user=self.request.user).select_related("training")

    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect("login")
        return super().dispatch(request, *args, **kwargs)

@login_required
def cancel_booking(request, pk):
    if request.method != "POST":
        return redirect("my_bookings")
    with transaction.atomic():
        booking = get_object_or_404(Booking.objects.select_for_update().select_related("training"), pk=pk, user=request.user)
        training = Training.objects.select_for_update().get(pk=booking.training_id)
        if booking.status == Booking.Status.ACTIVE and training.starts_at > timezone.now():
            booking.status = Booking.Status.CANCELLED
            booking.save(update_fields=["status"])
            Training.objects.filter(pk=training.pk).update(available_places=F("available_places") + 1)
            messages.success(request, "Запись отменена. Место возвращено в расписание.")
        else:
            messages.info(request, "Эту запись нельзя отменить.")
    return redirect("my_bookings")
