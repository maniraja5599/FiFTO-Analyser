// Enhanced Global Notification System for FiFTO Analytics
// Provides intelligent context-aware notifications across the application

class IntelligentNotificationSystem {
    constructor() {
        this.notificationQueue = [];
        this.activeNotifications = new Set();
        this.maxConcurrentNotifications = 3;
        this.defaultAutoHideDelay = 5000;
        
        // Initialize system
        this.initializeSystem();
    }
    
    initializeSystem() {
        // Create notification container if it doesn't exist
        if (!document.getElementById('notification-container')) {
            const container = document.createElement('div');
            container.id = 'notification-container';
            container.style.cssText = `
                position: fixed;
                top: 20px;
                right: 20px;
                z-index: 10000;
                max-width: 400px;
                pointer-events: none;
            `;
            document.body.appendChild(container);
        }
        
        // Add global styles
        this.addGlobalStyles();
        
        // Listen for system events
        this.setupEventListeners();
        
        console.log('🔔 Intelligent Notification System initialized');
    }
    
    addGlobalStyles() {
        if (document.getElementById('notification-styles')) return;
        
        const styles = document.createElement('style');
        styles.id = 'notification-styles';
        styles.textContent = `
            .smart-notification {
                margin-bottom: 10px;
                padding: 15px 20px;
                border-radius: 8px;
                box-shadow: 0 4px 12px rgba(0,0,0,0.15);
                border-left: 4px solid;
                background: white;
                pointer-events: auto;
                transform: translateX(100%);
                transition: all 0.3s cubic-bezier(0.68, -0.55, 0.265, 1.55);
                opacity: 0;
                position: relative;
                overflow: hidden;
            }
            
            .smart-notification.show {
                transform: translateX(0);
                opacity: 1;
            }
            
            .smart-notification.hide {
                transform: translateX(100%);
                opacity: 0;
                margin-bottom: 0;
                padding: 0;
                height: 0;
            }
            
            .smart-notification.success {
                border-left-color: #10b981;
                background: linear-gradient(135deg, #f0fdf4 0%, #ffffff 100%);
            }
            
            .smart-notification.error {
                border-left-color: #ef4444;
                background: linear-gradient(135deg, #fef2f2 0%, #ffffff 100%);
            }
            
            .smart-notification.warning {
                border-left-color: #f59e0b;
                background: linear-gradient(135deg, #fffbeb 0%, #ffffff 100%);
            }
            
            .smart-notification.info {
                border-left-color: #3b82f6;
                background: linear-gradient(135deg, #eff6ff 0%, #ffffff 100%);
            }
            
            .smart-notification.trade {
                border-left-color: #8b5cf6;
                background: linear-gradient(135deg, #f3f4f6 0%, #ffffff 100%);
            }
            
            .notification-icon {
                font-size: 18px;
                margin-right: 10px;
                vertical-align: middle;
            }
            
            .notification-content {
                display: inline-block;
                vertical-align: middle;
                flex: 1;
            }
            
            .notification-title {
                font-weight: 600;
                margin-bottom: 2px;
                font-size: 14px;
            }
            
            .notification-message {
                font-size: 13px;
                color: #6b7280;
                line-height: 1.4;
            }
            
            .notification-actions {
                margin-top: 8px;
                display: flex;
                gap: 8px;
            }
            
            .notification-btn {
                padding: 4px 12px;
                border: none;
                border-radius: 4px;
                font-size: 12px;
                cursor: pointer;
                transition: all 0.2s;
            }
            
            .notification-btn.primary {
                background: #3b82f6;
                color: white;
            }
            
            .notification-btn.secondary {
                background: #f3f4f6;
                color: #374151;
            }
            
            .notification-close {
                position: absolute;
                top: 8px;
                right: 8px;
                background: none;
                border: none;
                font-size: 16px;
                cursor: pointer;
                color: #9ca3af;
                width: 20px;
                height: 20px;
                display: flex;
                align-items: center;
                justify-content: center;
            }
            
            .notification-close:hover {
                color: #374151;
            }
            
            .notification-progress {
                position: absolute;
                bottom: 0;
                left: 0;
                height: 3px;
                background: rgba(0,0,0,0.1);
                transition: width linear;
            }
            
            .smart-notification.success .notification-progress {
                background: #10b981;
            }
            
            .smart-notification.error .notification-progress {
                background: #ef4444;
            }
            
            .smart-notification.warning .notification-progress {
                background: #f59e0b;
            }
            
            .smart-notification.info .notification-progress {
                background: #3b82f6;
            }
            
            @keyframes pulse {
                0%, 100% { opacity: 1; }
                50% { opacity: 0.7; }
            }
            
            .notification-pulse {
                animation: pulse 2s infinite;
            }
        `;
        document.head.appendChild(styles);
    }
    
    setupEventListeners() {
        // Listen for API errors
        window.addEventListener('error', (event) => {
            if (event.error && event.error.name === 'TypeError' && event.error.message.includes('fetch')) {
                this.showNetworkError();
            }
        });
        
        // Listen for unhandled promise rejections (API failures)
        window.addEventListener('unhandledrejection', (event) => {
            if (event.reason && event.reason.message && event.reason.message.includes('Failed to fetch')) {
                this.showNetworkError();
            }
        });
        
        // Listen for page visibility changes
        document.addEventListener('visibilitychange', () => {
            if (!document.hidden) {
                this.showWelcomeBack();
            }
        });
    }
    
    show(type, title, message, options = {}) {
        const notification = this.createNotification(type, title, message, options);
        
        if (this.activeNotifications.size >= this.maxConcurrentNotifications) {
            this.notificationQueue.push({ type, title, message, options });
            return;
        }
        
        this.displayNotification(notification);
    }
    
    createNotification(type, title, message, options) {
        const id = 'notification_' + Date.now() + '_' + Math.random().toString(36).substr(2, 9);
        const autoHide = options.autoHide !== false;
        const delay = options.delay || this.defaultAutoHideDelay;
        const actions = options.actions || [];
        
        const notification = document.createElement('div');
        notification.id = id;
        notification.className = `smart-notification ${type}`;
        
        const icon = this.getIcon(type);
        
        let actionsHtml = '';
        if (actions.length > 0) {
            actionsHtml = '<div class="notification-actions">';
            actions.forEach(action => {
                actionsHtml += `<button class="notification-btn ${action.style || 'secondary'}" onclick="${action.onclick}">${action.text}</button>`;
            });
            actionsHtml += '</div>';
        }
        
        notification.innerHTML = `
            <div style="display: flex; align-items: flex-start;">
                <span class="notification-icon">${icon}</span>
                <div class="notification-content">
                    <div class="notification-title">${title}</div>
                    <div class="notification-message">${message}</div>
                    ${actionsHtml}
                </div>
                <button class="notification-close" onclick="window.smartNotifications.hide('${id}')">&times;</button>
            </div>
            ${autoHide ? '<div class="notification-progress"></div>' : ''}
        `;
        
        // Set up auto-hide
        if (autoHide) {
            notification.dataset.autoHide = 'true';
            notification.dataset.delay = delay;
        }
        
        return notification;
    }
    
    getIcon(type) {
        const icons = {
            success: '✅',
            error: '❌',
            warning: '⚠️',
            info: 'ℹ️',
            trade: '📊',
            system: '⚙️',
            network: '🌐',
            security: '🔒'
        };
        return icons[type] || 'ℹ️';
    }
    
    displayNotification(notification) {
        const container = document.getElementById('notification-container');
        container.appendChild(notification);
        this.activeNotifications.add(notification.id);
        
        // Trigger show animation
        setTimeout(() => {
            notification.classList.add('show');
        }, 10);
        
        // Setup auto-hide
        if (notification.dataset.autoHide === 'true') {
            const delay = parseInt(notification.dataset.delay);
            this.setupAutoHide(notification, delay);
        }
    }
    
    setupAutoHide(notification, delay) {
        const progressBar = notification.querySelector('.notification-progress');
        
        if (progressBar) {
            progressBar.style.width = '100%';
            progressBar.style.transition = `width ${delay}ms linear`;
            
            // Start progress animation
            setTimeout(() => {
                progressBar.style.width = '0%';
            }, 10);
        }
        
        // Hide notification after delay
        setTimeout(() => {
            this.hide(notification.id);
        }, delay);
    }
    
    hide(notificationId) {
        const notification = document.getElementById(notificationId);
        if (!notification) return;
        
        notification.classList.remove('show');
        notification.classList.add('hide');
        
        setTimeout(() => {
            if (notification.parentNode) {
                notification.parentNode.removeChild(notification);
            }
            this.activeNotifications.delete(notificationId);
            
            // Process queue
            if (this.notificationQueue.length > 0) {
                const next = this.notificationQueue.shift();
                this.show(next.type, next.title, next.message, next.options);
            }
        }, 300);
    }
    
    // Smart notification methods for common scenarios
    showTradeSuccess(tradeId, pnl, details = {}) {
        const pnlFormatted = pnl >= 0 ? `+₹${pnl.toFixed(2)}` : `₹${pnl.toFixed(2)}`;
        const emoji = pnl >= 0 ? '💚' : '❤️';
        
        this.show('success', `Trade Closed Successfully ${emoji}`, 
            `${tradeId} closed with P&L: ${pnlFormatted}${details.broker ? ` via ${details.broker}` : ''}`, {
            actions: [
                { text: 'View Details', style: 'primary', onclick: `window.location.href='/trades/'` }
            ],
            delay: 6000
        });
    }
    
    showTradeError(tradeId, error) {
        this.show('error', 'Trade Operation Failed', 
            `Failed to process ${tradeId}: ${error}`, {
            actions: [
                { text: 'Retry', style: 'primary', onclick: `location.reload()` },
                { text: 'Support', style: 'secondary', onclick: `window.open('mailto:support@fifto.com')` }
            ],
            autoHide: false
        });
    }
    
    showSystemStatus(status, message) {
        const type = status === 'online' ? 'success' : status === 'maintenance' ? 'warning' : 'error';
        const title = status === 'online' ? 'System Online' : status === 'maintenance' ? 'Maintenance Mode' : 'System Issue';
        
        this.show(type, title, message, {
            delay: status === 'online' ? 3000 : 8000
        });
    }
    
    showNetworkError() {
        if (document.querySelector('.smart-notification.network-error')) return; // Prevent duplicates
        
        const notification = this.createNotification('error', 'Connection Issue', 
            'Unable to connect to server. Please check your internet connection.', {
            autoHide: false,
            actions: [
                { text: 'Retry', style: 'primary', onclick: 'location.reload()' }
            ]
        });
        notification.classList.add('network-error');
        this.displayNotification(notification);
    }
    
    showWelcomeBack() {
        if (performance.now() > 30000) { // Only if page has been open for more than 30 seconds
            this.show('info', 'Welcome Back!', 'Refreshing trade data...', {
                delay: 2000
            });
        }
    }
    
    showDataRefresh(type, count) {
        const messages = {
            trades: `Updated ${count} trade positions`,
            prices: `Refreshed option chain data`,
            system: 'System data synchronized'
        };
        
        this.show('info', 'Data Refreshed', messages[type] || 'Data updated successfully', {
            delay: 3000
        });
    }
    
    showMarketAlert(message, urgency = 'info') {
        this.show(urgency, 'Market Alert', message, {
            delay: urgency === 'error' ? 10000 : 6000,
            actions: urgency === 'error' ? [
                { text: 'View Trades', style: 'primary', onclick: `window.location.href='/trades/'` }
            ] : []
        });
    }
}

// Initialize global notification system
window.smartNotifications = new IntelligentNotificationSystem();

// Backward compatibility wrapper
function showNotification(message, type = 'info') {
    window.smartNotifications.show(type, type.charAt(0).toUpperCase() + type.slice(1), message);
}

// Export for module use
if (typeof module !== 'undefined' && module.exports) {
    module.exports = IntelligentNotificationSystem;
}

console.log('🔔 Intelligent Notification System loaded successfully');
