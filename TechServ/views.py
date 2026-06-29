from django.shortcuts import render, get_object_or_404, redirect
from django.http import HttpResponse, JsonResponse
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import models
from django.db.models import Count, Q
from django.utils import timezone
from .models import Client, Device, Order, ServiceRecord, OrderStatusHistory, UserProfile
from .forms import ClientForm, DeviceForm, OrderForm, OrderStatusForm, ServiceRecordForm, UserRegistrationForm
from .decorators import role_required, permission_required


# ==================== КЛИЕНТЫ ====================

@login_required
@permission_required('view_clients')
def clients_list(request):
    """Список клиентов"""
    clients = Client.objects.all().annotate(devices_count=Count('devices'))
    return render(request, 'TechServ/clients.html', {'clients': clients})


@login_required
@permission_required('view_clients')
def client_detail(request, client_id):
    """Детальная информация о клиенте"""
    client = get_object_or_404(Client, id=client_id)
    return render(request, 'TechServ/client_detail.html', {'client': client})


@login_required
@permission_required('edit_clients')
def client_create(request):
    """Создание нового клиента"""
    if request.method == 'POST':
        form = ClientForm(request.POST)
        if form.is_valid():
            client = form.save()
            messages.success(request, f'Клиент {client} успешно создан!')
            return redirect('client_detail', client_id=client.id)
    else:
        form = ClientForm()

    return render(request, 'TechServ/client_form.html', {'form': form, 'title': 'Добавить клиента'})


@login_required
@permission_required('edit_clients')
def client_edit(request, client_id):
    """Редактирование клиента"""
    client = get_object_or_404(Client, id=client_id)

    if request.method == 'POST':
        form = ClientForm(request.POST, instance=client)
        if form.is_valid():
            form.save()
            messages.success(request, f'Клиент {client} успешно обновлен!')
            return redirect('client_detail', client_id=client.id)
    else:
        form = ClientForm(instance=client)

    return render(request, 'TechServ/client_form.html',
                  {'form': form, 'title': 'Редактировать клиента', 'client': client})


@login_required
@permission_required('delete_clients')
def client_delete(request, client_id):
    """Удаление клиента"""
    client = get_object_or_404(Client, id=client_id)

    if request.method == 'POST':
        client_name = str(client)
        client.delete()
        messages.success(request, f'Клиент {client_name} успешно удален!')
        return redirect('clients')

    return render(request, 'TechServ/client_confirm_delete.html', {'client': client})


# ==================== УСТРОЙСТВА ====================

@login_required
@permission_required('view_devices')
def devices_list(request):
    """Список устройств"""
    devices = Device.objects.all().select_related('client')
    return render(request, 'TechServ/devices.html', {'devices': devices})


@login_required
@permission_required('view_devices')
def device_detail(request, device_id):
    """Детальная информация об устройстве"""
    device = get_object_or_404(Device, id=device_id)
    return render(request, 'TechServ/device_detail.html', {'device': device})


@login_required
@permission_required('edit_devices')
def device_create(request):
    """Создание нового устройства"""
    if request.method == 'POST':
        form = DeviceForm(request.POST, request.FILES)
        if form.is_valid():
            device = form.save()
            messages.success(request, f'Устройство {device} успешно добавлено!')
            return redirect('device_detail', device_id=device.id)
    else:
        form = DeviceForm()
        if request.GET.get('client'):
            form.fields['client'].initial = request.GET.get('client')

    return render(request, 'TechServ/device_form.html', {'form': form, 'title': 'Добавить устройство'})


@login_required
@permission_required('edit_devices')
def device_edit(request, device_id):
    """Редактирование устройства"""
    device = get_object_or_404(Device, id=device_id)

    if request.method == 'POST':
        form = DeviceForm(request.POST, request.FILES, instance=device)
        if form.is_valid():
            form.save()
            messages.success(request, f'Устройство {device} успешно обновлено!')
            return redirect('device_detail', device_id=device.id)
    else:
        form = DeviceForm(instance=device)

    return render(request, 'TechServ/device_form.html',
                  {'form': form, 'title': 'Редактировать устройство', 'device': device})


@login_required
@permission_required('delete_devices')
def device_delete(request, device_id):
    """Удаление устройства"""
    device = get_object_or_404(Device, id=device_id)

    if request.method == 'POST':
        device_name = str(device)
        client_id = device.client.id
        device.delete()
        messages.success(request, f'Устройство {device_name} успешно удалено!')
        return redirect('client_detail', client_id=client_id)

    return render(request, 'TechServ/device_confirm_delete.html', {'device': device})


# ==================== ЗАКАЗЫ ====================

@login_required
@permission_required('view_orders')
def orders_list(request):
    """Список заказов"""
    orders = Order.objects.all().select_related('device', 'device__client', 'master')

    # Фильтрация по статусу
    status_filter = request.GET.get('status')
    if status_filter:
        orders = orders.filter(status=status_filter)

    return render(request, 'TechServ/orders.html', {'orders': orders, 'current_status': status_filter})


@login_required
@permission_required('view_orders')
def order_detail(request, order_id):
    """Детальная информация о заказе"""
    order = get_object_or_404(Order, id=order_id)
    status_history = order.status_history.all()
    services = order.services.all()
    status_form = OrderStatusForm(instance=order)
    service_form = ServiceRecordForm()

    return render(request, 'TechServ/order_detail.html', {
        'order': order,
        'status_history': status_history,
        'services': services,
        'status_form': status_form,
        'service_form': service_form,
    })


@login_required
@permission_required('create_orders')
def order_create(request):
    """Создание нового заказа"""
    if request.method == 'POST':
        form = OrderForm(request.POST)
        if form.is_valid():
            order = form.save(commit=False)
            # Устанавливаем текущего пользователя для истории
            order._current_user = request.user
            order.save()
            messages.success(request, f'Заказ #{order.id} успешно создан!')
            return redirect('order_detail', order_id=order.id)
    else:
        form = OrderForm()
        if request.GET.get('device'):
            form.fields['device'].initial = request.GET.get('device')

    return render(request, 'TechServ/order_form.html', {'form': form, 'title': 'Создать заказ'})


@login_required
@permission_required('edit_orders')
def order_edit(request, order_id):
    """Редактирование заказа"""
    order = get_object_or_404(Order, id=order_id)

    if request.method == 'POST':
        form = OrderForm(request.POST, instance=order)
        if form.is_valid():
            order = form.save(commit=False)
            order._current_user = request.user
            order.save()
            messages.success(request, f'Заказ #{order.id} успешно обновлен!')
            return redirect('order_detail', order_id=order.id)
    else:
        form = OrderForm(instance=order)

    return render(request, 'TechServ/order_form.html', {'form': form, 'title': 'Редактировать заказ', 'order': order})


@login_required
@permission_required('edit_orders')
def order_change_status(request, order_id):
    """Быстрое изменение статуса заказа"""
    if request.method == 'POST':
        order = get_object_or_404(Order, id=order_id)
        form = OrderStatusForm(request.POST, instance=order)

        if form.is_valid():
            order = form.save(commit=False)
            order._current_user = request.user
            order.save()

            messages.success(request, f'Статус заказа #{order.id} изменен на "{order.get_status_display()}"')
            return redirect('order_detail', order_id=order.id)

    return redirect('order_detail', order_id=order_id)


@login_required
@permission_required('delete_orders')
def order_delete(request, order_id):
    """Удаление заказа"""
    order = get_object_or_404(Order, id=order_id)

    if request.method == 'POST':
        order_id_display = order.id
        order.delete()
        messages.success(request, f'Заказ #{order_id_display} успешно удален!')
        return redirect('orders')

    return render(request, 'TechServ/order_confirm_delete.html', {'order': order})


@login_required
@permission_required('add_service_records')
def service_record_add(request, order_id):
    """Добавление записи о выполненных работах"""
    order = get_object_or_404(Order, id=order_id)

    if request.method == 'POST':
        form = ServiceRecordForm(request.POST)
        if form.is_valid():
            service = form.save(commit=False)
            service.order = order
            service.created_by = request.user
            service.save()
            messages.success(request, 'Запись о работе успешно добавлена!')

    return redirect('order_detail', order_id=order.id)


# ==================== ПРОФИЛЬ И РЕГИСТРАЦИЯ ====================

@login_required
def profile_view(request):
    """Страница профиля пользователя"""
    profile, _ = UserProfile.objects.get_or_create(user=request.user)

    if request.method == 'POST':
        user = request.user
        user.first_name = request.POST.get('first_name', '')
        user.last_name = request.POST.get('last_name', '')
        user.email = request.POST.get('email', '')
        user.save()

        profile.phone = request.POST.get('phone', '')
        profile.position = request.POST.get('position', '')
        profile.save()

        messages.success(request, 'Профиль успешно обновлен!')
        return redirect('profile')

    # Статистика для пользователя
    orders_count = Order.objects.filter(master=request.user, status='completed').count()

    # Текущие заказы (в работе у мастера)
    current_orders = Order.objects.filter(
        master=request.user,
        status__in=['diagnostics', 'repair']
    ).count()

    recent_orders = Order.objects.filter(master=request.user)[:5]

    return render(request, 'TechServ/profile.html', {
        'user': request.user,
        'orders_count': orders_count,
        'current_orders': current_orders,
        'recent_orders': recent_orders,
    })


def home(request):
    """Главная страница"""
    # Если пользователь не авторизован, показываем приветственную страницу
    if not request.user.is_authenticated:
        return render(request, 'TechServ/welcome.html')

    profile, _ = UserProfile.objects.get_or_create(user=request.user)

    # Для авторизованных пользователей показываем дашборд
    context = {
        'orders_count': Order.objects.count(),
        'pending_orders': Order.objects.filter(status='pending').count(),
        'diagnostics_orders': Order.objects.filter(status='diagnostics').count(),
        'repair_orders': Order.objects.filter(status='repair').count(),
        'ready_orders': Order.objects.filter(status='ready').count(),
        'completed_orders': Order.objects.filter(status='completed').count(),
        'cancelled_orders': Order.objects.filter(status='cancelled').count(),
        'total_revenue': Order.objects.filter(status='completed').aggregate(total=models.Sum('cost'))['total'] or 0,
        'recent_orders': Order.objects.all()[:5],
        'user_role': profile.role,
    }

    return render(request, 'TechServ/home.html', context)


def register(request):
    """Регистрация нового пользователя"""
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            messages.success(request, f'Аккаунт {user.username} успешно создан! Теперь вы можете войти в систему.')
            return redirect('login')
    else:
        form = UserRegistrationForm()

    return render(request, 'TechServ/register.html', {'form': form})


@login_required
@permission_required('view_orders')
def my_orders(request):
    """Мои заказы (только для мастера)"""
    # Проверяем, что пользователь - мастер
    if not hasattr(request.user, 'profile') or request.user.profile.role != 'master':
        messages.error(request, 'Эта страница доступна только мастерам')
        return redirect('home')

    # Получаем заказы, назначенные на этого мастера
    my_orders_list = Order.objects.filter(
        master=request.user
    ).select_related('device', 'device__client').order_by('-created_at')

    # Разделяем на текущие и выполненные
    current_orders = my_orders_list.filter(status__in=['pending', 'diagnostics', 'repair', 'ready'])
    completed_orders = my_orders_list.filter(status__in=['completed', 'cancelled'])

    # Статистика
    stats = {
        'total': my_orders_list.count(),
        'current': current_orders.count(),
        'completed': completed_orders.count(),
        'diagnostics': my_orders_list.filter(status='diagnostics').count(),
        'repair': my_orders_list.filter(status='repair').count(),
        'ready': my_orders_list.filter(status='ready').count(),
    }

    return render(request, 'TechServ/my_orders.html', {
        'current_orders': current_orders,
        'completed_orders': completed_orders,
        'stats': stats,
    })
