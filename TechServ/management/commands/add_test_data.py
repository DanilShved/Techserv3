from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from TechServ.models import Client, Device, Order
import random


class Command(BaseCommand):
    help = 'Добавляет тестовые данные'

    def handle(self, *args, **options):
        # Создаем тестовых клиентов
        clients_data = [
            {'last_name': 'Иванов', 'first_name': 'Иван', 'phone': '+7 999 111-22-33', 'email': 'ivanov@mail.ru'},
            {'last_name': 'Петров', 'first_name': 'Петр', 'phone': '+7 999 222-33-44', 'email': 'petrov@mail.ru'},
            {'last_name': 'Сидоров', 'first_name': 'Сидор', 'phone': '+7 999 333-44-55', 'email': 'sidorov@mail.ru'},
            {'last_name': 'Кузнецова', 'first_name': 'Анна', 'phone': '+7 999 444-55-66',
             'email': 'kuznetsova@mail.ru'},
            {'last_name': 'Смирнов', 'first_name': 'Алексей', 'phone': '+7 999 555-66-77', 'email': 'smirnov@mail.ru'},
        ]

        clients = []
        for data in clients_data:
            client, created = Client.objects.get_or_create(
                last_name=data['last_name'],
                first_name=data['first_name'],
                defaults=data
            )
            clients.append(client)
            if created:
                self.stdout.write(f'✅ Создан клиент: {client}')

        # Получаем мастера
        master = User.objects.filter(username='master').first()

        # Создаем тестовые устройства и заказы
        devices_data = [
            {'device_type': 'laptop', 'brand': 'Apple', 'model': 'MacBook Pro', 'description': 'Не включается'},
            {'device_type': 'laptop', 'brand': 'Asus', 'model': 'ZenBook', 'description': 'Греется и выключается'},
            {'device_type': 'phone', 'brand': 'Samsung', 'model': 'Galaxy S21', 'description': 'Разбит экран'},
            {'device_type': 'phone', 'brand': 'Xiaomi', 'model': 'Redmi Note 10', 'description': 'Не заряжается'},
            {'device_type': 'desktop', 'brand': 'HP', 'model': 'Pavilion', 'description': 'Синий экран смерти'},
            {'device_type': 'printer', 'brand': 'Canon', 'model': 'LBP6030', 'description': 'Не печатает'},
        ]

        statuses = ['pending', 'diagnostics', 'repair', 'ready', 'completed']

        for i, device_data in enumerate(devices_data):
            client = clients[i % len(clients)]
            device, created = Device.objects.get_or_create(
                client=client,
                brand=device_data['brand'],
                model=device_data['model'],
                defaults=device_data
            )
            if created:
                self.stdout.write(f'✅ Создано устройство: {device}')

                # Создаем заказ для устройства
                order = Order.objects.create(
                    device=device,
                    status=random.choice(statuses),
                    master=master,
                    problem_description=device_data['description'],
                    cost=random.randint(1000, 10000)
                )
                self.stdout.write(f'✅ Создан заказ #{order.id} для {device}')

        self.stdout.write(self.style.SUCCESS('\n🎉 Тестовые данные успешно добавлены!'))