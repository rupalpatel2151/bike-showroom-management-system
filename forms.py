from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth.models import User
from .models import Bike, Customer, Sale, Payment


class LoginForm(AuthenticationForm):
    username = forms.CharField(widget=forms.TextInput(attrs={
        'class': 'form-control', 'placeholder': 'Username', 'autofocus': True
    }))
    password = forms.CharField(widget=forms.PasswordInput(attrs={
        'class': 'form-control', 'placeholder': 'Password'
    }))


class SignupForm(UserCreationForm):
    email = forms.EmailField(required=True, widget=forms.EmailInput(attrs={
        'class': 'form-control', 'placeholder': 'Email'
    }))
    first_name = forms.CharField(required=True, widget=forms.TextInput(attrs={
        'class': 'form-control', 'placeholder': 'First Name'
    }))
    last_name = forms.CharField(required=True, widget=forms.TextInput(attrs={
        'class': 'form-control', 'placeholder': 'Last Name'
    }))

    class Meta:
        model = User
        fields = ('username', 'first_name', 'last_name', 'email', 'password1', 'password2')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.setdefault('class', 'form-control')


class BikeForm(forms.ModelForm):
    class Meta:
        model = Bike
        fields = ['name', 'company', 'model', 'year', 'purchase_price', 'price',
                  'stock', 'condition', 'color', 'engine_cc', 'description', 'image']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Bike Name'}),
            'company': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Honda, Bajaj'}),
            'model': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. CBR150'}),
            'year': forms.NumberInput(attrs={'class': 'form-control', 'min': 2000, 'max': 2030}),
            'purchase_price': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': '0.00', 'id': 'id_purchase_price'}),
            'price': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': '0.00', 'id': 'id_selling_price'}),
            'stock': forms.NumberInput(attrs={'class': 'form-control', 'min': 0}),
            'condition': forms.Select(attrs={'class': 'form-select'}),
            'color': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Red, Black'}),
            'engine_cc': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'e.g. 150'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'image': forms.FileInput(attrs={'class': 'form-control'}),
        }

    def clean(self):
        cleaned_data = super().clean()
        purchase_price = cleaned_data.get('purchase_price')
        selling_price = cleaned_data.get('price')
        if purchase_price and selling_price:
            if purchase_price < 0:
                self.add_error('purchase_price', 'Purchase price cannot be negative.')
            if selling_price < 0:
                self.add_error('price', 'Selling price cannot be negative.')
        return cleaned_data


class CustomerForm(forms.ModelForm):
    class Meta:
        model = Customer
        fields = ['name', 'phone', 'email', 'address', 'city', 'id_proof']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Full Name'}),
            'phone': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '10-digit phone'}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'email@example.com'}),
            'address': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
            'city': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'City'}),
            'id_proof': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Aadhar/PAN number'}),
        }


class SaleForm(forms.ModelForm):
    class Meta:
        model = Sale
        fields = ['customer', 'bike', 'quantity', 'unit_price', 'discount',
                  'payment_method', 'payment_status', 'amount_paid', 'notes']
        widgets = {
            'customer': forms.Select(attrs={'class': 'form-select'}),
            'bike': forms.Select(attrs={'class': 'form-select', 'id': 'id_bike'}),
            'quantity': forms.NumberInput(attrs={'class': 'form-control', 'min': 1, 'value': 1}),
            'unit_price': forms.NumberInput(attrs={'class': 'form-control', 'id': 'id_unit_price'}),
            'discount': forms.NumberInput(attrs={'class': 'form-control', 'value': 0}),
            'payment_method': forms.Select(attrs={'class': 'form-select'}),
            'payment_status': forms.Select(attrs={'class': 'form-select'}),
            'amount_paid': forms.NumberInput(attrs={'class': 'form-control'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['bike'].queryset = Bike.objects.filter(stock__gt=0)

    def clean(self):
        cleaned_data = super().clean()
        bike = cleaned_data.get('bike')
        quantity = cleaned_data.get('quantity')
        if bike and quantity:
            if quantity > bike.stock:
                raise forms.ValidationError(
                    f"Only {bike.stock} unit(s) of {bike.name} available in stock."
                )
        return cleaned_data


class PaymentForm(forms.ModelForm):
    class Meta:
        model = Payment
        fields = ['amount', 'payment_method', 'reference_number', 'notes']
        widgets = {
            'amount': forms.NumberInput(attrs={'class': 'form-control'}),
            'payment_method': forms.Select(attrs={'class': 'form-select'}),
            'reference_number': forms.TextInput(attrs={'class': 'form-control'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
        }
