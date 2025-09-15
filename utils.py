from datetime import timedelta
from django.utils import timezone
from django.db.models import Sum
from django.utils import timezone
from datetime import timedelta
from decimal import Decimal 

from .models import Payment

def adjust_balance(bank_account, payment):
    print("adjust_balance")
    if payment.payment_type == "deposit":
        print("deposit")
        bank_account.account_balance += payment.payment_amount
    elif payment.payment_type == "withdrawal":
        print("withdrawal")
        bank_account.account_balance -= payment.payment_amount
    bank_account.save()

def setup_payment(payment, user):
    print("setup_payment")

    bank_account = payment.bank_account

    if payment.status == "completed":
        adjust_balance(bank_account, payment)

    if payment.recurring:
        create_recurring_payment(payment)
    payment.user = user
    payment.save()
    return payment

def create_recurring_payment(payment):
    next_payment_date = get_next_payment_date(payment)

    if next_payment_date:  
        new_payment = Payment(
            user=payment.user,
            bank_account=payment.bank_account,
            payment_amount=payment.payment_amount,
            recurring=True,
            recurring_payment_frequency=payment.recurring_payment_frequency,
            recurring_payment_start_date=next_payment_date, 
            recurring_payment_end_date=payment.recurring_payment_end_date,
            category=payment.category,
            payment_method=payment.payment_method,
            payment_type=payment.payment_type,
            note=payment.note,
            status='pending',  # Set status to pending or adjust based on logic
        )
        new_payment.save()  
        adjust_balance(payment.bank_account, new_payment) 

def get_next_payment_date(payment):
    today = timezone.now().date()


    if payment.recurring_payment_frequency == 'monthly':
        next_payment_date = payment.recurring_payment_start_date + timedelta(days=30)
    elif payment.recurring_payment_frequency == 'weekly':
        next_payment_date = payment.recurring_payment_start_date + timedelta(weeks=1)
    elif payment.recurring_payment_frequency == 'yearly':
        next_payment_date = payment.recurring_payment_start_date + timedelta(days=365)
    else:
        return None  


    if payment.recurring_payment_end_date and next_payment_date > payment.recurring_payment_end_date:
        return None 

    return next_payment_date


def expenses_breakdown(user, bank_account):
    today = timezone.now().date()
    first_day_of_month = today.replace(day=1)
    last_day_of_month = (first_day_of_month + timedelta(days=32)).replace(day=1) - timedelta(days=1)
    print("user", user)
    user_payments_by_category = bank_account.payments.filter(
        user=user,
        payment_date__range=(first_day_of_month, last_day_of_month)
    ).values('category__name').annotate(total=Sum('payment_amount'))

    payments_all = bank_account.payments.filter(user=user)
    print("All payments count:", payments_all.count())
    print("All payments dates:", list(payments_all.values_list('payment_date', flat=True)))

    categories = []
    amounts = []

    for payment in user_payments_by_category:
        print("1")
        if payment['category__name']:
            print("true")
            categories.append(payment['category__name'])
            amounts.append(float(payment['total']))
        else:
            categories = None
            amounts = None
    print("user_payments_by_category", user_payments_by_category)
    print("Final categories:", categories) 
    print("Final amounts:", amounts)  # Debugging output
    print("first_day_of_month", first_day_of_month)
    print("last_day_of_month", last_day_of_month)


    context = {
        'categories': categories,
        'amounts': amounts,
    }
    
    return context