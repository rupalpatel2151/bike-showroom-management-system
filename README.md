# BikeShop Pro v2 — Django Bikeshowroom Management System

## New in v2
- Purchase Price & Selling Price per bike
- Auto profit/loss calculation on every sale
- Profit preview in real-time when creating a sale
- Profit margin shown in bike list & detail
- Monthly & yearly profit/loss breakdown in reports
- Color-coded profit/loss rows in reports table
- Revenue + Cost + Profit/Loss chart in reports

## Quick Setup

```bash
# Linux / Mac
chmod +x setup.sh && ./setup.sh

# Manual
python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
python manage.py makemigrations
python manage.py migrate
python manage.py seed_data
python manage.py runserver
```

Open: http://127.0.0.1:8000  
Admin: admin / admin123  
Staff: staff / staff123

## How Profit is Calculated

  Profit = (Selling Price × Quantity) − (Purchase Price × Quantity) − Discount

- Purchase price is **snapshotted** at the time of sale (so future price changes don't alter historical profit)
- Visible on: Sale list, Sale detail, Bike detail, Dashboard chart, Reports

## Features

| Module | What's included |
|--------|----------------|
| Auth | Login, Signup, Logout, Password validation |
| Dashboard | Revenue + Profit chart, Recent sales with profit column |
| Bikes | CRUD with Purchase Price, Selling Price, Margin % |
| Customers | CRUD, purchase history |
| Sales | New sale with live profit preview, bill generation, stock auto-decrease |
| Payments | Partial/full payment tracking |
| Invoice | Printable tax bill |
| Reports | Monthly table, Yearly summary, Top bikes with profit, Charts |
| Admin | Full Django admin panel |
