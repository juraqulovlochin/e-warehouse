from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import Product
from django.core.mail import send_mail
from django.conf import settings

@receiver(post_save, sender=Product)
def low_stock_alert(sender, instance, **kwargs):
    if instance.quantity < 10:
        send_mail(
            'Mahsulot soni kam qoldi',
            f'{instance.name} mahsulotining soni {instance.quantity} {instance.unit} ga tushdi.',
            settings.DEFAULT_FROM_EMAIL,
            [settings.EMAIL_HOST_USER],  # Operator yoki admin emaili
            fail_silently=True,
        )