from django.urls import path, include
from .views import TransactionListView, TransactionCreateView, TransactionDeleteView, TransactionUpdateView, UserLoginView, UserLogoutView, UserRegisterView
from . import views

urlpatterns = [
    path('', views.home , name='home'),
    path('transactions/', TransactionListView.as_view(), name='transactions-view'),
    path('add/', TransactionCreateView.as_view(), name='add-transaction'),
    path('delete/<int:pk>', TransactionDeleteView.as_view(), name='delete-transaction'),
    path('update/<int:pk>', TransactionUpdateView.as_view(), name='update-transaction'),
    path('login/', UserLoginView.as_view(), name='login'),
    path('logout/', UserLogoutView.as_view(next_page='login'), name='logout'),
    path('register/', UserRegisterView.as_view(), name='register')
]
