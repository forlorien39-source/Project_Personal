from django.core.management.base import BaseCommand
from api.tasks import check_timeout_bookings


class Command(BaseCommand):
    help = '手动检查并处理超时预约'

    def handle(self, *args, **options):
        result = check_timeout_bookings()
        self.stdout.write(
            self.style.SUCCESS(result)
        )
