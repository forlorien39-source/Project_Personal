from django.core.management.base import BaseCommand
from api.tasks import send_timeout_reminders


class Command(BaseCommand):
    help = '手动发送超时提醒'

    def handle(self, *args, **options):
        result = send_timeout_reminders()
        self.stdout.write(
            self.style.SUCCESS(result)
        )
