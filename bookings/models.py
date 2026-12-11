from django.conf import settings
from django.db import models

class Training(models.Model):
    title = models.CharField("Название", max_length=150)
    direction = models.CharField("Направление", max_length=100)
    trainer_name = models.CharField("Тренер", max_length=120)
    starts_at = models.DateTimeField("Дата и время начала")
    available_places = models.PositiveIntegerField("Свободные места", default=0)

    class Meta:
        ordering = ["starts_at"]
        verbose_name = "Тренировка"
        verbose_name_plural = "Тренировки"

    def __str__(self):
        return f"{self.title} — {self.starts_at:%d.%m.%Y %H:%M}"

class Booking(models.Model):
    class Status(models.TextChoices):
        ACTIVE = "active", "Активна"
        CANCELLED = "cancelled", "Отменена"

    training = models.ForeignKey(Training, on_delete=models.CASCADE, related_name="bookings", verbose_name="Тренировка")
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="training_bookings", verbose_name="Пользователь")
    comment = models.TextField("Комментарий для тренера", blank=True)
    created_at = models.DateTimeField("Дата создания", auto_now_add=True)
    status = models.CharField("Статус", max_length=12, choices=Status.choices, default=Status.ACTIVE)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Запись"
        verbose_name_plural = "Записи"
        constraints = [
            models.UniqueConstraint(fields=["training", "user"], condition=models.Q(status="active"), name="unique_active_booking_per_user_training")
        ]

    def __str__(self):
        return f"{self.user} — {self.training} ({self.get_status_display()})"
