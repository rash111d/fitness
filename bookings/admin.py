from django.contrib import admin
from .models import Training, Booking

@admin.register(Training)
class TrainingAdmin(admin.ModelAdmin):
    list_display = ("title", "direction", "trainer_name", "starts_at", "available_places")
    list_filter = ("direction", "starts_at")
    search_fields = ("title", "trainer_name")

@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ("training", "client_name", "comment", "status", "created_at")
    list_filter = ("training", "status")
    search_fields = ("user__username", "user__first_name", "comment")
    list_select_related = ("training", "user")
    @admin.display(description="Клиент")
    def client_name(self, obj):
        return obj.user.get_full_name() or obj.user.username
