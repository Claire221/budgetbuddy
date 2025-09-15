from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate, logout
from django.views.decorators.http import require_POST
from django.views.decorators.cache import never_cache
from django.db.models import Q
from django.utils import timezone

from .forms import UserRegisterForm, UserLoginForm, PaymentCategoryForm, PaymentMethodForm, BankAccountForm, PaymentForm, TransferForm, BankAccountCategoryForm
from .models import PaymentCategory, PaymentMethod, BankAccount, Payment,Transfer, BankAccountCategory
from .utils import setup_payment, expenses_breakdown


# Authentication views
@never_cache
def register(request, template="budgetbuddy/register.html"):
    if request.method == "POST":
        form = UserRegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect("budgetbuddy:home")
    else:
        form = UserRegisterForm()
    return render(request, template, {"form": form,})

@never_cache
def user_login(request, template="budgetbuddy/login.html"):
    if request.method == "POST":
        form = UserLoginForm(data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get("username")
            password = form.cleaned_data.get("password")
            user = authenticate(request, username=username, password=password)
            if user is not None:
                login(request, user)
                return redirect("budgetbuddy:home")
    else:
        form = UserLoginForm()
    return render(request, template, {"form": form})

@never_cache
@require_POST
def user_logout(request):
    print("logout")
    logout(request) 
    return redirect("budgetbuddy:home") 

@never_cache
def home(request, template="budgetbuddy/home.html"):
    print("home")
    if not request.user.is_authenticated:
        print("not authenticated")
        return redirect("budgetbuddy:user_login")
    else: 
        bank_account_categories = BankAccountCategory.objects.filter(user=request.user)
    return render(request, template, {"bank_account_categories":bank_account_categories})
    
    
@never_cache
def add_account_category(request, template="budgetbuddy/add_account_category_form.html"):
    print("add_account_category")
    form = BankAccountCategoryForm(request.POST, initial={"user": request.user})
    if request.method == "POST" and form.is_valid():
        print("add_account_category valid")
        account_cateogry = form.save(commit=False) 
        account_cateogry.user = request.user
        account_cateogry.save() 

        return redirect("budgetbuddy:home") 
    else:
        print("add_account errors")
        print(form.errors)
    return render(request, template, {"form":form})
    

@never_cache
def add_account(request, template="budgetbuddy/add_account_form.html"):
    print("add_account")
    form = BankAccountForm(request.POST, initial={"user": request.user})
    if request.method == "POST" and form.is_valid():
        print("add_account valid")
        account = form.save(commit=False) 
        account.user = request.user
        account.save() 
        
        return redirect("budgetbuddy:home") 
    else:
        print("add_account errors")
        print(form.errors)
    return render(request, template, {"form":form})
    
@never_cache
def view_account(request, bank_account_id, template="budgetbuddy/view_account.html"):
    bank_account = get_object_or_404(BankAccount, id=bank_account_id, user=request.user)
    payments = Payment.objects.filter(
        user=request.user,
        bank_account=bank_account,
        linked_transfer__isnull=True
    )
    breakdown_context = expenses_breakdown(request.user, bank_account)
    withdrawal_bank_account = bank_account
    deposit_bank_account = bank_account

    print("breakdown_context",breakdown_context)
    transfers = Transfer.objects.filter(
        Q(withdrawal_bank_account=withdrawal_bank_account) | Q(deposit_bank_account=deposit_bank_account),
        user=request.user
    )

    context = {
        "bank_account":bank_account, 
        "payments":payments, 
        "breakdown_context": breakdown_context, 
        "transfers":transfers,
    }
    return render(request, template, context)
    
@never_cache
def add_payment(request, template="budgetbuddy/add_payment.html"):
    form = PaymentForm(request.POST, user=request.user)
    if request.method == "POST" and form.is_valid():
        payment = form.save(commit=False) 

        bank_account = payment.bank_account
        
        bank_account.save()
        payment.user = request.user
        payment.save()

        setup_payment(payment, request.user)

        return redirect("budgetbuddy:view_account", bank_account.id) 
    else:
        print("add_payment errors")
        print(form.errors)
    return render(request, template, {"form":form})

@never_cache
@never_cache
def add_transfer(request, template="budgetbuddy/add_transfer.html"):
    form = TransferForm(request.POST, initial={"user": request.user})
    if request.method == "POST" and form.is_valid():
        transfer = form.save(commit=False)

        withdrawal_bank_account = transfer.withdrawal_bank_account
        deposit_bank_account = transfer.deposit_bank_account
        amount = transfer.payment_amount

        # Update balances
        withdrawal_bank_account.account_balance -= amount
        deposit_bank_account.account_balance += amount

        withdrawal_bank_account.save()
        deposit_bank_account.save()

        transfer.user = request.user
        transfer.save()  # ✅ You must save this so it has a valid ID

        # Now it can be safely linked in the Payment objects
        Payment.objects.create(
            user=request.user,
            bank_account=withdrawal_bank_account,
            payment_amount=amount,
            payment_type='withdrawal',
            status='completed',
            payment_date=timezone.now(),
            linked_transfer=transfer,  # ✅ This now works correctly
        )

        Payment.objects.create(
            user=request.user,
            bank_account=deposit_bank_account,
            payment_amount=amount,
            payment_type='deposit',
            status='completed',
            payment_date=timezone.now(),
            linked_transfer=transfer,
        )

        return redirect("budgetbuddy:view_account", withdrawal_bank_account.id)
    else:
        print("add_transfer errors")
        print(form.errors)
    return render(request, template, {"form": form})
