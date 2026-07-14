from django.contrib import admin
from .models import Bike, Customer, Sale, Payment


@admin.register(Bike)
class BikeAdmin(admin.ModelAdmin):
    list_display = ['name', 'company', 'model', 'year', 'purchase_price', 'price', 'margin', 'stock', 'condition', 'is_available']
    list_filter = ['company', 'condition', 'year']
    search_fields = ['name', 'company', 'model']
    list_editable = ['stock', 'price', 'purchase_price']
    ordering = ['-created_at']

    def margin(self, obj):
        return f"Rs.{obj.margin} ({obj.margin_percent}%)"
    margin.short_description = 'Profit Margin'


@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    list_display = ['name', 'phone', 'email', 'city', 'total_purchases', 'created_at']
    search_fields = ['name', 'phone', 'email']
    list_filter = ['city']
    ordering = ['-created_at']


class PaymentInline(admin.TabularInline):
    model = Payment
    extra = 0


@admin.register(Sale)
class SaleAdmin(admin.ModelAdmin):
    list_display = ['bill_number', 'customer', 'bike', 'quantity', 'total_amount',
                    'profit', 'payment_method', 'payment_status', 'sale_date']
    list_filter = ['payment_method', 'payment_status', 'sale_date']
    search_fields = ['bill_number', 'customer__name', 'bike__name']
    ordering = ['-sale_date']
    inlines = [PaymentInline]
    readonly_fields = ['bill_number', 'total_amount', 'profit', 'purchase_price_at_sale']


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ['sale', 'amount', 'payment_method', 'payment_date']
    list_filter = ['payment_method']
    ordering = ['-payment_date']


admin.site.site_header = "Bikeshowroom Admin"
admin.site.site_title = "Bikeshowroom"
admin.site.index_title = "Bikeshowroom  Management system "
