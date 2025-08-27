# health_check.py - Application health monitoring

import os
import sys
import django
import json
from datetime import datetime
import requests
import logging

# Setup Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'fifto_project.settings')
django.setup()

from django.conf import settings
from django.core.management import execute_from_command_line
from analyzer.utils import load_settings

def check_database():
    """Check database connectivity"""
    try:
        from django.db import connection
        cursor = connection.cursor()
        cursor.execute("SELECT 1")
        return True, "Database connection successful"
    except Exception as e:
        return False, f"Database error: {e}"

def check_static_files():
    """Check static files configuration"""
    try:
        static_root = settings.STATIC_ROOT
        if not os.path.exists(static_root):
            return False, f"Static root directory not found: {static_root}"
        
        file_count = len([f for f in os.listdir(static_root) if os.path.isfile(os.path.join(static_root, f))])
        return True, f"Static files configured ({file_count} files)"
    except Exception as e:
        return False, f"Static files error: {e}"

def check_logs_directory():
    """Check logs directory"""
    try:
        logs_dir = os.path.join(settings.BASE_DIR, 'logs')
        if not os.path.exists(logs_dir):
            os.makedirs(logs_dir)
            return True, "Logs directory created"
        return True, "Logs directory exists"
    except Exception as e:
        return False, f"Logs directory error: {e}"

def check_security_settings():
    """Check security configuration"""
    issues = []
    
    if settings.DEBUG:
        issues.append("DEBUG is enabled (should be False in production)")
    
    if settings.SECRET_KEY.startswith('django-insecure'):
        issues.append("Using default insecure SECRET_KEY")
    
    if '*' in settings.ALLOWED_HOSTS:
        issues.append("ALLOWED_HOSTS contains wildcard (*)")
    
    if not settings.SECURE_SSL_REDIRECT and not settings.DEBUG:
        issues.append("SECURE_SSL_REDIRECT is disabled")
    
    if issues:
        return False, "; ".join(issues)
    return True, "Security settings configured correctly"

def check_api_credentials():
    """Check API credentials"""
    issues = []
    
    if not settings.DHAN_CLIENT_ID:
        issues.append("DHAN_CLIENT_ID not configured")
    
    if not settings.DHAN_ACCESS_TOKEN:
        issues.append("DHAN_ACCESS_TOKEN not configured")
    
    if issues:
        return False, "; ".join(issues)
    return True, "API credentials configured"

def check_file_permissions():
    """Check file permissions"""
    try:
        # Check if we can write to logs directory
        logs_dir = os.path.join(settings.BASE_DIR, 'logs')
        test_file = os.path.join(logs_dir, 'test_write.tmp')
        
        with open(test_file, 'w') as f:
            f.write('test')
        os.remove(test_file)
        
        return True, "File permissions correct"
    except Exception as e:
        return False, f"File permission error: {e}"

def run_health_check():
    """Run comprehensive health check"""
    print("🏥 Application Health Check")
    print("=" * 50)
    print(f"Timestamp: {datetime.now().isoformat()}")
    print(f"Django Version: {django.VERSION}")
    print(f"Debug Mode: {settings.DEBUG}")
    print("=" * 50)
    
    checks = [
        ("Database Connection", check_database),
        ("Static Files", check_static_files),
        ("Logs Directory", check_logs_directory),
        ("Security Settings", check_security_settings),
        ("API Credentials", check_api_credentials),
        ("File Permissions", check_file_permissions),
    ]
    
    all_passed = True
    results = {}
    
    for check_name, check_func in checks:
        try:
            passed, message = check_func()
            status = "✅ PASS" if passed else "❌ FAIL"
            print(f"{status}: {check_name} - {message}")
            results[check_name] = {"passed": passed, "message": message}
            if not passed:
                all_passed = False
        except Exception as e:
            print(f"❌ ERROR: {check_name} - {e}")
            results[check_name] = {"passed": False, "message": str(e)}
            all_passed = False
    
    print("=" * 50)
    print(f"Overall Status: {'✅ HEALTHY' if all_passed else '❌ ISSUES FOUND'}")
    
    # Save results to file
    health_report = {
        "timestamp": datetime.now().isoformat(),
        "overall_status": "healthy" if all_passed else "issues_found",
        "checks": results,
        "django_version": str(django.VERSION),
        "debug_mode": settings.DEBUG
    }
    
    with open('health_check_report.json', 'w') as f:
        json.dump(health_report, f, indent=2)
    
    print("📄 Health report saved to health_check_report.json")
    
    return all_passed

if __name__ == "__main__":
    success = run_health_check()
    sys.exit(0 if success else 1)
