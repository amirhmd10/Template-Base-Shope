from django.db.models.signals import post_save
from django.dispatch import receiver
from django.contrib.auth import get_user_model
from .models import Profile

User = get_user_model()


@receiver(post_save, sender=User)
def create_profile(sender, instance, created, **kwargs):
    """ایجاد پروفایل به صورت خودکار هنگام ایجاد کاربر جدید"""
    if created:
        Profile.objects.create(user=instance, pk=instance.pk)

@receiver(post_save, sender=User)
def save_profile(sender, instance, **kwargs):
    """ذخیره پروفایل هنگام ذخیره کاربر"""
    instance.profile.save()