#!/bin/bash
# deploy.sh - Production deployment script

set -e  # Exit on any error

echo "🚀 Starting Fifto Analyzer Deployment..."

# Check if .env file exists
if [ ! -f .env ]; then
    echo "❌ Error: .env file not found!"
    echo "Please copy .env.example to .env and configure your settings"
    exit 1
fi

# Load environment variables
source .env

# Validate required environment variables
if [ -z "$SECRET_KEY" ]; then
    echo "❌ Error: SECRET_KEY not set in .env"
    exit 1
fi

if [ -z "$DHAN_CLIENT_ID" ] || [ -z "$DHAN_ACCESS_TOKEN" ]; then
    echo "⚠️  Warning: DhanHQ API credentials not set"
fi

echo "✅ Environment variables validated"

# Create necessary directories
mkdir -p logs staticfiles media

echo "✅ Directories created"

# Install Python dependencies
if [ -f requirements.txt ]; then
    pip install -r requirements.txt
    echo "✅ Python dependencies installed"
else
    echo "⚠️  Warning: requirements.txt not found"
fi

# Run Django commands
echo "🔄 Running Django migrations..."
python manage.py migrate

echo "🔄 Collecting static files..."
python manage.py collectstatic --noinput

echo "🔄 Running Django system checks..."
python manage.py check --deploy

# Create superuser if not exists (optional)
if [ "$CREATE_SUPERUSER" = "true" ]; then
    echo "👤 Creating superuser..."
    python manage.py shell << EOF
from django.contrib.auth import get_user_model
User = get_user_model()
if not User.objects.filter(username='admin').exists():
    User.objects.create_superuser('admin', 'admin@example.com', 'admin123')
    print('Superuser created: admin/admin123')
else:
    print('Superuser already exists')
EOF
fi

# Set proper file permissions
chmod -R 755 staticfiles/
chmod -R 755 media/
chmod -R 755 logs/

echo "✅ File permissions set"

# Security check
echo "🔒 Running security checks..."
python manage.py check --deploy > security_check.log 2>&1 || true

if grep -q "ERROR" security_check.log; then
    echo "❌ Security errors found! Check security_check.log"
    cat security_check.log
    exit 1
else
    echo "✅ Security checks passed"
fi

echo ""
echo "🎉 Deployment completed successfully!"
echo ""
echo "📋 Next steps:"
echo "1. Start the server: python manage.py runserver"
echo "2. Or configure with Gunicorn/uWSGI for production"
echo "3. Set up reverse proxy (nginx) if needed"
echo "4. Configure SSL certificates"
echo "5. Set up monitoring and logging"
echo ""
echo "📊 Application URLs:"
echo "- Main app: http://localhost:8000/"
echo "- Admin panel: http://localhost:8000/admin/"
echo ""

# Cleanup
rm -f security_check.log

echo "🔐 Security recommendations:"
echo "- Ensure DEBUG=False in production"
echo "- Use HTTPS in production"
echo "- Regularly rotate API keys"
echo "- Monitor logs for suspicious activity"
echo "- Keep dependencies updated"
