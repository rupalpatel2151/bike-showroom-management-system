#!/bin/bash
echo "============================================"
echo "  BikeShop Pro - Setup Script"
echo "============================================"

# Check Python
if ! command -v python3 &> /dev/null; then
    echo "❌ Python3 not found. Please install Python 3.8+"
    exit 1
fi

echo "✅ Python found: $(python3 --version)"

# Create virtual environment
echo ""
echo "📦 Creating virtual environment..."
python3 -m venv venv

# Activate
source venv/bin/activate

# Install dependencies
echo ""
echo "📥 Installing dependencies..."
pip install -r requirements.txt

# Run migrations
echo ""
echo "🗄️  Running database migrations..."
python manage.py makemigrations
python manage.py migrate

# Seed data
echo ""
echo "🌱 Seeding sample data..."
python manage.py seed_data

# Create media directory
mkdir -p media/bikes

echo ""
echo "============================================"
echo "  ✅ Setup Complete!"
echo "============================================"
echo ""
echo "  To start the server:"
echo "  source venv/bin/activate"
echo "  python manage.py runserver"
echo ""
echo "  Then open: http://127.0.0.1:8000"
echo ""
echo "  Login credentials:"
echo "  Admin:  admin / admin123"
echo "  Staff:  staff / staff123"
echo "============================================"
