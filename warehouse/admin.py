from django.contrib import admin
from .models import CustomUser, Product, Category, Order

@admin.register(CustomUser)
class CustomUserAdmin(admin.ModelAdmin):
    list_display = ['email', 'full_name', 'phone', 'role', 'is_active']
    list_filter = ['role', 'is_active']
    search_fields = ['email', 'full_name']

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ['name', 'category', 'quantity', 'unit', 'price', 'expiry_date']
    list_filter = ['category', 'unit']
    search_fields = ['name']

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name']
    search_fields = ['name']

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ['id', 'product', 'customer', 'quantity', 'order_type', 'created_at']
    list_filter = ['order_type', 'created_at']
    search_fields = ['product__name', 'customer__full_name']