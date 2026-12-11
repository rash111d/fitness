from datetime import timedelta
from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from django.utils import timezone
from bookings.models import Training

class Command(BaseCommand):
    help = "Создаёт двух демонстрационных клиентов и четыре тренировки"

    def handle(self, *args, **options):
        User = get_user_model()
        for username, first_name in [("client1", "Анна"), ("client2", "Иван")]:
            User.objects.get_or_create(username=username, defaults={"first_name": first_name, "email": f"{username}@example.com"})
            user = User.objects.get(username=username)
            user.set_password("Client12345!")
            user.save()
        now = timezone.now()
        samples = [
            ("Прошедшая йога", "Йога", "Елена", now - timedelta(days=1), 0),
            ("Утренняя йога", "Йога", "Елена", now + timedelta(days=1), 1),
            ("Силовая тренировка", "Фитнес", "Максим", now + timedelta(days=2), 3),
            ("Пилатес", "Пилатес", "Мария", now + timedelta(days=3), 8),
        ]
        for title, direction, trainer, starts, places in samples:
            Training.objects.get_or_create(title=title, defaults={
                "direction": direction, "trainer_name": trainer,
                "starts_at": starts, "available_places": places,
            })
        self.stdout.write(self.style.SUCCESS("Готово. Клиенты: client1 / client2, пароль: Client12345!"))
