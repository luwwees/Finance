from django.shortcuts import render, redirect
from django.views.generic import ListView, CreateView, DeleteView, UpdateView, FormView
from django.db.models import Sum
from .models import Transaction
from django.urls import reverse_lazy
from django.contrib.auth.views import LoginView, LogoutView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.decorators import login_required


class UserLogoutView(LogoutView):
    template_name = 'base/logout.html' 
    

class UserLoginView(LoginView):
    redirect_authenticated_user = True
    template_name = 'base/login.html'
    next_page = 'home'

class UserRegisterView(FormView):
    template_name = 'base/register.html'
    form_class = UserCreationForm
    success_url = reverse_lazy('login')

    def form_valid(self, form):
        user = form.save()
        return super(UserRegisterView, self).form_valid(form)

    def get(self, *args, **kwargs):
        if self.request.user.is_authenticated:
            return redirect('home')
        return super(UserRegisterView, self).get(*args, **kwargs)
    

@login_required
def home(request): #mostly copilot 
    transactions = Transaction.objects.filter(user=request.user)
    context = {}
    # Calculate total income
    total_income = transactions.filter(
        transaction_type=Transaction.TransactionType.INCOME
    ).aggregate(total=Sum('amount'))['total'] or 0
    
    # Calculate total expenses  
    total_expenses = transactions.filter(
        transaction_type=Transaction.TransactionType.EXPENSE
    ).aggregate(total=Sum('amount'))['total'] or 0
    
    # Calculate balance
    balance = total_income - total_expenses
    
    # Chart data for pie chart (Income vs Expenses)
    chart_labels = ['Income', 'Expenses']
    chart_data = [float(total_income), float(total_expenses)]
    chart_colors = ['#28a745', '#dc3545']  # Green for income, Red for expenses
    
    # Monthly data for line chart (last 6 months)
    from django.utils import timezone
    from datetime import timedelta
    import calendar
    
    monthly_data = []
    monthly_labels = []
    
    for i in range(6):
        date = timezone.now() - timedelta(days=30*i)
        month_start = date.replace(day=1)
        month_end = (month_start + timedelta(days=32)).replace(day=1) - timedelta(days=1)
        
        month_transactions = transactions.filter(date__range=[month_start, month_end])
        month_income = month_transactions.filter(
            transaction_type=Transaction.TransactionType.INCOME
        ).aggregate(total=Sum('amount'))['total'] or 0
        month_expenses = month_transactions.filter(
            transaction_type=Transaction.TransactionType.EXPENSE
        ).aggregate(total=Sum('amount'))['total'] or 0
        
        monthly_data.insert(0, float(month_income - month_expenses))
        monthly_labels.insert(0, calendar.month_name[date.month][:3])
    
    # Add to context
    context.update({
        'total_income': total_income,
        'total_expenses': total_expenses,
        'balance': balance,
        'chart_labels': chart_labels,
        'chart_data': chart_data,
        'chart_colors': chart_colors,
        'monthly_data': monthly_data,
        'monthly_labels': monthly_labels,
        'transactions': transactions[:5],  # Recent 5 transactions for display
    })
    # had some changes where I created two views for transactions and tinamad na gumawa ng logic so copy paste from baba
    return render(request, 'base/index.html', context)

class TransactionListView(LoginRequiredMixin,ListView):
    model = Transaction
    context_object_name = 'transactions'
    template_name = 'base/transactions.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        # Get transactions for the current user only
        transactions = Transaction.objects.filter(user=self.request.user)
        
        # Calculate total income
        total_income = transactions.filter(
            transaction_type=Transaction.TransactionType.INCOME
        ).aggregate(total=Sum('amount'))['total'] or 0
        
        # Calculate total expenses  
        total_expenses = transactions.filter(
            transaction_type=Transaction.TransactionType.EXPENSE
        ).aggregate(total=Sum('amount'))['total'] or 0
        
        # Calculate balance
        balance = total_income - total_expenses
        
        # Add to context
        context.update({
            'total_income': total_income,
            'total_expenses': total_expenses,
            'balance': balance,
        })
        # by copilot 
        return context
    def get_queryset(self):
            return Transaction.objects.filter(user=self.request.user)
    
class TransactionCreateView(LoginRequiredMixin,CreateView):
    model = Transaction
    template_name = 'base/add.html'
    fields = ['description','transaction_type','amount', 'date']
    def form_valid(self, form):
        form.instance.user = self.request.user
        return super().form_valid(form)
    success_url = reverse_lazy('home')

class TransactionDeleteView(LoginRequiredMixin,DeleteView):
    model = Transaction
    context_object_name = 'transaction'
    success_url = reverse_lazy('transactions-view')

class TransactionUpdateView(LoginRequiredMixin,UpdateView):
    model = Transaction
    fields = ['description','transaction_type','amount', 'date']
    success_url = reverse_lazy('transactions-view')


