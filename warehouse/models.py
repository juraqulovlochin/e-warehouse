from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.db import models
from phonenumber_field.modelfields import PhoneNumberField

class CustomUserManager(BaseUserManager):
    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError('Email majburiy!')
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('role', 'admin')
        return self.create_user(email, password, **extra_fields)

class CustomUser(AbstractUser):
    username = None
    ROLE_CHOICES = (
        ('admin', 'Admin'),
        ('operator', 'Operator'),
        ('user', 'Oddiy foydalanuvchi'),
    )
    full_name = models.CharField(max_length=100)
    phone = PhoneNumberField(blank=True, null=True)
    email = models.EmailField(unique=True)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='user')

    objects = CustomUserManager()
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['full_name']

    def __str__(self):
        return self.full_name

class Category(models.Model):
    name = models.CharField(max_length=100)

    def __str__(self):
        return self.name

class Product(models.Model):
    UNIT_CHOICES = (
        ('kg', 'Kilogramm'),
        ('l', 'Litr'),
        ('pcs', 'Dona'),
    )
    name = models.CharField(max_length=100)
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='products')
    expiry_date = models.DateField(blank=True, null=True)
    quantity = models.FloatField(default=0)
    unit = models.CharField(max_length=10, choices=UNIT_CHOICES)
    price = models.DecimalField(max_digits=10, decimal_places=2)

    def __str__(self):
        return f"{self.name} ({self.quantity} {self.unit})"

class Order(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Kutilmoqda'),
        ('completed', 'Yakunlangan'),
        ('cancelled', 'Bekor qilingan'),
    ]
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    ORDER_TYPE_CHOICES = [('import', 'Import'), ('export', 'Export')]
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    customer = models.ForeignKey(CustomUser, on_delete=models.CASCADE)  # UserProfile o'rniga CustomUser
    quantity = models.FloatField()
    order_type = models.CharField(max_length=10, choices=ORDER_TYPE_CHOICES)
    created_at = models.DateTimeField(auto_now_add=True)
    report = models.TextField(blank=True)

    def save(self, *args, **kwargs):
        if self.order_type == 'import':
            self.product.quantity += self.quantity
        elif self.order_type == 'export':
            if self.product.quantity < self.quantity:
                raise ValueError("Mahsulot soni yetarli emas!")
            self.product.quantity -= self.quantity
        self.product.save()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.order_type} - {self.product.name} ({self.customer.full_name})"