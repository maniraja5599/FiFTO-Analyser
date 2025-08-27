// 🔔 UNIFIED NOTIFICATION SYSTEM FOR FIFTO ANALYTICS
// Consolidates all notification types into one beautiful, modern system

class UnifiedNotificationSystem {
    constructor() {
        this.notifications = new Map();
        this.queue = [];
        this.maxVisible = 4;
        this.positions = {
            'top-right': { top: '20px', right: '20px' },
            'top-left': { top: '20px', left: '20px' },
            'bottom-right': { bottom: '20px', right: '20px' },
            'bottom-left': { bottom: '20px', left: '20px' },
            'top-center': { top: '20px', left: '50%', transform: 'translateX(-50%)' }
        };
        this.defaultPosition = 'top-right';
        this.init();
    }

    init() {
        this.createContainer();
        this.injectStyles();
        this.setupEventListeners();
        console.log('🎯 Unified Notification System initialized');
    }

    createContainer() {
        if (document.getElementById('unified-notifications')) return;
        
        const container = document.createElement('div');
        container.id = 'unified-notifications';
        container.className = 'unified-notification-container';
        
        const position = this.positions[this.defaultPosition];
        Object.assign(container.style, {
            position: 'fixed',
            zIndex: '99999',
            maxWidth: '350px',
            minWidth: '280px',
            pointerEvents: 'none',
            ...position
        });
        
        document.body.appendChild(container);
    }

    injectStyles() {
        if (document.getElementById('unified-notification-styles')) return;

        const styles = document.createElement('style');
        styles.id = 'unified-notification-styles';
        styles.textContent = `
            .unified-notification {
                background: rgba(255, 255, 255, 0.95);
                backdrop-filter: blur(10px);
                border: 1px solid rgba(0, 0, 0, 0.1);
                border-radius: 8px;
                box-shadow: 0 4px 20px rgba(0, 0, 0, 0.15), 
                           0 1px 4px rgba(0, 0, 0, 0.1);
                margin-bottom: 8px;
                padding: 12px 16px;
                pointer-events: auto;
                position: relative;
                overflow: hidden;
                transform: translateX(100%) scale(0.95);
                opacity: 0;
                transition: all 0.3s cubic-bezier(0.68, -0.55, 0.265, 1.55);
                max-width: 100%;
                word-wrap: break-word;
                font-size: 13px;
            }

            .unified-notification.show {
                transform: translateX(0) scale(1);
                opacity: 1;
            }

            .unified-notification.hide {
                transform: translateX(100%) scale(0.9);
                opacity: 0;
                margin-bottom: 0;
                padding-top: 0;
                padding-bottom: 0;
            }

            /* Theme Variants with better visibility */
            .unified-notification.success {
                border-left: 3px solid #10b981;
                background: rgba(240, 253, 244, 0.95);
                backdrop-filter: blur(10px);
            }

            .unified-notification.error {
                border-left: 3px solid #ef4444;
                background: rgba(254, 242, 242, 0.95);
                backdrop-filter: blur(10px);
            }

            .unified-notification.warning {
                border-left: 3px solid #f59e0b;
                background: rgba(255, 251, 235, 0.95);
                backdrop-filter: blur(10px);
            }

            .unified-notification.info {
                border-left: 3px solid #3b82f6;
                background: rgba(239, 246, 255, 0.95);
                backdrop-filter: blur(10px);
            }

            .unified-notification.trade {
                border-left: 3px solid #8b5cf6;
                background: rgba(249, 250, 251, 0.95);
                backdrop-filter: blur(10px);
            }

            .unified-notification.confirm {
                border-left: 3px solid #f59e0b;
                background: rgba(255, 251, 235, 0.95);
                backdrop-filter: blur(10px);
            }

            /* Header Section */
            .notification-header {
                display: flex;
                align-items: center;
                margin-bottom: 6px;
            }

            .notification-icon {
                font-size: 16px;
                margin-right: 8px;
                line-height: 1;
            }

            .notification-title {
                font-weight: 600;
                font-size: 13px;
                color: #1f2937;
                flex: 1;
                line-height: 1.3;
            }

            .notification-close {
                background: none;
                border: none;
                color: #9ca3af;
                cursor: pointer;
                font-size: 16px;
                padding: 2px;
                border-radius: 3px;
                transition: all 0.2s;
                margin-left: 6px;
            }

            .notification-close:hover {
                background: rgba(0, 0, 0, 0.05);
                color: #374151;
            }

            /* Message Section */
            .notification-message {
                color: #6b7280;
                font-size: 12px;
                line-height: 1.4;
                margin-bottom: 8px;
                white-space: pre-line;
            }

            /* Actions Section */
            .notification-actions {
                display: flex;
                gap: 6px;
                flex-wrap: wrap;
                align-items: center;
            }

            .notification-btn {
                padding: 6px 12px;
                border: none;
                border-radius: 4px;
                font-size: 11px;
                font-weight: 500;
                cursor: pointer;
                transition: all 0.2s;
                outline: none;
            }

            .notification-btn.primary {
                background: #3b82f6;
                color: white;
            }

            .notification-btn.primary:hover {
                background: #2563eb;
                transform: translateY(-1px);
            }

            .notification-btn.secondary {
                background: #f3f4f6;
                color: #374151;
                border: 1px solid #d1d5db;
            }

            .notification-btn.secondary:hover {
                background: #e5e7eb;
                border-color: #9ca3af;
            }

            .notification-btn.success {
                background: #10b981;
                color: white;
            }

            .notification-btn.success:hover {
                background: #059669;
            }

            .notification-btn.danger {
                background: #ef4444;
                color: white;
            }

            .notification-btn.danger:hover {
                background: #dc2626;
            }

            /* Progress Bar */
            .notification-progress {
                position: absolute;
                bottom: 0;
                left: 0;
                height: 2px;
                background: rgba(59, 130, 246, 0.3);
                border-radius: 0 0 8px 8px;
                transition: width linear;
            }

            .unified-notification.success .notification-progress {
                background: linear-gradient(90deg, #10b981, #059669);
            }

            .unified-notification.error .notification-progress {
                background: linear-gradient(90deg, #ef4444, #dc2626);
            }

            .unified-notification.warning .notification-progress {
                background: linear-gradient(90deg, #f59e0b, #d97706);
            }

            .unified-notification.info .notification-progress {
                background: linear-gradient(90deg, #3b82f6, #2563eb);
            }

            /* Special Effects */
            .notification-pulse {
                animation: notificationPulse 2s infinite;
            }

            @keyframes notificationPulse {
                0%, 100% { transform: scale(1); opacity: 1; }
                50% { transform: scale(1.02); opacity: 0.9; }
            }

            .notification-shake {
                animation: notificationShake 0.5s ease-in-out;
            }

            @keyframes notificationShake {
                0%, 100% { transform: translateX(0); }
                25% { transform: translateX(-5px); }
                75% { transform: translateX(5px); }
            }

            /* Mobile Responsive */
            @media (max-width: 768px) {
                .unified-notification-container {
                    left: 8px !important;
                    right: 8px !important;
                    max-width: none !important;
                    width: auto !important;
                }

                .unified-notification {
                    margin-bottom: 6px;
                    padding: 10px 12px;
                    font-size: 12px;
                }

                .notification-title {
                    font-size: 12px;
                }

                .notification-message {
                    font-size: 11px;
                }

                .notification-actions {
                    justify-content: center;
                }
            }

            /* Dark theme support */
            @media (prefers-color-scheme: dark) {
                .unified-notification {
                    background: rgba(31, 41, 55, 0.95);
                    border-color: rgba(255, 255, 255, 0.1);
                    color: #f9fafb;
                }

                .notification-title {
                    color: #f9fafb;
                }

                .notification-message {
                    color: #d1d5db;
                }

                .notification-btn.secondary {
                    background: #374151;
                    color: #f9fafb;
                    border-color: #4b5563;
                }

                .unified-notification.success {
                    background: rgba(6, 78, 59, 0.95);
                }

                .unified-notification.error {
                    background: rgba(127, 29, 29, 0.95);
                }

                .unified-notification.warning {
                    background: rgba(146, 64, 14, 0.95);
                }

                .unified-notification.info {
                    background: rgba(30, 58, 138, 0.95);
                }
            }
        `;
        
        document.head.appendChild(styles);
    }

    setupEventListeners() {
        // Replace all browser alerts/confirms
        this.replaceNativeDialogs();
        
        // Handle page visibility
        document.addEventListener('visibilitychange', () => {
            if (!document.hidden) {
                this.show('info', 'Welcome Back! 👋', 'Refreshing data...', { duration: 2000 });
            }
        });

        // Handle errors
        window.addEventListener('error', (e) => {
            if (e.error && e.error.message && !e.error.message.includes('Script error')) {
                this.show('error', 'System Error', 'An unexpected error occurred. Please refresh the page.', {
                    duration: 0,
                    actions: [
                        { text: 'Refresh Page', style: 'primary', onclick: () => location.reload() }
                    ]
                });
            }
        });
    }

    // 🎯 MAIN NOTIFICATION METHOD
    show(type, title, message, options = {}) {
        const id = this.generateId();
        const notification = this.createNotification(id, type, title, message, options);
        
        // Queue if too many active
        if (this.notifications.size >= this.maxVisible) {
            this.queue.push({ id, type, title, message, options });
            return id;
        }

        this.display(notification);
        return id;
    }

    // 🎯 ENHANCED CONFIRMATION DIALOG
    confirm(title, message, options = {}) {
        return new Promise((resolve) => {
            const id = this.generateId();
            const confirmOptions = {
                duration: 0,
                actions: [
                    { 
                        text: options.confirmText || 'Confirm', 
                        style: options.confirmStyle || 'primary',
                        onclick: () => {
                            this.hide(id);
                            resolve(true);
                        }
                    },
                    { 
                        text: options.cancelText || 'Cancel', 
                        style: 'secondary',
                        onclick: () => {
                            this.hide(id);
                            resolve(false);
                        }
                    }
                ],
                ...options
            };

            const notification = this.createNotification(id, 'confirm', title, message, confirmOptions);
            this.display(notification);
        });
    }

    // 🎯 SMART TRADE NOTIFICATIONS
    trade(action, tradeId, pnl, details = {}) {
        const isProfit = pnl >= 0;
        const emoji = isProfit ? '💚' : '❤️';
        const pnlText = isProfit ? `+₹${pnl.toFixed(2)}` : `₹${pnl.toFixed(2)}`;
        
        const title = `Trade ${action.charAt(0).toUpperCase() + action.slice(1)} ${emoji}`;
        const message = `${tradeId}\nP&L: ${pnlText}${details.broker ? `\nBroker: ${details.broker}` : ''}`;
        
        return this.show(isProfit ? 'success' : 'warning', title, message, {
            duration: 6000,
            actions: [
                { text: 'View Trades', style: 'primary', onclick: () => window.location.href = '/trades/' }
            ]
        });
    }

    // 🎯 SYSTEM STATUS NOTIFICATIONS
    system(status, message, details = {}) {
        const types = {
            online: { type: 'success', icon: '🟢', title: 'System Online' },
            offline: { type: 'error', icon: '🔴', title: 'System Offline' },
            maintenance: { type: 'warning', icon: '🟡', title: 'Maintenance Mode' },
            updating: { type: 'info', icon: '🔄', title: 'System Update' }
        };

        const config = types[status] || types.online;
        return this.show(config.type, `${config.icon} ${config.title}`, message, {
            duration: status === 'online' ? 3000 : 8000,
            ...details
        });
    }

    createNotification(id, type, title, message, options) {
        const notification = document.createElement('div');
        notification.id = `notification-${id}`;
        notification.className = `unified-notification ${type}`;

        const icon = this.getIcon(type);
        const duration = options.duration !== undefined ? options.duration : 5000;
        const actions = options.actions || [];

        let actionsHtml = '';
        if (actions.length > 0) {
            actionsHtml = '<div class="notification-actions">';
            actions.forEach((action, index) => {
                const clickHandler = `window.unifiedNotifications.executeAction('${id}', ${index})`;
                actionsHtml += `<button class="notification-btn ${action.style || 'secondary'}" onclick="${clickHandler}">${action.text}</button>`;
            });
            actionsHtml += '</div>';
        }

        notification.innerHTML = `
            <div class="notification-header">
                <span class="notification-icon">${icon}</span>
                <div class="notification-title">${title}</div>
                <button class="notification-close" onclick="window.unifiedNotifications.hide('${id}')">&times;</button>
            </div>
            <div class="notification-message">${message}</div>
            ${actionsHtml}
            ${duration > 0 ? '<div class="notification-progress"></div>' : ''}
        `;

        // Store notification data
        this.notifications.set(id, {
            element: notification,
            actions: actions,
            duration: duration,
            type: type
        });

        return notification;
    }

    display(notification) {
        const container = document.getElementById('unified-notifications');
        container.appendChild(notification);

        // Trigger animation
        requestAnimationFrame(() => {
            notification.classList.add('show');
        });

        // Setup auto-hide
        const id = notification.id.replace('notification-', '');
        const notificationData = this.notifications.get(id);
        
        if (notificationData.duration > 0) {
            this.setupAutoHide(id, notificationData.duration);
        }
    }

    setupAutoHide(id, duration) {
        const notification = this.notifications.get(id);
        if (!notification) return;

        const progressBar = notification.element.querySelector('.notification-progress');
        
        if (progressBar) {
            progressBar.style.width = '100%';
            progressBar.style.transition = `width ${duration}ms linear`;
            
            setTimeout(() => {
                progressBar.style.width = '0%';
            }, 50);
        }

        setTimeout(() => {
            this.hide(id);
        }, duration);
    }

    hide(id) {
        const notification = this.notifications.get(id);
        if (!notification) return;

        notification.element.classList.remove('show');
        notification.element.classList.add('hide');

        setTimeout(() => {
            if (notification.element.parentNode) {
                notification.element.parentNode.removeChild(notification.element);
            }
            this.notifications.delete(id);
            this.processQueue();
        }, 400);
    }

    executeAction(notificationId, actionIndex) {
        const notification = this.notifications.get(notificationId);
        if (notification && notification.actions[actionIndex]) {
            const action = notification.actions[actionIndex];
            if (typeof action.onclick === 'function') {
                action.onclick();
            } else if (typeof action.onclick === 'string') {
                eval(action.onclick);
            }
        }
    }

    processQueue() {
        if (this.queue.length > 0 && this.notifications.size < this.maxVisible) {
            const next = this.queue.shift();
            const notification = this.createNotification(next.id, next.type, next.title, next.message, next.options);
            this.display(notification);
        }
    }

    getIcon(type) {
        const icons = {
            success: '✅',
            error: '❌',
            warning: '⚠️',
            info: 'ℹ️',
            trade: '📊',
            confirm: '❓',
            system: '⚙️'
        };
        return icons[type] || 'ℹ️';
    }

    generateId() {
        return Date.now().toString(36) + Math.random().toString(36).substr(2);
    }

    replaceNativeDialogs() {
        // Override native alert
        window.originalAlert = window.alert;
        window.alert = (message) => {
            this.show('info', 'Alert', message);
        };

        // Override native confirm
        window.originalConfirm = window.confirm;
        window.confirm = (message) => {
            return new Promise((resolve) => {
                this.confirm('Confirm Action', message).then(resolve);
            });
        };
    }

    // Utility methods
    clear() {
        this.notifications.forEach((_, id) => this.hide(id));
        this.queue = [];
    }

    updatePosition(position) {
        if (this.positions[position]) {
            const container = document.getElementById('unified-notifications');
            Object.assign(container.style, this.positions[position]);
            this.defaultPosition = position;
        }
    }
}

// Initialize the unified system
window.unifiedNotifications = new UnifiedNotificationSystem();

// Backward compatibility
window.showNotification = (message, type = 'info', title = null) => {
    return window.unifiedNotifications.show(type, title || type.charAt(0).toUpperCase() + type.slice(1), message);
};

// Enhanced helper methods
window.showTradeNotification = (action, tradeId, pnl, details) => {
    return window.unifiedNotifications.trade(action, tradeId, pnl, details);
};

window.showConfirmDialog = (title, message, options) => {
    return window.unifiedNotifications.confirm(title, message, options);
};

window.showSystemStatus = (status, message, details) => {
    return window.unifiedNotifications.system(status, message, details);
};

console.log('🎯 Unified Notification System loaded and ready!');
