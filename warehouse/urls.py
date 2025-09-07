from django.contrib import admin
from django.urls import path
from warehouse import views

urlpatterns = [
    path('', views.home, name='home'),
    path('signup/', views.signup, name='signup'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('reset-password/', views.password_reset_request, name='password_reset'),
    path('password-change/', views.password_change, name='password_change'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('buyurtma/', views.buyurtma_list, name='buyurtma'),
    path('buyurtma/import/<int:product_id>/', views.buyurtma_import, name='buyurtma_import'),
    path('buyurtma/export/<int:product_id>/', views.buyurtma_export, name='buyurtma_export'),
    path('kirim-chiqim/', views.kirim_chiqim, name='kirim_chiqim'),
    path('products/', views.product_list, name='product_list'),
    path('products/add/', views.product_add, name='product_add'),
    path('settings/', views.settings, name='settings'),
    path('products/edit/<int:pk>/', views.product_edit, name='product_edit'),
    path('products/delete/<int:pk>/', views.product_delete, name='product_delete'),
    path('users/', views.user_list, name='user_list'),
    path('users/edit/<int:pk>/', views.user_edit, name='user_edit'),
    path('users/block/<int:pk>/', views.user_block, name='user_block'),
    path('categories/', views.category_list, name='category_list'),
    path('categories/add/', views.category_add, name='category_add'),
    path('categories/edit/<int:pk>/', views.category_edit, name='category_edit'),
    path('categories/delete/<int:pk>/', views.category_delete, name='category_delete'),
    path('reports/', views.reports, name='reports'),
]
