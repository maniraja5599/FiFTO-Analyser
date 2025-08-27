#!/usr/bin/env python3
"""
Clear FlatTrade Session Script

This script clears the current FlatTrade session and resets access tokens
"""

import os
import sys
import django
import json
from datetime import datetime

# Setup Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'fifto_project.settings')
django.setup()

from django.core.cache import cache
from analyzer.broker_session_manager import BrokerSessionManager
from analyzer.utils import load_settings, save_settings

def clear_flattrade_session():
    """Clear FlatTrade session and reset tokens"""
    
    print("=" * 60)
    print("🧹 FlatTrade Session Cleaner")
    print("=" * 60)
    
    try:
        # Initialize session manager
        session_manager = BrokerSessionManager()
        
        # Load current settings
        settings = load_settings()
        broker_accounts = settings.get('broker_accounts', [])
        
        # Find FlatTrade account
        flattrade_account = None
        for account in broker_accounts:
            if account.get('broker') == 'FLATTRADE':
                flattrade_account = account
                break
        
        if not flattrade_account:
            print("❌ No FlatTrade account found in settings")
            return False
        
        client_id = flattrade_account.get('client_id', '')
        print(f"🔍 Found FlatTrade account: {client_id}")
        
        # Clear Django cache for this session
        cache_key = f"broker_session_FLATTRADE_{client_id}"
        cache.delete(cache_key)
        print(f"🗑️  Cleared cache key: {cache_key}")
        
        # Clear session through session manager
        result = session_manager.clear_individual_session('FLATTRADE', client_id)
        
        if result.get('success'):
            print(f"✅ {result.get('message', 'Session cleared successfully')}")
        else:
            print(f"⚠️  {result.get('message', 'Session clearing completed with warnings')}")
        
        # Clear access token from settings
        for account in broker_accounts:
            if account.get('broker') == 'FLATTRADE':
                account['access_token'] = ''
                account['token_expiry'] = ''
                print(f"🔐 Cleared access token for {account.get('client_id', 'Unknown')}")
        
        # Save updated settings
        if save_settings(settings):
            print("💾 Settings updated successfully")
        else:
            print("❌ Failed to save settings")
            return False
        
        # Clear all broker-related cache
        cache.clear()
        print("🧹 Cleared all session cache")
        
        print("\n" + "=" * 60)
        print("✅ FlatTrade session cleared successfully!")
        print("📝 To get a new access token:")
        print("   1. Go to Broker Settings > Session Manager")
        print("   2. Click 'Authenticate' for your FlatTrade account")
        print("   3. Complete the OAuth flow")
        print("=" * 60)
        
        return True
        
    except Exception as e:
        print(f"❌ Error clearing session: {e}")
        return False

if __name__ == "__main__":
    success = clear_flattrade_session()
    sys.exit(0 if success else 1)
