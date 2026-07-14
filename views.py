from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib import messages
from django.db.models import Sum, Count, Q, Avg
from django.utils import timezone
from django.http import JsonResponse
from datetime import datetime
import calendar

from .models import Bike, Customer, Sale, Payment
from .forms import LoginForm, SignupForm, BikeForm, CustomerForm, SaleForm, PaymentForm


# ─── AUTH ────────────────────────────────────────────────────────────────────

def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    form = LoginForm(request, data=request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.get_user()
        login(request, user)
        messages.success(request, f'Welcome back, {user.get_full_name() or user.username}!')
        return redirect('dashboard')
    return render(request, 'core/login.html', {'form': form})


def signup_view(request):
    form = SignupForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, 'Account created successfully!')
        return redirect('dashboard')
    return render(request, 'core/signup.html', {'form': form})


def logout_view(request):
    logout(request)
    messages.info(request, 'You have been logged out.')
    return redirect('login')


# ─── DASHBOARD ───────────────────────────────────────────────────────────────

@login_required
def dashboard(request):
    total_bikes = Bike.objects.count()
    total_customers = Customer.objects.count()
    total_sales = Sale.objects.count()
    total_revenue = Sale.objects.aggregate(total=Sum('total_amount'))['total'] or 0
    total_profit = Sale.objects.aggregate(total=Sum('profit'))['total'] or 0
    total_loss = Sale.objects.filter(profit__lt=0).aggregate(total=Sum('profit'))['total'] or 0
    available_bikes = Bike.objects.filter(stock__gt=0).count()
    out_of_stock = Bike.objects.filter(stock=0).count()
    recent_sales = Sale.objects.select_related('customer', 'bike').order_by('-sale_date')[:5]
    recent_customers = Customer.objects.order_by('-created_at')[:5]

    current_year = timezone.now().year
    monthly_data = []
    for month in range(1, 13):
        month_sales = Sale.objects.filter(sale_date__year=current_year, sale_date__month=month)
        rev = month_sales.aggregate(total=Sum('total_amount'))['total'] or 0
        prof = month_sales.aggregate(total=Sum('profit'))['total'] or 0
        monthly_data.append({
            'month': calendar.month_abbr[month],
            'revenue': float(rev),
            'profit': float(prof),
            'count': month_sales.count(),
        })

    context = {
        'total_bikes': total_bikes,
        'total_customers': total_customers,
        'total_sales': total_sales,
        'total_revenue': total_revenue,
        'total_profit': total_profit,
        'total_loss': total_loss,
        'available_bikes': available_bikes,
        'out_of_stock': out_of_stock,
        'recent_sales': recent_sales,
        'recent_customers': recent_customers,
        'monthly_data': monthly_data,
    }
    return render(request, 'core/dashboard.html', context)


# ─── BIKES ───────────────────────────────────────────────────────────────────

@login_required
def bike_list(request):
    q = request.GET.get('q', '')
    bikes = Bike.objects.all()
    if q:
        bikes = bikes.filter(Q(name__icontains=q) | Q(company__icontains=q) | Q(model__icontains=q))
    return render(request, 'bikes/list.html', {'bikes': bikes, 'q': q})


@login_required
def bike_detail(request, pk):
    bike = get_object_or_404(Bike, pk=pk)
    sales = Sale.objects.filter(bike=bike).select_related('customer')[:10]
    return render(request, 'bikes/detail.html', {'bike': bike, 'sales': sales})


@login_required
def bike_add(request):
    form = BikeForm(request.POST or None, request.FILES or None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Bike added successfully!')
        return redirect('bike_list')
    return render(request, 'bikes/form.html', {'form': form, 'title': 'Add Bike'})


@login_required
def bike_edit(request, pk):
    bike = get_object_or_404(Bike, pk=pk)
    form = BikeForm(request.POST or None, request.FILES or None, instance=bike)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Bike updated successfully!')
        return redirect('bike_list')
    return render(request, 'bikes/form.html', {'form': form, 'title': 'Edit Bike', 'bike': bike})


@login_required
def bike_delete(request, pk):
    bike = get_object_or_404(Bike, pk=pk)
    if request.method == 'POST':
        bike.delete()
        messages.success(request, 'Bike deleted successfully!')
        return redirect('bike_list')
    return render(request, 'bikes/confirm_delete.html', {'bike': bike})


# ─── CUSTOMERS ───────────────────────────────────────────────────────────────

@login_required
def customer_list(request):
    q = request.GET.get('q', '')
    customers = Customer.objects.all()
    if q:
        customers = customers.filter(Q(name__icontains=q) | Q(phone__icontains=q) | Q(city__icontains=q))
    return render(request, 'customers/list.html', {'customers': customers, 'q': q})


@login_required
def customer_detail(request, pk):
    customer = get_object_or_404(Customer, pk=pk)
    sales = Sale.objects.filter(customer=customer).select_related('bike')
    return render(request, 'customers/detail.html', {'customer': customer, 'sales': sales})


@login_required
def customer_add(request):
    form = CustomerForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Customer added successfully!')
        return redirect('customer_list')
    return render(request, 'customers/form.html', {'form': form, 'title': 'Add Customer'})


@login_required
def customer_edit(request, pk):
    customer = get_object_or_404(Customer, pk=pk)
    form = CustomerForm(request.POST or None, instance=customer)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Customer updated successfully!')
        return redirect('customer_list')
    return render(request, 'customers/form.html', {'form': form, 'title': 'Edit Customer', 'customer': customer})


@login_required
def customer_delete(request, pk):
    customer = get_object_or_404(Customer, pk=pk)
    if request.method == 'POST':
        customer.delete()
        messages.success(request, 'Customer deleted successfully!')
        return redirect('customer_list')
    return render(request, 'customers/confirm_delete.html', {'customer': customer})


# ─── SALES ───────────────────────────────────────────────────────────────────

@login_required
def sale_list(request):
    q = request.GET.get('q', '')
    sales = Sale.objects.select_related('customer', 'bike').all()
    if q:
        sales = sales.filter(
            Q(customer__name__icontains=q) | Q(bike__name__icontains=q) | Q(bill_number__icontains=q)
        )
    return render(request, 'sales/list.html', {'sales': sales, 'q': q})


@login_required
def sale_add(request):
    form = SaleForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        sale = form.save(commit=False)
        sale.sold_by = request.user
        sale.purchase_price_at_sale = sale.bike.purchase_price
        sale.save()
        bike = sale.bike
        bike.stock -= sale.quantity
        bike.save()
        messages.success(request, f'Sale recorded! Bill #{sale.bill_number}')
        return redirect('sale_bill', pk=sale.pk)
    return render(request, 'sales/form.html', {'form': form, 'title': 'New Sale'})


@login_required
def sale_detail(request, pk):
    sale = get_object_or_404(Sale, pk=pk)
    payments = sale.payments.all()
    return render(request, 'sales/detail.html', {'sale': sale, 'payments': payments})


@login_required
def sale_bill(request, pk):
    sale = get_object_or_404(Sale, pk=pk)
    return render(request, 'sales/bill.html', {'sale': sale})


@login_required
def sale_delete(request, pk):
    sale = get_object_or_404(Sale, pk=pk)
    if request.method == 'POST':
        bike = sale.bike
        bike.stock += sale.quantity
        bike.save()
        sale.delete()
        messages.success(request, 'Sale deleted and stock restored.')
        return redirect('sale_list')
    return render(request, 'sales/confirm_delete.html', {'sale': sale})


# ─── PAYMENTS ────────────────────────────────────────────────────────────────

@login_required
def add_payment(request, sale_pk):
    sale = get_object_or_404(Sale, pk=sale_pk)
    form = PaymentForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        payment = form.save(commit=False)
        payment.sale = sale
        payment.save()
        total_paid = sale.payments.aggregate(total=Sum('amount'))['total'] or 0
        sale.amount_paid = total_paid
        if total_paid >= sale.total_amount:
            sale.payment_status = 'paid'
        elif total_paid > 0:
            sale.payment_status = 'partial'
        sale.save()
        messages.success(request, f'Payment of Rs.{payment.amount} recorded!')
        return redirect('sale_detail', pk=sale_pk)
    return render(request, 'sales/payment_form.html', {'form': form, 'sale': sale})


# ─── REPORTS ─────────────────────────────────────────────────────────────────

@login_required
def reports(request):
    current_year = int(request.GET.get('year', timezone.now().year))
    current_month = timezone.now().month

    # Available years for filter
    years = Sale.objects.dates('sale_date', 'year')
    year_list = [y.year for y in years] if years else [current_year]
    if current_year not in year_list:
        year_list.append(current_year)
    year_list = sorted(set(year_list), reverse=True)

    # Overall stats
    total_revenue = Sale.objects.aggregate(total=Sum('total_amount'))['total'] or 0
    total_profit = Sale.objects.aggregate(total=Sum('profit'))['total'] or 0
    total_cost = Sale.objects.aggregate(
        total=Sum('purchase_price_at_sale')
    )['total'] or 0
    total_sales_count = Sale.objects.count()
    total_customers = Customer.objects.count()
    total_bikes_in_stock = Bike.objects.aggregate(total=Sum('stock'))['total'] or 0
    avg_profit_per_sale = Sale.objects.aggregate(avg=Avg('profit'))['avg'] or 0

    # This month
    this_month_qs = Sale.objects.filter(sale_date__year=timezone.now().year, sale_date__month=current_month)
    this_month_revenue = this_month_qs.aggregate(total=Sum('total_amount'))['total'] or 0
    this_month_profit = this_month_qs.aggregate(total=Sum('profit'))['total'] or 0
    this_month_count = this_month_qs.count()

    # Monthly breakdown for selected year
    monthly_breakdown = []
    for month in range(1, 13):
        qs = Sale.objects.filter(sale_date__year=current_year, sale_date__month=month)
        revenue = float(qs.aggregate(total=Sum('total_amount'))['total'] or 0)
        profit = float(qs.aggregate(total=Sum('profit'))['total'] or 0)
        cost = float(qs.aggregate(total=Sum('purchase_price_at_sale'))['total'] or 0)
        count = qs.count()
        monthly_breakdown.append({
            'month': calendar.month_name[month],
            'month_short': calendar.month_abbr[month],
            'revenue': revenue,
            'profit': profit,
            'cost': cost,
            'count': count,
            'is_loss': profit < 0,
        })

    # Yearly summary
    yearly_summary = []
    for yr in year_list:
        qs = Sale.objects.filter(sale_date__year=yr)
        rev = float(qs.aggregate(total=Sum('total_amount'))['total'] or 0)
        prof = float(qs.aggregate(total=Sum('profit'))['total'] or 0)
        yearly_summary.append({'year': yr, 'revenue': rev, 'profit': prof, 'count': qs.count()})

    # Top selling bikes
    top_bikes = Sale.objects.values('bike__name', 'bike__company').annotate(
        total_sold=Sum('quantity'),
        total_revenue=Sum('total_amount'),
        total_profit=Sum('profit'),
    ).order_by('-total_sold')[:5]

    # Top customers
    top_customers = Sale.objects.values('customer__name', 'customer__phone').annotate(
        total_purchases=Count('id'),
        total_spent=Sum('total_amount'),
    ).order_by('-total_spent')[:5]

    # Payment method breakdown
    payment_breakdown = Sale.objects.values('payment_method').annotate(
        count=Count('id'), total=Sum('total_amount')
    ).order_by('-total')

    # Profitable vs loss sales
    profitable_count = Sale.objects.filter(profit__gt=0).count()
    loss_count = Sale.objects.filter(profit__lte=0).count()

    context = {
        'total_revenue': total_revenue,
        'total_profit': total_profit,
        'total_cost': total_cost,
        'total_sales_count': total_sales_count,
        'total_customers': total_customers,
        'total_bikes_in_stock': total_bikes_in_stock,
        'avg_profit_per_sale': avg_profit_per_sale,
        'this_month_revenue': this_month_revenue,
        'this_month_profit': this_month_profit,
        'this_month_count': this_month_count,
        'monthly_breakdown': monthly_breakdown,
        'yearly_summary': yearly_summary,
        'top_bikes': top_bikes,
        'top_customers': top_customers,
        'payment_breakdown': payment_breakdown,
        'current_year': current_year,
        'year_list': year_list,
        'profitable_count': profitable_count,
        'loss_count': loss_count,
    }
    return render(request, 'reports/index.html', context)


# ─── AJAX ────────────────────────────────────────────────────────────────────

@login_required
def get_bike_price(request, pk):
    bike = get_object_or_404(Bike, pk=pk)
    return JsonResponse({
        'price': str(bike.price),
        'purchase_price': str(bike.purchase_price),
        'stock': bike.stock,
        'name': str(bike),
        'margin': str(bike.margin),
        'margin_percent': bike.margin_percent,
    })
