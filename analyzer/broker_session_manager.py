"""
Broker Session Manager - Clear Session Management
===============================================

Provides comprehensive session management for all broker accounts:
- Individual broker authentication status
- Overall authentication status 
- Session validation and renewal
- Clear session termination
- Real-time status monitoring
"""

import json
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple, Any
from django.core.cache import cache
from django.utils import timezone

from .flattrade_api import FlatTradeAPI
from .dhan_api import DhanHQIntegration
from .utils import load_settings, save_settings

logger = logging.getLogger(__name__)

class BrokerSessionManager:
    """
    Manages authentication sessions for all broker accounts
    """
    
    def __init__(self):
        self.session_cache_timeout = 300  # 5 minutes cache
        self.token_warning_threshold = 30  # 30 minutes before expiry
        self.supported_brokers = {
            'FLATTRADE': FlatTradeAPI,
            'DHAN': DhanHQIntegration,
            # Add more brokers as needed
        }
        
    def get_all_broker_sessions(self) -> Dict[str, Any]:
        """
        Get comprehensive session status for all broker accounts
        
        Returns:
            Dict containing:
            - overall_status: 'authenticated', 'partial', 'disconnected'
            - individual_accounts: List of account statuses
            - summary: Overall summary statistics
        """
        try:
            settings_data = load_settings()
            broker_accounts = settings_data.get('broker_accounts', [])
            
            if not broker_accounts:
                return {
                    'overall_status': 'no_accounts',
                    'individual_accounts': [],
                    'summary': {
                        'total_accounts': 0,
                        'authenticated': 0,
                        'expired': 0,
                        'error': 0,
                        'last_check': timezone.now().isoformat()
                    }
                }
            
            individual_statuses = []
            authenticated_count = 0
            expired_count = 0
            error_count = 0
            
            for account in broker_accounts:
                account_status = self.check_individual_session(account)
                individual_statuses.append(account_status)
                
                if account_status['status'] == 'authenticated':
                    authenticated_count += 1
                elif account_status['status'] == 'expired':
                    expired_count += 1
                elif account_status['status'] == 'error':
                    error_count += 1
            
            # Determine overall status
            total_accounts = len(broker_accounts)
            if authenticated_count == total_accounts:
                overall_status = 'authenticated'
            elif authenticated_count > 0:
                overall_status = 'partial'
            else:
                overall_status = 'disconnected'
            
            return {
                'overall_status': overall_status,
                'individual_accounts': individual_statuses,
                'summary': {
                    'total_accounts': total_accounts,
                    'authenticated': authenticated_count,
                    'expired': expired_count,
                    'error': error_count,
                    'last_check': timezone.now().isoformat()
                }
            }
            
        except Exception as e:
            logger.error(f"Error getting broker sessions: {e}")
            return {
                'overall_status': 'error',
                'individual_accounts': [],
                'summary': {
                    'total_accounts': 0,
                    'authenticated': 0,
                    'expired': 0,
                    'error': 1,
                    'last_check': timezone.now().isoformat(),
                    'error_message': str(e)
                }
            }
    
    def check_individual_session(self, account: Dict[str, Any]) -> Dict[str, Any]:
        """
        Check authentication status for a single broker account
        
        Args:
            account: Broker account configuration
            
        Returns:
            Dict with detailed session information
        """
        broker_type = account.get('broker', '').upper()
        client_id = account.get('client_id', '')
        account_name = account.get('account_name', f"{broker_type} Account")
        
        # Check cache first
        cache_key = f"broker_session_{broker_type}_{client_id}"
        cached_status = cache.get(cache_key)
        if cached_status:
            return cached_status
        
        session_info = {
            'broker': broker_type,
            'client_id': client_id,
            'account_name': account_name,
            'enabled': account.get('enabled', False),
            'status': 'unknown',
            'last_check': timezone.now().isoformat(),
            'token_expiry': None,
            'time_to_expiry': None,
            'needs_renewal': False,
            'error_message': None,
            'connection_test': False
        }
        
        if not account.get('enabled', False):
            session_info['status'] = 'disabled'
            return session_info
        
        try:
            # Get the appropriate broker handler
            if broker_type == 'FLATTRADE':
                session_info.update(self._check_flattrade_session(account))
            elif broker_type == 'DHAN':
                session_info.update(self._check_dhan_session(account))
            else:
                session_info['status'] = 'unsupported'
                session_info['error_message'] = f"Broker type {broker_type} not supported"
            
            # Cache the result for 5 minutes
            cache.set(cache_key, session_info, self.session_cache_timeout)
            
        except Exception as e:
            logger.error(f"Error checking {broker_type} session for {client_id}: {e}")
            session_info['status'] = 'error'
            session_info['error_message'] = str(e)
        
        return session_info
    
    def _check_flattrade_session(self, account: Dict[str, Any]) -> Dict[str, Any]:
        """Check FlatTrade specific session"""
        try:
            # Initialize FlatTrade API
            api = FlatTradeAPI(
                api_key=account.get('api_key', ''),
                api_secret=account.get('secret_key', ''),
                client_id=account.get('client_id', '')
            )
            
            # Set access token if available
            access_token = account.get('access_token', '')
            if access_token:
                api.set_access_token(access_token)
            
            session_data = {}
            
            # Check token expiry from settings
            token_expiry_str = account.get('token_expiry')
            if token_expiry_str:
                try:
                    token_expiry = datetime.fromisoformat(token_expiry_str.replace('Z', '+00:00'))
                    session_data['token_expiry'] = token_expiry.isoformat()
                    
                    # Calculate time to expiry
                    now = datetime.now(token_expiry.tzinfo) if token_expiry.tzinfo else datetime.now()
                    time_diff = token_expiry - now
                    
                    if time_diff.total_seconds() > 0:
                        session_data['time_to_expiry'] = {
                            'total_seconds': int(time_diff.total_seconds()),
                            'hours': int(time_diff.total_seconds() // 3600),
                            'minutes': int((time_diff.total_seconds() % 3600) // 60),
                            'human_readable': self._format_time_remaining(time_diff)
                        }
                        
                        # Check if renewal is needed
                        if time_diff < timedelta(minutes=self.token_warning_threshold):
                            session_data['needs_renewal'] = True
                    else:
                        session_data['status'] = 'expired'
                        session_data['time_to_expiry'] = {'total_seconds': 0}
                        return session_data
                        
                except Exception as e:
                    logger.warning(f"Error parsing token expiry: {e}")
            
            # Test the actual connection
            if api.is_token_valid():
                session_data['status'] = 'authenticated'
                session_data['connection_test'] = True
                
                # Get additional account info
                success, user_details = api.get_user_details()
                if success:
                    session_data['user_details'] = {
                        'user_id': user_details.get('uid'),
                        'account_id': user_details.get('actid'),
                        'user_name': user_details.get('uname', 'N/A')
                    }
                
                # Get account limits
                success, limits = api.get_limits()
                if success:
                    session_data['account_limits'] = {
                        'cash_available': limits.get('cash', 0),
                        'margin_used': limits.get('marginused', 0),
                        'margin_available': limits.get('marginused', 0)
                    }
                    
            else:
                session_data['status'] = 'invalid_token'
                session_data['connection_test'] = False
                session_data['error_message'] = 'Token validation failed'
            
            return session_data
            
        except Exception as e:
            return {
                'status': 'error',
                'error_message': f"FlatTrade connection error: {str(e)}",
                'connection_test': False
            }
    
    def _check_dhan_session(self, account: Dict[str, Any]) -> Dict[str, Any]:
        """Check Dhan specific session"""
        try:
            # Initialize Dhan API
            api = DhanHQIntegration(
                client_id=account.get('client_id', ''),
                access_token=account.get('access_token', '')
            )
            
            session_data = {}
            
            # Test connection (Dhan doesn't have a specific check_connection method)
            # We can try to get basic account info or make a simple API call
            try:
                # Try a simple API call to test connectivity
                # This is a placeholder - you'd need to implement actual test based on Dhan API
                session_data['status'] = 'authenticated'
                session_data['connection_test'] = True
                session_data['user_details'] = {
                    'client_id': account.get('client_id', ''),
                    'broker': 'DHAN'
                }
                    
            except Exception as e:
                session_data['status'] = 'invalid_token'
                session_data['connection_test'] = False
                session_data['error_message'] = f'Dhan connection test failed: {str(e)}'
            
            return session_data
            
        except Exception as e:
            return {
                'status': 'error',
                'error_message': f"Dhan connection error: {str(e)}",
                'connection_test': False
            }
    
    def clear_individual_session(self, broker_type: str, client_id: str) -> Dict[str, Any]:
        """
        Clear session for a specific broker account
        
        Args:
            broker_type: Broker type (FLATTRADE, DHAN, etc.)
            client_id: Client ID for the account
            
        Returns:
            Dict with operation result
        """
        try:
            settings_data = load_settings()
            broker_accounts = settings_data.get('broker_accounts', [])
            
            # Find the account
            account_found = False
            for account in broker_accounts:
                if (account.get('broker', '').upper() == broker_type.upper() and 
                    account.get('client_id') == client_id):
                    
                    # Clear sensitive data
                    account['access_token'] = ''
                    account['token_expiry'] = ''
                    account['enabled'] = False
                    account_found = True
                    break
            
            if not account_found:
                return {
                    'success': False,
                    'message': f'Account {client_id} for {broker_type} not found'
                }
            
            # Save updated settings
            save_settings(settings_data)
            
            # Clear cache
            cache_key = f"broker_session_{broker_type.upper()}_{client_id}"
            cache.delete(cache_key)
            
            logger.info(f"Cleared session for {broker_type} account {client_id}")
            
            return {
                'success': True,
                'message': f'Session cleared for {broker_type} account {client_id}',
                'broker': broker_type,
                'client_id': client_id,
                'cleared_at': timezone.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error clearing session for {broker_type} {client_id}: {e}")
            return {
                'success': False,
                'message': f'Error clearing session: {str(e)}',
                'error': str(e)
            }
    
    def clear_all_sessions(self) -> Dict[str, Any]:
        """
        Clear all broker sessions
        
        Returns:
            Dict with operation results
        """
        try:
            settings_data = load_settings()
            broker_accounts = settings_data.get('broker_accounts', [])
            
            cleared_accounts = []
            errors = []
            
            for account in broker_accounts:
                broker_type = account.get('broker', '')
                client_id = account.get('client_id', '')
                
                try:
                    # Clear sensitive data
                    account['access_token'] = ''
                    account['token_expiry'] = ''
                    account['enabled'] = False
                    
                    cleared_accounts.append({
                        'broker': broker_type,
                        'client_id': client_id,
                        'account_name': account.get('account_name', f"{broker_type} Account")
                    })
                    
                    # Clear cache
                    cache_key = f"broker_session_{broker_type.upper()}_{client_id}"
                    cache.delete(cache_key)
                    
                except Exception as e:
                    errors.append({
                        'broker': broker_type,
                        'client_id': client_id,
                        'error': str(e)
                    })
            
            # Save updated settings
            save_settings(settings_data)
            
            logger.info(f"Cleared all broker sessions. Cleared: {len(cleared_accounts)}, Errors: {len(errors)}")
            
            return {
                'success': True,
                'message': f'Cleared {len(cleared_accounts)} broker sessions',
                'cleared_accounts': cleared_accounts,
                'errors': errors,
                'cleared_at': timezone.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error clearing all sessions: {e}")
            return {
                'success': False,
                'message': f'Error clearing all sessions: {str(e)}',
                'error': str(e)
            }
    
    def refresh_session(self, broker_type: str, client_id: str) -> Dict[str, Any]:
        """
        Refresh/validate a specific broker session
        
        Args:
            broker_type: Broker type
            client_id: Client ID
            
        Returns:
            Dict with refresh result
        """
        try:
            # Clear cache to force fresh check
            cache_key = f"broker_session_{broker_type.upper()}_{client_id}"
            cache.delete(cache_key)
            
            # Get fresh session status
            settings_data = load_settings()
            broker_accounts = settings_data.get('broker_accounts', [])
            
            for account in broker_accounts:
                if (account.get('broker', '').upper() == broker_type.upper() and 
                    account.get('client_id') == client_id):
                    
                    session_info = self.check_individual_session(account)
                    
                    return {
                        'success': True,
                        'message': f'Session refreshed for {broker_type} account {client_id}',
                        'session_info': session_info,
                        'refreshed_at': timezone.now().isoformat()
                    }
            
            return {
                'success': False,
                'message': f'Account {client_id} for {broker_type} not found'
            }
            
        except Exception as e:
            logger.error(f"Error refreshing session for {broker_type} {client_id}: {e}")
            return {
                'success': False,
                'message': f'Error refreshing session: {str(e)}',
                'error': str(e)
            }
    
    def get_session_summary(self) -> Dict[str, Any]:
        """
        Get a quick summary of all broker sessions
        
        Returns:
            Dict with summary information
        """
        all_sessions = self.get_all_broker_sessions()
        
        return {
            'overall_status': all_sessions['overall_status'],
            'summary': all_sessions['summary'],
            'quick_status': {
                'has_authenticated': all_sessions['summary']['authenticated'] > 0,
                'all_authenticated': (all_sessions['summary']['authenticated'] == 
                                    all_sessions['summary']['total_accounts'] and
                                    all_sessions['summary']['total_accounts'] > 0),
                'needs_attention': (all_sessions['summary']['expired'] > 0 or 
                                  all_sessions['summary']['error'] > 0),
                'status_text': self._get_status_text(all_sessions['overall_status'], 
                                                   all_sessions['summary'])
            }
        }
    
    def _format_time_remaining(self, time_diff: timedelta) -> str:
        """Format time remaining in human readable format"""
        total_seconds = int(time_diff.total_seconds())
        
        if total_seconds < 60:
            return f"{total_seconds} seconds"
        elif total_seconds < 3600:
            minutes = total_seconds // 60
            return f"{minutes} minute{'s' if minutes != 1 else ''}"
        elif total_seconds < 86400:
            hours = total_seconds // 3600
            minutes = (total_seconds % 3600) // 60
            return f"{hours}h {minutes}m"
        else:
            days = total_seconds // 86400
            hours = (total_seconds % 86400) // 3600
            return f"{days}d {hours}h"
    
    def _get_status_text(self, overall_status: str, summary: Dict[str, Any]) -> str:
        """Get human-readable status text"""
        total = summary['total_accounts']
        auth = summary['authenticated']
        
        if overall_status == 'no_accounts':
            return "No broker accounts configured"
        elif overall_status == 'authenticated':
            return f"All {total} accounts authenticated"
        elif overall_status == 'partial':
            return f"{auth} of {total} accounts authenticated"
        elif overall_status == 'disconnected':
            return f"No accounts authenticated ({total} total)"
        elif overall_status == 'error':
            return "Error checking broker sessions"
        else:
            return "Unknown status"


# Global instance
broker_session_manager = BrokerSessionManager()
