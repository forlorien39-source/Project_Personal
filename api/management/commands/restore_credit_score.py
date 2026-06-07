from django.core.management.base import BaseCommand
from api.models import User


class Command(BaseCommand):
    help = '每日恢复用户信用分，每天增加1分直至满分100分'

    def handle(self, *args, **options):
        # 获取所有信用分低于100的用户
        users_to_update = User.objects.filter(credit_score__lt=100)
        
        updated_count = 0
        for user in users_to_update:
            user.credit_score = min(100, user.credit_score + 1)
            user.save()
            updated_count += 1
        
        self.stdout.write(
            self.style.SUCCESS(
                f'成功恢复 {updated_count} 个用户的信用分'
            )
        )
