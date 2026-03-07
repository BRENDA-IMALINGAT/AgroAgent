// AgroAgent Professional Notification System
// Real-time notifications with server polling for trade events, emails, auto-deals

class AgroAgentNotifications {
    constructor() {
        this.notifications = [];
        this.unreadCount = 0;
        this.pollingInterval = null;
        this.lastCheck = null;
        this.init();
    }

    init() {
        this.createNotificationContainer();
        this.createNotificationBell();
        this.startSystemMonitoring();
        this.startNotificationPolling();
        console.log('🔔 AgroAgent Notification System Initialized (with live polling)');
    }

    // ==================== NOTIFICATION BELL ====================
    createNotificationBell() {
        if (document.getElementById('notif-bell-container')) return;

        const bell = document.createElement('div');
        bell.id = 'notif-bell-container';
        bell.style.cssText = `
            position: fixed; top: 18px; right: 380px; z-index: 10001;
            cursor: pointer; user-select: none;
        `;
        bell.innerHTML = `
            <div id="notif-bell" style="position: relative; width: 42px; height: 42px; background: rgba(15,23,42,0.85);
                border: 1px solid rgba(0,255,204,0.25); border-radius: 50%; display: flex; align-items: center;
                justify-content: center; backdrop-filter: blur(10px); transition: all 0.2s;">
                <i class="fa-solid fa-bell" style="color: #00ffcc; font-size: 18px;"></i>
                <span id="notif-badge" style="position: absolute; top: -4px; right: -4px; background: #ef4444;
                    color: white; font-size: 11px; font-weight: 700; min-width: 18px; height: 18px; line-height: 18px;
                    text-align: center; border-radius: 9px; padding: 0 4px; display: none;">0</span>
            </div>
        `;
        bell.onclick = () => this.togglePanel();
        document.body.appendChild(bell);

        // Create notification panel
        const panel = document.createElement('div');
        panel.id = 'notif-panel';
        panel.style.cssText = `
            position: fixed; top: 68px; right: 20px; width: 380px; max-height: 500px;
            background: rgba(15,23,42,0.97); border: 1px solid rgba(0,255,204,0.2);
            border-radius: 16px; backdrop-filter: blur(20px); z-index: 10002;
            display: none; overflow: hidden; box-shadow: 0 20px 60px rgba(0,0,0,0.5);
        `;
        panel.innerHTML = `
            <div style="padding: 16px 20px; border-bottom: 1px solid rgba(255,255,255,0.08);
                display: flex; justify-content: space-between; align-items: center;">
                <h4 style="margin: 0; color: #00ffcc; font-size: 15px;"><i class="fa-solid fa-bell"></i> Notifications</h4>
                <div style="display: flex; gap: 8px;">
                    <button id="notif-mark-all" onclick="agroNotifications.markAllRead()" style="background: none;
                        border: 1px solid rgba(255,255,255,0.15); color: #aaa; font-size: 11px; padding: 4px 10px;
                        border-radius: 6px; cursor: pointer;">Mark all read</button>
                    <button onclick="agroNotifications.togglePanel()" style="background: none; border: none;
                        color: #666; cursor: pointer; font-size: 16px; padding: 0 4px;">✕</button>
                </div>
            </div>
            <div id="notif-list" style="overflow-y: auto; max-height: 420px; padding: 8px 12px;">
                <p style="color: #666; text-align: center; padding: 2rem; font-size: 0.85rem;">No notifications yet</p>
            </div>
        `;
        document.body.appendChild(panel);

        // Close on outside click
        document.addEventListener('click', (e) => {
            if (!bell.contains(e.target) && !panel.contains(e.target) && panel.style.display !== 'none') {
                panel.style.display = 'none';
            }
        });
    }

    togglePanel() {
        const panel = document.getElementById('notif-panel');
        if (!panel) return;
        panel.style.display = panel.style.display === 'none' ? 'block' : 'none';
        if (panel.style.display === 'block') this.renderPanel();
    }

    renderPanel() {
        const list = document.getElementById('notif-list');
        if (!list) return;

        if (this.notifications.length === 0) {
            list.innerHTML = '<p style="color: #666; text-align: center; padding: 2rem; font-size: 0.85rem;">No notifications yet</p>';
            return;
        }

        list.innerHTML = this.notifications.map(n => {
            const icon = this._getTypeIcon(n.type);
            const color = this._getTypeColor(n.type);
            const ago = this._timeAgo(n.created_at);
            return `
            <div onclick="agroNotifications.markRead(${n.id})" style="padding: 12px; margin-bottom: 6px;
                background: ${n.read ? 'transparent' : 'rgba(0,255,204,0.04)'};
                border-radius: 10px; cursor: pointer; border-left: 3px solid ${n.read ? 'transparent' : color};
                transition: background 0.2s;">
                <div style="display: flex; gap: 10px; align-items: flex-start;">
                    <i class="fa-solid ${icon}" style="color: ${color}; margin-top: 3px; font-size: 14px;"></i>
                    <div style="flex: 1; min-width: 0;">
                        <div style="font-weight: ${n.read ? '400' : '600'}; font-size: 13px; color: ${n.read ? '#aaa' : '#fff'};">${n.title}</div>
                        <div style="font-size: 12px; color: #888; margin-top: 3px; line-height: 1.4;">${n.message}</div>
                        <div style="font-size: 11px; color: #555; margin-top: 4px;">${ago}</div>
                    </div>
                    ${!n.read ? '<div style="width: 8px; height: 8px; background: #00ffcc; border-radius: 50%; margin-top: 6px; flex-shrink: 0;"></div>' : ''}
                </div>
            </div>`;
        }).join('');
    }

    updateBadge() {
        const badge = document.getElementById('notif-badge');
        if (!badge) return;
        if (this.unreadCount > 0) {
            badge.style.display = 'block';
            badge.textContent = this.unreadCount > 99 ? '99+' : this.unreadCount;
        } else {
            badge.style.display = 'none';
        }
    }

    markRead(id) {
        const user = JSON.parse(localStorage.getItem('agro_user') || '{}');
        fetch('/notifications/read', {
            method: 'POST', headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({email: user.email || '', ids: [id]})
        }).catch(() => {});
        const n = this.notifications.find(n => n.id === id);
        if (n && !n.read) {
            n.read = true;
            this.unreadCount = Math.max(0, this.unreadCount - 1);
            this.updateBadge();
            this.renderPanel();
        }
    }

    markAllRead() {
        const user = JSON.parse(localStorage.getItem('agro_user') || '{}');
        fetch('/notifications/read', {
            method: 'POST', headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({email: user.email || '', ids: []})
        }).catch(() => {});
        this.notifications.forEach(n => n.read = true);
        this.unreadCount = 0;
        this.updateBadge();
        this.renderPanel();
    }

    // ==================== SERVER POLLING ====================
    startNotificationPolling() {
        // Initial fetch after 1.5s
        setTimeout(() => this.fetchNotifications(), 1500);
        // Then poll every 15 seconds
        this.pollingInterval = setInterval(() => this.fetchNotifications(), 15000);
    }

    async fetchNotifications() {
        const user = JSON.parse(localStorage.getItem('agro_user') || '{}');
        if (!user.email) return;

        try {
            const res = await fetch(`/notifications?email=${encodeURIComponent(user.email)}&limit=50`);
            if (!res.ok) return;
            const data = await res.json();

            const oldUnread = this.unreadCount;
            this.notifications = data.notifications || [];
            this.unreadCount = data.unread_count || 0;
            this.updateBadge();

            // Show toast for new unread notifications
            if (this.unreadCount > oldUnread && this.lastCheck) {
                const newOnes = this.notifications.filter(n => !n.read && new Date(n.created_at) > this.lastCheck);
                newOnes.slice(0, 3).forEach(n => {
                    this.show(n.title, n.message, this._typeToToastType(n.type), 5000);
                });
            }

            // Re-render panel if open
            const panel = document.getElementById('notif-panel');
            if (panel && panel.style.display !== 'none') this.renderPanel();

            this.lastCheck = new Date();
        } catch (e) {
            // Silent fail — server may be down
        }
    }

    _typeToToastType(type) {
        const map = {
            offer_received: 'success', email_sent: 'info', trade_update: 'info',
            auto_deal: 'success', dispute: 'warning', price_alert: 'warning',
            quality_rated: 'success'
        };
        return map[type] || 'info';
    }

    _getTypeIcon(type) {
        const map = {
            offer_received: 'fa-hand-holding-dollar', email_sent: 'fa-envelope-circle-check',
            trade_update: 'fa-truck-fast', auto_deal: 'fa-robot', dispute: 'fa-gavel',
            price_alert: 'fa-chart-line', quality_rated: 'fa-star'
        };
        return map[type] || 'fa-bell';
    }

    _getTypeColor(type) {
        const map = {
            offer_received: '#10b981', email_sent: '#3b82f6', trade_update: '#8b5cf6',
            auto_deal: '#00ffcc', dispute: '#ef4444', price_alert: '#f59e0b',
            quality_rated: '#10b981'
        };
        return map[type] || '#00ffcc';
    }

    _timeAgo(isoStr) {
        const diff = (Date.now() - new Date(isoStr).getTime()) / 1000;
        if (diff < 60) return 'Just now';
        if (diff < 3600) return Math.floor(diff / 60) + 'm ago';
        if (diff < 86400) return Math.floor(diff / 3600) + 'h ago';
        return Math.floor(diff / 86400) + 'd ago';
    }

    createNotificationContainer() {
        if (document.getElementById('agroagent-notifications')) return;

        const container = document.createElement('div');
        container.id = 'agroagent-notifications';
        container.style.cssText = `
            position: fixed;
            top: 20px;
            right: 20px;
            z-index: 10000;
            max-width: 350px;
            pointer-events: none;
        `;
        document.body.appendChild(container);
    }

    show(title, message, type = 'info', duration = 4000) {
        const notification = document.createElement('div');
        const id = Date.now() + Math.random();
        
        const colors = {
            success: { bg: '#10b981', border: '#065f46' },
            error: { bg: '#ef4444', border: '#991b1b' },
            warning: { bg: '#f59e0b', border: '#92400e' },
            info: { bg: '#00ffcc', border: '#00d4aa' }
        };

        const color = colors[type] || colors.info;

        notification.style.cssText = `
            background: ${color.bg}15;
            border: 1px solid ${color.border}30;
            border-left: 4px solid ${color.bg};
            border-radius: 12px;
            padding: 16px;
            margin-bottom: 12px;
            color: white;
            backdrop-filter: blur(10px);
            transform: translateX(400px);
            transition: all 0.3s cubic-bezier(0.175, 0.885, 0.32, 1.275);
            pointer-events: all;
            cursor: pointer;
        `;

        notification.innerHTML = `
            <div style="display: flex; align-items: start; gap: 12px;">
                <i class="fa-solid ${this.getIcon(type)}" style="color: ${color.bg}; margin-top: 2px;"></i>
                <div style="flex: 1;">
                    <div style="font-weight: 600; margin-bottom: 4px; font-size: 14px;">${title}</div>
                    <div style="font-size: 13px; color: #e5e5e5; line-height: 1.4;">${message}</div>
                </div>
                <button onclick="agroNotifications.dismiss(this.parentElement.parentElement)" 
                        style="background: none; border: none; color: #999; cursor: pointer; padding: 0; font-size: 16px;">
                    <i class="fa-solid fa-times"></i>
                </button>
            </div>
        `;

        notification.onclick = () => this.dismiss(notification);

        const container = document.getElementById('agroagent-notifications');
        container.appendChild(notification);

        // Animate in
        requestAnimationFrame(() => {
            notification.style.transform = 'translateX(0)';
        });

        // Auto dismiss
        if (duration > 0) {
            setTimeout(() => this.dismiss(notification), duration);
        }

        return notification;
    }

    dismiss(notification) {
        if (!notification.parentElement) return;
        
        notification.style.transform = 'translateX(400px)';
        notification.style.opacity = '0';
        
        setTimeout(() => {
            if (notification.parentElement) {
                notification.parentElement.removeChild(notification);
            }
        }, 300);
    }

    getIcon(type) {
        const icons = {
            success: 'fa-check-circle',
            error: 'fa-exclamation-circle',
            warning: 'fa-exclamation-triangle',
            info: 'fa-info-circle'
        };
        return icons[type] || icons.info;
    }

    startSystemMonitoring() {
        // Monitor API connections
        this.monitorAPIs();
        
        // Show welcome notification after 2 seconds
        setTimeout(() => {
            this.show(
                'AgroAgent System Ready',
                'All AI agents are operational with live notifications enabled',
                'success'
            );
        }, 2000);
    }

    monitorAPIs() {
        // Check health every 60s, occasionally show data refresh notice
        setInterval(async () => {
            try {
                await fetch('/api/health').then(r => r.json());
            } catch (error) {
                this.show('Connection Issue', 'Server connection lost. Retrying...', 'error', 4000);
            }
        }, 60000);
    }

    // Market price alerts
    priceAlert(crop, price, change) {
        const type = change > 0 ? 'success' : change < 0 ? 'warning' : 'info';
        const direction = change > 0 ? 'increased' : change < 0 ? 'decreased' : 'stable';
        
        this.show(
            `${crop} Price Alert`,
            `${crop} has ${direction} to UGX ${price.toLocaleString()}/kg`,
            type,
            5000
        );
    }

    // Disease detection alerts
    diseaseAlert(disease, confidence) {
        this.show(
            'Disease Detection Alert',
            `${disease} detected with ${confidence}% confidence. Check Sentinel Vision for details.`,
            'warning',
            6000
        );
    }

    // Credit score updates
    creditUpdate(newScore, change) {
        const type = change > 0 ? 'success' : 'info';
        this.show(
            'Credit Score Update',
            `Your blockchain credit score is now ${newScore} (${change > 0 ? '+' : ''}${change})`,
            type,
            4000
        );
    }
}

// Initialize global notification system
const agroNotifications = new AgroAgentNotifications();

// Export for global use
window.agroNotifications = agroNotifications;