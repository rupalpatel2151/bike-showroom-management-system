from django.urls import path
from . import views

urlpatterns = [
    # Auth
    path('', views.login_view, name='home'),
    path('login/', views.login_view, name='login'),
    path('signup/', views.signup_view, name='signup'),
    path('logout/', views.logout_view, name='logout'),

    # Dashboard
    path('dashboard/', views.dashboard, name='dashboard'),

    # Bikes
    path('bikes/', views.bike_list, name='bike_list'),
    path('bikes/add/', views.bike_add, name='bike_add'),
    path('bikes/<int:pk>/', views.bike_detail, name='bike_detail'),
    path('bikes/<int:pk>/edit/', views.bike_edit, name='bike_edit'),
    path('bikes/<int:pk>/delete/', views.bike_delete, name='bike_delete'),

    # Customers
    path('customers/', views.customer_list, name='customer_list'),
    path('customers/add/', views.customer_add, name='customer_add'),
    path('customers/<int:pk>/', views.customer_detail, name='customer_detail'),
    path('customers/<int:pk>/edit/', views.customer_edit, name='customer_edit'),
    path('customers/<int:pk>/delete/', views.customer_delete, name='customer_delete'),

    # Sales
    path('sales/', views.sale_list, name='sale_list'),
    path('sales/add/', views.sale_add, name='sale_add'),
    path('sales/<int:pk>/', views.sale_detail, name='sale_detail'),
    path('sales/<int:pk>/bill/', views.sale_bill, name='sale_bill'),
    path('sales/<int:pk>/delete/', views.sale_delete, name='sale_delete'),
    path('sales/<int:sale_pk>/payment/', views.add_payment, name='add_payment'),

    # Reports
    path('reports/', views.reports, name='reports'),

    # AJAX
    path('api/bike/<int:pk>/price/', views.get_bike_price, name='get_bike_price'),
]
