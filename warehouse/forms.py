from django import forms
from django.contrib.auth.forms import PasswordChangeForm as AuthPasswordChangeForm
from .models import CustomUser, Product, Order, Category
from phonenumber_field.formfields import PhoneNumberField

class CustomUserCreationForm(forms.ModelForm):
    password1 = forms.CharField(label='Parol', widget=forms.PasswordInput)
    password2 = forms.CharField(label='Parolni tasdiqlash', widget=forms.PasswordInput)

    class Meta:
        model = CustomUser
        fields = ['full_name', 'email', 'phone', 'password1', 'password2']

    def clean_password2(self):
        password1 = self.cleaned_data.get('password1')
        password2 = self.cleaned_data.get('password2')
        if password1 and password2 and password1 != password2:
            raise forms.ValidationError("Parollar mos kelmaydi")
        return password2

    def save(self, commit=True):
        user = super().save(commit=False)
        user.set_password(self.cleaned_data['password1'])
        if commit:
            user.save()
        return user

class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = ['name', 'category', 'expiry_date', 'quantity', 'unit', 'price']
        widgets = {
            'expiry_date': forms.DateInput(attrs={'type': 'date'}),
        }

class OrderForm(forms.ModelForm):
    customer = forms.ModelChoiceField(queryset=CustomUser.objects.all(), label="Foydalanuvchi (kimdan/kimga)")
    quantity = forms.FloatField(label="Miqdori")

    class Meta:
        model = Order
        fields = ['quantity', 'customer']

    def __init__(self, *args, **kwargs):
        self.product = kwargs.pop('product', None)
        self.order_type = kwargs.pop('order_type', None)
        super().__init__(*args, **kwargs)

class UserEditForm(forms.ModelForm):
    class Meta:
        model = CustomUser
        fields = ['full_name', 'email', 'phone', 'role']

class CategoryForm(forms.ModelForm):
    class Meta:
        model = Category
        fields = ['name']

class PasswordChangeForm(AuthPasswordChangeForm):
    pass