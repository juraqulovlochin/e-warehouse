from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.forms import AuthenticationForm, PasswordResetForm
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.core.mail import send_mail
from django.conf import settings
from django.db.models import Sum, Q
from .forms import CustomUserCreationForm, OrderForm, ProductForm, CategoryForm, UserEditForm, PasswordChangeForm
from .models import CustomUser, Product, Order, Category
from django.shortcuts import render, redirect, get_object_or_404
from .forms import UserEditForm, PasswordChangeForm
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth import update_session_auth_hash
from .models import CustomUser

def admin_or_operator_required(user):
    return user.role in ['admin', 'operator']

def admin_required(user):
    return user.role == 'admin'

def signup(request):
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Ro'yxatdan muvaffaqiyatli o'tdingiz!")
            return redirect('dashboard')
    else:
        form = CustomUserCreationForm()
    return render(request, 'warehouse/signup.html', {'form': form})

def login_view(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, "Muvaffaqiyatli kirdingiz!")
            return redirect('dashboard')
    else:
        form = AuthenticationForm()
    return render(request, 'warehouse/login.html', {'form': form})

def logout_view(request):
    logout(request)
    messages.success(request, "Tizimdan chiqdingiz.")
    return redirect('login')

def password_reset_request(request):
    if request.method == 'POST':
        form = PasswordResetForm(request.POST)
        if form.is_valid():
            email = form.cleaned_data['email']
            try:
                user = CustomUser.objects.get(email=email)
                # Oddiy misol uchun (real loyihada token generatsiya qiling)
                send_mail(
                    'Parolni tiklash',
                    f'Parolni tiklash uchun kod: 123456',  # Haqiqiy loyihada tasodifiy kod
                    settings.DEFAULT_FROM_EMAIL,
                    [email],
                    fail_silently=False,
                )
                messages.success(request, 'Parolni tiklash kodi emailingizga yuborildi.')
                return redirect('login')
            except CustomUser.DoesNotExist:
                messages.error(request, 'Bunday email topilmadi.')
    else:
        form = PasswordResetForm()
    return render(request, 'warehouse/reset.html', {'form': form})

@login_required
def password_change(request):
    if request.method == 'POST':
        form = PasswordChangeForm(user=request.user, data=request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Parol muvaffaqiyatli o'zgartirildi.")
            return redirect('login')
    else:
        form = PasswordChangeForm(user=request.user)
    return render(request, 'warehouse/password_change.html', {'form': form})

@login_required
def dashboard(request):
    if not request.user.is_authenticated:
        return redirect('login')
    if request.user.role == 'admin':
        return render(request, 'warehouse/admin_dashboard.html', {'user': request.user})
    elif request.user.role == 'operator':
        return render(request, 'warehouse/operator_dashboard.html', {'user': request.user})
    else:
        return render(request, 'warehouse/user_dashboard.html', {'user': request.user})

@login_required
@user_passes_test(admin_or_operator_required)
def buyurtma_list(request):
    products = Product.objects.all()
    return render(request, 'warehouse/buyurtma.html', {'products': products})

@login_required
@user_passes_test(admin_or_operator_required)
def buyurtma_import(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    if request.method == 'POST':
        form = OrderForm(request.POST, product=product, order_type='import')
        if form.is_valid():
            order = form.save(commit=False)
            order.product = product
            order.order_type = 'import'
            order.customer = request.user  # Joriy foydalanuvchi
            order.save()
            messages.success(request, "Import muvaffaqiyatli amalga oshirildi!")
            return redirect('kirim_chiqim')
    else:
        form = OrderForm(product=product, order_type='import')
    return render(request, 'warehouse/buyurtma_import.html', {'form': form, 'product': product})

@login_required
@user_passes_test(admin_or_operator_required)
def buyurtma_export(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    if request.method == 'POST':
        form = OrderForm(request.POST, product=product, order_type='export')
        if form.is_valid():
            order = form.save(commit=False)
            order.product = product
            order.order_type = 'export'
            order.customer = request.user  # Joriy foydalanuvchi
            try:
                order.save()
                messages.success(request, "Export muvaffaqiyatli amalga oshirildi!")
                return redirect('kirim_chiqim')
            except ValueError as e:
                messages.error(request, str(e))
    else:
        form = OrderForm(product=product, order_type='export')
    return render(request, 'warehouse/buyurtma_export.html', {'form': form, 'product': product})

@login_required
def kirim_chiqim(request):
    query = request.GET.get('query', '')
    start_date = request.GET.get('start_date', '')
    end_date = request.GET.get('end_date', '')
    orders = Order.objects.all().order_by('-created_at')
    if request.user.role == 'user':
        orders = orders.filter(customer=request.user)
    if query:
        orders = orders.filter(Q(product__name__icontains=query) | Q(customer__full_name__icontains=query))
    if start_date:
        orders = orders.filter(created_at__gte=start_date)
    if end_date:
        orders = orders.filter(created_at__lte=end_date)
    return render(request, 'warehouse/kirim_chiqim.html', {'orders': orders})

@login_required
@user_passes_test(admin_or_operator_required)
def product_list(request):
    products = Product.objects.all()
    return render(request, 'warehouse/product_list.html', {'products': products})

@login_required
@user_passes_test(admin_or_operator_required)
def product_add(request):
    if request.method == 'POST':
        form = ProductForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Mahsulot muvaffaqiyatli qo\'shildi.')
            return redirect('product_list')
    else:
        form = ProductForm()
    return render(request, 'warehouse/product_add.html', {'form': form})

@login_required
@user_passes_test(admin_or_operator_required)
def product_edit(request, pk):
    product = get_object_or_404(Product, pk=pk)
    if request.method == 'POST':
        form = ProductForm(request.POST, instance=product)
        if form.is_valid():
            form.save()
            messages.success(request, 'Mahsulot muvaffaqiyatli tahrirlandi.')
            return redirect('product_list')
    else:
        form = ProductForm(instance=product)
    return render(request, 'warehouse/product_edit.html', {'form': form})

@login_required
@user_passes_test(admin_or_operator_required)
def product_delete(request, pk):
    product = get_object_or_404(Product, pk=pk)
    product.delete()
    messages.success(request, 'Mahsulot muvaffaqiyatli o\'chirildi.')
    return redirect('product_list')

@login_required
@user_passes_test(admin_required)
def user_list(request):
    users = CustomUser.objects.all()
    return render(request, 'warehouse/user_list.html', {'users': users})

@login_required
@user_passes_test(admin_required)
def user_edit(request, pk):
    user = get_object_or_404(CustomUser, pk=pk)
    if request.method == 'POST':
        form = UserEditForm(request.POST, instance=user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Foydalanuvchi ma\'lumotlari muvaffaqiyatli o\'zgartirildi.')
            return redirect('user_list')
    else:
        form = UserEditForm(instance=user)
    return render(request, 'warehouse/user_edit.html', {'form': form, 'user': user})

@login_required
@user_passes_test(admin_required)
def user_block(request, pk):
    user = get_object_or_404(CustomUser, pk=pk)
    user.is_active = not user.is_active
    user.save()
    status = 'aktivlashtirildi' if user.is_active else 'bloklandi'
    messages.success(request, f'Foydalanuvchi {status}.')
    return redirect('user_list')

@login_required
@user_passes_test(admin_or_operator_required)
def category_list(request):
    categories = Category.objects.all()
    return render(request, 'warehouse/category_list.html', {'categories': categories})

@login_required
@user_passes_test(admin_or_operator_required)
def category_add(request):
    if request.method == 'POST':
        form = CategoryForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Kategoriya muvaffaqiyatli qo\'shildi.')
            return redirect('category_list')
    else:
        form = CategoryForm()
    return render(request, 'warehouse/category_add.html', {'form': form})

@login_required
@user_passes_test(admin_or_operator_required)
def category_edit(request, pk):
    category = get_object_or_404(Category, pk=pk)
    if request.method == 'POST':
        form = CategoryForm(request.POST, instance=category)
        if form.is_valid():
            form.save()
            messages.success(request, 'Kategoriya muvaffaqiyatli tahrirlandi.')
            return redirect('category_list')
    else:
        form = CategoryForm(instance=category)
    return render(request, 'warehouse/category_edit.html', {'form': form})

@login_required
@user_passes_test(admin_or_operator_required)
def category_delete(request, pk):
    category = get_object_or_404(Category, pk=pk)
    category.delete()
    messages.success(request, 'Kategoriya muvaffaqiyatli o\'chirildi.')
    return redirect('category_list')

@login_required
def reports(request):
    top_product = Order.objects.filter(order_type='export').values('product__name').annotate(total=Sum('quantity')).order_by('-total').first()
    total_import = Order.objects.filter(order_type='import').aggregate(total=Sum('quantity'))['total'] or 0
    total_export = Order.objects.filter(order_type='export').aggregate(total=Sum('quantity'))['total'] or 0
    low_stock = Product.objects.filter(quantity__lt=10)
    products = Product.objects.all()
    labels = [product.name for product in products]
    quantities = [product.quantity for product in products]
    context = {
        'top_product': top_product,
        'total_import': total_import,
        'total_export': total_export,
        'low_stock': low_stock,
        'labels': labels,
        'quantities': quantities,
    }
    return render(request, 'warehouse/reports.html', context)
def home(request):
    return render(request, 'warehouse/home.html')


@login_required
def settings(request):
    if request.method == 'POST':
        # Profilni tahrirlash formasi
        user_form = UserEditForm(request.POST, instance=request.user)
        # Parolni o'zgartirish formasi
        password_form = PasswordChangeForm(request.user, request.POST)

        if 'update_profile' in request.POST and user_form.is_valid():
            user_form.save()
            messages.success(request, "Profilingiz muvaffaqiyatli yangilandi!")
            return redirect('settings')
        elif 'change_password' in request.POST and password_form.is_valid():
            user = password_form.save()
            # Parol o'zgartirilgandan so'ng foydalanuvchini tizimga qayta kiritish
            update_session_auth_hash(request, user)
            messages.success(request, "Parolingiz muvaffaqiyatli o'zgartirildi!")
            return redirect('settings')
        else:
            messages.error(request, "Forma xatosi: Iltimos, ma'lumotlarni to'g'ri kiriting.")
    else:
        user_form = UserEditForm(instance=request.user)
        password_form = PasswordChangeForm(user=request.user)

    return render(request, 'warehouse/settings.html', {
        'user_form': user_form,
        'password_form': password_form
    })