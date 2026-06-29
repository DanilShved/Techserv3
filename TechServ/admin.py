from django.contrib import admin
from .models import Client, Device, Order, ServiceRecord

@admin.register(Client)
class ClientAdmin(admin.ModelAdmin):
    list_display = ['last_name', 'first_name', 'phone', 'created_at']
    search_fields = ['last_name', 'first_name', 'phone']
    list_filter = ['created_at']

@admin.register(Device)
class DeviceAdmin(admin.ModelAdmin):
    list_display = ['client', 'device_type', 'brand', 'model', 'created_at']
    search_fields = ['client__last_name', 'brand', 'model', 'serial_number']
    list_filter = ['device_type', 'created_at']

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ['id', 'device', 'status', 'master', 'cost', 'created_at']
    search_fields = ['device__client__last_name', 'device__brand', 'device__model']
    list_filter = ['status', 'created_at', 'master']
    date_hierarchy = 'created_at'

@admin.register(ServiceRecord)
class ServiceRecordAdmin(admin.ModelAdmin):
    list_display = ['order', 'created_at', 'created_by', 'labor_hours']
    list_filter = ['created_at']