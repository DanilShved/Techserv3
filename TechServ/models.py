from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from django.db.models.signals import post_save
from django.dispatch import receiver


class Client(models.Model):
    """Модель клиента"""
    last_name = models.CharField(max_length=50, verbose_name='Фамилия')
    first_name = models.CharField(max_length=50, verbose_name='Имя')
    patronymic = models.CharField(max_length=50, blank=True, verbose_name='Отчество')
    phone = models.CharField(max_length=20, verbose_name='Телефон')
    email = models.EmailField(blank=True, verbose_name='Email')
    address = models.TextField(blank=True, verbose_name='Адрес')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата регистрации')

    class Meta:
        verbose_name = 'Клиент'
        verbose_name_plural = 'Клиенты'
        ordering = ['last_name', 'first_name']

    def __str__(self):
        return f"{self.last_name} {self.first_name} {self.patronymic}".strip()


class Device(models.Model):
    """Модель устройства"""
    DEVICE_TYPES = [
        ('laptop', 'Ноутбук'),
        ('desktop', 'Компьютер'),
        ('phone', 'Смартфон'),
        ('tablet', 'Планшет'),
        ('printer', 'Принтер'),
        ('other', 'Другое'),
    ]

    # Существующие поля...
    client = models.ForeignKey(Client, on_delete=models.CASCADE, related_name='devices', verbose_name='Клиент')
    device_type = models.CharField(max_length=20, choices=DEVICE_TYPES, verbose_name='Тип устройства')
    brand = models.CharField(max_length=50, verbose_name='Бренд')
    model = models.CharField(max_length=100, verbose_name='Модель')
    serial_number = models.CharField(max_length=100, blank=True, verbose_name='Серийный номер')
    description = models.TextField(verbose_name='Описание проблемы')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата приема')

    # Добавляем поле для изображения
    image = models.ImageField(upload_to='device_images/', blank=True, null=True, verbose_name='Изображение устройства')

    class Meta:
        verbose_name = 'Устройство'
        verbose_name_plural = 'Устройства'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.get_device_type_display()} {self.brand} {self.model} - {self.client}"

    def get_image_url(self):
        """Возвращает класс иконки Bootstrap для устройства"""
        icons = {
            'laptop': 'bi-laptop',
            'desktop': 'bi-pc-display',
            'phone': 'bi-phone',
            'tablet': 'bi-tablet',
            'printer': 'bi-printer',
            'other': 'bi-device-ssd'
        }
        return icons.get(self.device_type, 'bi-device-ssd')


class Order(models.Model):
    """Модель заказа/ремонта"""
    STATUS_CHOICES = [
        ('pending', 'В ожидании'),
        ('diagnostics', 'На диагностике'),
        ('repair', 'В ремонте'),
        ('ready', 'Готов к выдаче'),
        ('completed', 'Выдан'),
        ('cancelled', 'Отменен'),
    ]

    STATUS_COLORS = {
        'pending': 'warning',
        'diagnostics': 'info',
        'repair': 'primary',
        'ready': 'success',
        'completed': 'secondary',
        'cancelled': 'danger',
    }

    STATUS_ICONS = {
        'pending': 'bi-hourglass-split',
        'diagnostics': 'bi-search',
        'repair': 'bi-wrench',
        'ready': 'bi-check-circle',
        'completed': 'bi-archive',
        'cancelled': 'bi-x-circle',
    }

    device = models.ForeignKey(Device, on_delete=models.CASCADE, related_name='orders', verbose_name='Устройство')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending', verbose_name='Статус')
    master = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='orders_handled',
                               verbose_name='Мастер')
    problem_description = models.TextField(verbose_name='Описание проблемы')
    diagnostics_result = models.TextField(blank=True, verbose_name='Результат диагностики')
    repair_notes = models.TextField(blank=True, verbose_name='Заметки по ремонту')
    cost = models.DecimalField(max_digits=10, decimal_places=2, default=0, verbose_name='Стоимость')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата создания')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Дата обновления')
    completed_at = models.DateTimeField(null=True, blank=True, verbose_name='Дата завершения')

    class Meta:
        verbose_name = 'Заказ'
        verbose_name_plural = 'Заказы'
        ordering = ['-created_at']

    def __str__(self):
        return f"Заказ #{self.id} - {self.device}"

    def get_status_color(self):
        return self.STATUS_COLORS.get(self.status, 'secondary')

    def get_status_icon(self):
        return self.STATUS_ICONS.get(self.status, 'bi-question-circle')

    def save(self, *args, **kwargs):
        # Сохраняем старый статус перед обновлением
        if self.pk:
            old_status = Order.objects.filter(pk=self.pk).values_list('status', flat=True).first()
            status_changed = old_status != self.status
        else:
            status_changed = True
            old_status = None

        # Если статус меняется на 'completed', устанавливаем дату завершения
        if self.status == 'completed' and not self.completed_at:
            self.completed_at = timezone.now()
        elif self.status != 'completed':
            self.completed_at = None

        super().save(*args, **kwargs)

        # Создаем запись в истории статусов, если статус изменился
        if status_changed:
            OrderStatusHistory.objects.create(
                order=self,
                old_status=old_status,
                new_status=self.status,
                changed_by=getattr(self, '_current_user', None)
            )

    def get_status_badge(self):
        """Возвращает HTML код бейджа статуса"""
        return f'<span class="badge bg-{self.get_status_color()}"><i class="{self.get_status_icon()}"></i> {self.get_status_display()}</span>'


class OrderStatusHistory(models.Model):
    """История изменения статусов заказа"""
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='status_history', verbose_name='Заказ')
    old_status = models.CharField(max_length=20, null=True, blank=True, verbose_name='Старый статус')
    new_status = models.CharField(max_length=20, verbose_name='Новый статус')
    changed_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата изменения')
    changed_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, verbose_name='Кто изменил')

    class Meta:
        verbose_name = 'История статуса'
        verbose_name_plural = 'История статусов'
        ordering = ['-changed_at']

    def __str__(self):
        old = dict(Order.STATUS_CHOICES).get(self.old_status, 'Новый заказ') if self.old_status else 'Новый заказ'
        new = dict(Order.STATUS_CHOICES).get(self.new_status)
        return f"Заказ #{self.order.id}: {old} → {new}"

    def get_old_status_display(self):
        if self.old_status:
            return dict(Order.STATUS_CHOICES).get(self.old_status, self.old_status)
        return 'Создание заказа'


class ServiceRecord(models.Model):
    """Модель записи о выполненных работах"""
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='services', verbose_name='Заказ')
    description = models.TextField(verbose_name='Описание работы')
    parts_used = models.TextField(blank=True, verbose_name='Использованные запчасти')
    labor_hours = models.DecimalField(max_digits=5, decimal_places=2, default=0, verbose_name='Часы работы')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата')
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='service_records',
                                   verbose_name='Кто выполнил')

    class Meta:
        verbose_name = 'Запись о работе'
        verbose_name_plural = 'Записи о работах'
        ordering = ['-created_at']

    def __str__(self):
        return f"Работа по заказу #{self.order.id} - {self.created_at.strftime('%d.%m.%Y')}"


class UserProfile(models.Model):
    """Расширение профиля пользователя"""
    ROLE_CHOICES = [
        ('admin', 'Администратор'),
        ('master', 'Мастер'),
        ('manager', 'Менеджер'),
        ('viewer', 'Наблюдатель'),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='viewer', verbose_name='Роль')
    phone = models.CharField(max_length=20, blank=True, verbose_name='Телефон')
    position = models.CharField(max_length=100, blank=True, verbose_name='Должность')
    avatar = models.ImageField(upload_to='avatars/', blank=True, null=True, verbose_name='Аватар')

    class Meta:
        verbose_name = 'Профиль пользователя'
        verbose_name_plural = 'Профили пользователей'

    def __str__(self):
        return f"{self.user.get_full_name() or self.user.username} - {self.get_role_display()}"

    def has_permission(self, permission):
        """Проверка прав доступа"""
        aliases = {
            'add_service_record': 'add_service_records',
            'view_only': 'view_clients',
            'view_all': 'view_orders',
        }
        permission = aliases.get(permission, permission)

        if self.role == 'admin':
            return True
        elif self.role == 'master':
            allowed_permissions = [
                'view_orders',
                'edit_orders',
                'create_orders',
                'add_service_records',
                'view_devices',
                'edit_devices',
            ]
            return permission in allowed_permissions
        elif self.role == 'manager':
            return permission in [
                'view_clients',
                'edit_clients',
                'delete_clients',
                'view_devices',
                'edit_devices',
                'delete_devices',
                'view_orders',
                'edit_orders',
                'create_orders',
                'delete_orders',
                'add_service_records',
            ]
        elif self.role == 'viewer':
            return permission in ['view_clients', 'view_devices', 'view_orders']
        return False


# Сигналы для автоматического создания профиля при создании пользователя
@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    if created:
        UserProfile.objects.get_or_create(user=instance)


@receiver(post_save, sender=User)
def save_user_profile(sender, instance, **kwargs):
    profile, _ = UserProfile.objects.get_or_create(user=instance)
    profile.save()
