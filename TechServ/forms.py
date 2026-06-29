from django import forms
from .models import Client, Device, Order, ServiceRecord, OrderStatusHistory, UserProfile
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm


class ClientForm(forms.ModelForm):
    """Форма для создания/редактирования клиента"""

    class Meta:
        model = Client
        fields = ['last_name', 'first_name', 'patronymic', 'phone', 'email', 'address']
        widgets = {
            'last_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Введите фамилию'}),
            'first_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Введите имя'}),
            'patronymic': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Введите отчество'}),
            'phone': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '+7 (XXX) XXX-XX-XX'}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'email@example.com'}),
            'address': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Введите адрес'}),
        }
        labels = {
            'last_name': 'Фамилия',
            'first_name': 'Имя',
            'patronymic': 'Отчество',
            'phone': 'Телефон',
            'email': 'Email',
            'address': 'Адрес',
        }


class DeviceForm(forms.ModelForm):
    """Форма для создания/редактирования устройства"""

    class Meta:
        model = Device
        fields = ['client', 'device_type', 'brand', 'model', 'serial_number', 'description', 'image']
        widgets = {
            'client': forms.Select(attrs={'class': 'form-select'}),
            'device_type': forms.Select(attrs={'class': 'form-select'}),
            'brand': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Например: Apple, Samsung, HP'}),
            'model': forms.TextInput(
                attrs={'class': 'form-control', 'placeholder': 'Например: MacBook Pro, Galaxy S21'}),
            'serial_number': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'SN: XXXXXXX'}),
            'description': forms.Textarea(
                attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Опишите проблему'}),
            'image': forms.ClearableFileInput(attrs={'class': 'form-control'}),
        }
        labels = {
            'client': 'Клиент',
            'device_type': 'Тип устройства',
            'brand': 'Бренд',
            'model': 'Модель',
            'serial_number': 'Серийный номер',
            'description': 'Описание проблемы',
            'image': 'Изображение устройства',
        }


class OrderForm(forms.ModelForm):
    """Форма для создания/редактирования заказа"""

    class Meta:
        model = Order
        fields = ['device', 'status', 'master', 'problem_description', 'diagnostics_result', 'repair_notes', 'cost']
        widgets = {
            'device': forms.Select(attrs={'class': 'form-select'}),
            'status': forms.Select(attrs={'class': 'form-select', 'id': 'order_status'}),
            'master': forms.Select(attrs={'class': 'form-select'}),
            'problem_description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'diagnostics_result': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'repair_notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'cost': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
        }


class OrderStatusForm(forms.ModelForm):
    """Форма для быстрого изменения статуса заказа"""
    comment = forms.CharField(widget=forms.Textarea(
        attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Комментарий к изменению статуса (необязательно)'}),
                              required=False, label='Комментарий')

    class Meta:
        model = Order
        fields = ['status', 'diagnostics_result', 'repair_notes', 'cost']
        widgets = {
            'status': forms.Select(attrs={'class': 'form-select', 'id': 'status_select'}),
            'diagnostics_result': forms.Textarea(
                attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Результаты диагностики'}),
            'repair_notes': forms.Textarea(
                attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Что было сделано'}),
            'cost': forms.NumberInput(
                attrs={'class': 'form-control', 'step': '0.01', 'placeholder': 'Стоимость ремонта'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Делаем некоторые поля необязательными в зависимости от статуса
        self.fields['diagnostics_result'].required = False
        self.fields['repair_notes'].required = False
        self.fields['cost'].required = False


class ServiceRecordForm(forms.ModelForm):
    """Форма для добавления записи о выполненных работах"""

    class Meta:
        model = ServiceRecord
        fields = ['description', 'parts_used', 'labor_hours']
        widgets = {
            'description': forms.Textarea(
                attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Что было сделано'}),
            'parts_used': forms.Textarea(
                attrs={'class': 'form-control', 'rows': 2, 'placeholder': 'Какие запчасти использованы'}),
            'labor_hours': forms.NumberInput(
                attrs={'class': 'form-control', 'step': '0.5', 'placeholder': 'Количество часов'}),
        }
        labels = {
            'description': 'Описание работы',
            'parts_used': 'Использованные запчасти',
            'labor_hours': 'Затрачено часов',
        }


class UserRegistrationForm(UserCreationForm):
    """Форма регистрации нового пользователя"""
    email = forms.EmailField(required=True,
                             widget=forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'Email'}))
    first_name = forms.CharField(max_length=30, required=True,
                                 widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Имя'}))
    last_name = forms.CharField(max_length=30, required=True,
                                widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Фамилия'}))
    phone = forms.CharField(max_length=20, required=False, widget=forms.TextInput(
        attrs={'class': 'form-control', 'placeholder': '+7 (XXX) XXX-XX-XX'}))

    class Meta:
        model = User
        fields = ['username', 'first_name', 'last_name', 'email', 'phone', 'password1', 'password2']
        widgets = {
            'username': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Имя пользователя'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['password1'].widget.attrs.update({'class': 'form-control', 'placeholder': 'Пароль'})
        self.fields['password2'].widget.attrs.update({'class': 'form-control', 'placeholder': 'Подтверждение пароля'})

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        user.first_name = self.cleaned_data['first_name']
        user.last_name = self.cleaned_data['last_name']

        if commit:
            user.save()
            profile, _ = UserProfile.objects.get_or_create(user=user)
            profile.role = 'viewer'
            profile.phone = self.cleaned_data.get('phone', '')
            profile.save()
        return user
