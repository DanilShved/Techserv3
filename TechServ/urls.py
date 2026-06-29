from django.urls import path
from . import views

urlpatterns = [
    # Главная страница
    path('', views.home, name='home'),

    # Маршруты для клиентов
    path('clients/', views.clients_list, name='clients'),
    path('clients/create/', views.client_create, name='client_create'),
    path('clients/<int:client_id>/', views.client_detail, name='client_detail'),
    path('clients/<int:client_id>/edit/', views.client_edit, name='client_edit'),
    path('clients/<int:client_id>/delete/', views.client_delete, name='client_delete'),

    # Маршруты для устройств
    path('devices/', views.devices_list, name='devices'),
    path('devices/create/', views.device_create, name='device_create'),
    path('devices/<int:device_id>/', views.device_detail, name='device_detail'),
    path('devices/<int:device_id>/edit/', views.device_edit, name='device_edit'),
    path('devices/<int:device_id>/delete/', views.device_delete, name='device_delete'),

    # Маршруты для заказов
    path('orders/', views.orders_list, name='orders'),
    path('orders/create/', views.order_create, name='order_create'),
    path('orders/<int:order_id>/', views.order_detail, name='order_detail'),
    path('orders/<int:order_id>/edit/', views.order_edit, name='order_edit'),
    path('orders/<int:order_id>/delete/', views.order_delete, name='order_delete'),
    path('orders/<int:order_id>/change-status/', views.order_change_status, name='order_change_status'),

    # Маршруты для записей о работах
    path('orders/<int:order_id>/add-service/', views.service_record_add, name='service_record_add'),
    path('my-orders/', views.my_orders, name='my_orders'),
]