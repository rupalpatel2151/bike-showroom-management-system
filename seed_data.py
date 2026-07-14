from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from core.models import Bike, Customer, Sale
from django.utils import timezone
from decimal import Decimal
import random


class Command(BaseCommand):
    help = 'Seeds the database with sample data for testing'

    def handle(self, *args, **options):
        self.stdout.write('Seeding database...')

        if not User.objects.filter(username='admin').exists():
            User.objects.create_superuser('admin', 'admin@bikeshop.com', 'admin123')
            self.stdout.write(self.style.SUCCESS('Admin user created (admin / admin123)'))

        if not User.objects.filter(username='staff').exists():
            User.objects.create_user('staff', 'staff@bikeshop.com', 'staff123',
                                     first_name='John', last_name='Doe')
            self.stdout.write(self.style.SUCCESS('Staff user created (staff / staff123)'))

        bikes_data = [
            {'name': 'Splendor Plus', 'company': 'Hero',   'model': 'IBS',     'year': 2024, 'purchase_price': 62000,  'price': 72000,  'stock': 8,  'engine_cc': 97,  'color': 'Black',                'condition': 'new'},
            {'name': 'CB Shine',      'company': 'Honda',  'model': 'SP',      'year': 2024, 'purchase_price': 69000,  'price': 80000,  'stock': 5,  'engine_cc': 124, 'color': 'Red',                  'condition': 'new'},
            {'name': 'Pulsar 150',    'company': 'Bajaj',  'model': 'NS150',   'year': 2023, 'purchase_price': 90000,  'price': 105000, 'stock': 4,  'engine_cc': 150, 'color': 'Blue',                 'condition': 'new'},
            {'name': 'FZ-S V3',       'company': 'Yamaha', 'model': 'FI V3',   'year': 2024, 'purchase_price': 105000, 'price': 120000, 'stock': 3,  'engine_cc': 149, 'color': 'Matte Black',          'condition': 'new'},
            {'name': 'Apache RTR 160','company': 'TVS',    'model': '4V',      'year': 2023, 'purchase_price': 98000,  'price': 115000, 'stock': 6,  'engine_cc': 159, 'color': 'White',                'condition': 'new'},
            {'name': 'Dio',           'company': 'Honda',  'model': 'OBD2',    'year': 2024, 'purchase_price': 63000,  'price': 74000,  'stock': 7,  'engine_cc': 110, 'color': 'Pearl Sparkling Orange','condition': 'new'},
            {'name': 'Activa 6G',     'company': 'Honda',  'model': 'BS6',     'year': 2023, 'purchase_price': 67000,  'price': 78000,  'stock': 10, 'engine_cc': 109, 'color': 'Pearl White',          'condition': 'new'},
            {'name': 'Duke 200',      'company': 'KTM',    'model': '200 Duke','year': 2023, 'purchase_price': 175000, 'price': 195000, 'stock': 2,  'engine_cc': 199, 'color': 'Orange',               'condition': 'new'},
        ]
        bikes = []
        for b in bikes_data:
            bike, created = Bike.objects.get_or_create(
                name=b['name'], company=b['company'], defaults=b
            )
            bikes.append(bike)
            if created:
                self.stdout.write(f"  Added bike: {bike}")

        customers_data = [
            {'name': 'Raj Patel',    'phone': '9876543210', 'email': 'raj@email.com',    'address': '12 MG Road',       'city': 'Vadodara'},
            {'name': 'Priya Shah',   'phone': '9876543211', 'email': 'priya@email.com',  'address': '45 Station Road',  'city': 'Surat'},
            {'name': 'Amit Kumar',   'phone': '9876543212', 'email': 'amit@email.com',   'address': '78 Ring Road',     'city': 'Ahmedabad'},
            {'name': 'Sunita Verma', 'phone': '9876543213', 'email': 'sunita@email.com', 'address': '23 Gandhi Nagar',  'city': 'Rajkot'},
            {'name': 'Vikram Singh', 'phone': '9876543214', 'email': '',                 'address': '56 Nehru Chowk',   'city': 'Vadodara'},
        ]
        customers = []
        for c in customers_data:
            customer, created = Customer.objects.get_or_create(phone=c['phone'], defaults=c)
            customers.append(customer)
            if created:
                self.stdout.write(f"  Added customer: {customer}")

        admin_user = User.objects.get(username='admin')
        pairs = list(zip(customers, bikes[:5]))
        for i, (customer, bike) in enumerate(pairs):
            sale_date = timezone.now() - timezone.timedelta(days=i * 35 + random.randint(1, 15))
            if not Sale.objects.filter(customer=customer, bike=bike).exists():
                discount = Decimal(random.choice([0, 1000, 2000]))
                sale = Sale(
                    customer=customer, bike=bike,
                    quantity=1,
                    unit_price=bike.price,
                    purchase_price_at_sale=bike.purchase_price,
                    discount=discount,
                    payment_method=random.choice(['cash', 'upi', 'card', 'emi']),
                    payment_status='paid',
                    sale_date=sale_date,
                    sold_by=admin_user,
                )
                sale.amount_paid = (bike.price * 1) - discount
                sale.save()
                bike.stock = max(0, bike.stock - 1)
                bike.save()
                self.stdout.write(f"  Sale: {sale.bill_number} | Profit: Rs.{sale.profit}")

        self.stdout.write(self.style.SUCCESS('\nDatabase seeded!'))
        self.stdout.write('  URL:   http://127.0.0.1:8000/login/')
        self.stdout.write('  Admin: http://127.0.0.1:8000/admin/')
        self.stdout.write('  Login: admin / admin123')
