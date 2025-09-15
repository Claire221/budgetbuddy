# myapp/management/commands/create_recurring_payments.py
from django.core.management.base import BaseCommand
from budgetbuddy.models import PaymentCategory, PaymentMethod
from django.contrib.auth.models import User
from django.core.management.base import BaseCommand
from django.utils import timezone

from ...models import Payment
from ...utils import create_recurring_payment

class Command(BaseCommand):
    help = 'Populates PaymentCategory and PaymentMethod with default data'

    def create_default_categories(self):
        categories = [
            {'name': 'Wages', 'description': 'Wages from work'},
            {'name': 'Groceries', 'description': 'Expenses related to food and household items'},
            {'name': 'Utilities', 'description': 'Expenses for electricity, water, gas, etc.'},
            {'name': 'Rent', 'description': 'Monthly rent payments'},
            {'name': 'Transport', 'description': 'Expenses for commuting and travel'},
            {'name': 'Entertainment', 'description': 'Expenses for leisure and hobbies'},
        ]

        for category in categories:
            PaymentCategory.objects.get_or_create(
                name=category['name'],
                description=category['description']
            )
            self.stdout.write(self.style.SUCCESS(f'Category "{category["name"]}" added or exists already.'))

    def create_default_payment_methods(self):
        payment_methods = [
            {'name': 'Credit Card', 'description': 'Payments made via credit card'},
            {'name': 'Debit Card', 'description': 'Payments made via debit card'},
            {'name': 'Cash', 'description': 'Cash payments'},
            {'name': 'Bank Transfer', 'description': 'Payments made through bank transfer'},
            {'name': 'PayPal', 'description': 'Online payments through PayPal'},
        ]

        for method in payment_methods:
            PaymentMethod.objects.get_or_create(
                name=method['name'],
                description=method['description']
            )
            self.stdout.write(self.style.SUCCESS(f'Method "{method["name"]}" added or exists already.'))

    def recurring_payments(self, *args, **options):
        today = timezone.now().date()
        payments = Payment.objects.filter(recurring=True)

        for payment in payments:
            if payment.recurring_payment_start_date <= today:
                create_recurring_payment(payment)

    def handle(self, *args, **kwargs):
        self.create_default_categories()
        self.create_default_payment_methods()
        self.recurring_payments()