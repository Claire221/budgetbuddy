
from django.urls import path
from . import views

app_name = 'budgetbuddy'

urlpatterns = [
    path('register/',  views.register, name='register'),
    path('login/',  views.user_login, name='user_login'),
    path('logout/', views.user_logout, name='user_logout'),
    path('home/', views.home, name='home'),
    path('add/account/category/', views.add_account_category, name='add_account_category'),
    path('add/account/', views.add_account, name='add_account'),
    path('view/account/<int:bank_account_id>/', views.view_account, name='view_account'),
    path('add/payment/', views.add_payment, name='add_payment'),
    path('add/transfer/', views.add_transfer, name='add_transfer'),
]
