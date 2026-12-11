# Generated for the Fitness Club project.
import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models

class Migration(migrations.Migration):
    initial = True
    dependencies = [migrations.swappable_dependency(settings.AUTH_USER_MODEL)]
    operations = [
        migrations.CreateModel(
            name="Training",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("title", models.CharField(max_length=150, verbose_name="Название")),
                ("direction", models.CharField(max_length=100, verbose_name="Направление")),
                ("trainer_name", models.CharField(max_length=120, verbose_name="Тренер")),
                ("starts_at", models.DateTimeField(verbose_name="Дата и время начала")),
                ("available_places", models.PositiveIntegerField(default=0, verbose_name="Свободные места")),
            ],
            options={"verbose_name": "Тренировка", "verbose_name_plural": "Тренировки", "ordering": ["starts_at"]},
        ),
        migrations.CreateModel(
            name="Booking",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("comment", models.TextField(blank=True, verbose_name="Комментарий для тренера")),
                ("created_at", models.DateTimeField(auto_now_add=True, verbose_name="Дата создания")),
                ("status", models.CharField(choices=[("active", "Активна"), ("cancelled", "Отменена")], default="active", max_length=12, verbose_name="Статус")),
                ("training", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="bookings", to="bookings.training", verbose_name="Тренировка")),
                ("user", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="training_bookings", to=settings.AUTH_USER_MODEL, verbose_name="Пользователь")),
            ],
            options={"verbose_name": "Запись", "verbose_name_plural": "Записи", "ordering": ["-created_at"]},
        ),
        migrations.AddConstraint(
            model_name="booking",
            constraint=models.UniqueConstraint(condition=models.Q(("status", "active")), fields=("training", "user"), name="unique_active_booking_per_user_training"),
        ),
    ]
