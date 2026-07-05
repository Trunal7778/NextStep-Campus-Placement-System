// Notifications System
(function() {
    'use strict';

    const notificationAPI = {
        getNotifications: () => fetch('/api/notifications/').then(r => r.json()),
        getUnreadCount: () => fetch('/api/notifications/unread-count').then(r => r.json()),
        markAsRead: (id) => fetch(`/api/notifications/${id}/read`, { method: 'POST' }).then(r => r.json()),
        markAllAsRead: () => fetch('/api/notifications/mark-all-read', { method: 'POST' }).then(r => r.json()),
        deleteNotification: (id) => fetch(`/api/notifications/${id}`, { method: 'DELETE' }).then(r => r.json())
    };

    function updateNotificationBadge(count) {
        const badge = document.getElementById('notification-badge');
        if (badge) {
            if (count > 0) {
                badge.textContent = count > 99 ? '99+' : count;
                badge.style.display = 'block';
            } else {
                badge.style.display = 'none';
            }
        }
    }

    function getNotificationIcon(type) {
        const icons = {
            'success': '<i class="bi bi-check-circle-fill text-success"></i>',
            'error': '<i class="bi bi-exclamation-circle-fill text-danger"></i>',
            'warning': '<i class="bi bi-exclamation-triangle-fill text-warning"></i>',
            'info': '<i class="bi bi-info-circle-fill text-primary"></i>'
        };
        return icons[type] || icons['info'];
    }

    function getTimeAgo(dateString) {
        const date = new Date(dateString);
        const now = new Date();
        const seconds = Math.floor((now - date) / 1000);

        if (seconds < 60) return 'Just now';
        if (seconds < 3600) return `${Math.floor(seconds / 60)}m ago`;
        if (seconds < 86400) return `${Math.floor(seconds / 3600)}h ago`;
        if (seconds < 604800) return `${Math.floor(seconds / 86400)}d ago`;
        return date.toLocaleDateString();
    }

    function renderNotifications(notifications) {
        const container = document.getElementById('notifications-container');
        if (!container) return;

        if (!notifications || notifications.length === 0) {
            container.innerHTML = `
                <div class="text-center py-4 text-muted">
                    <i class="bi bi-bell-slash" style="font-size: 2rem;"></i>
                    <p class="mb-0 mt-2">No new notifications</p>
                </div>
            `;
            return;
        }

        container.innerHTML = notifications.map(n => `
            <div class="notification-item p-3 border-bottom ${n.is_read ? '' : 'bg-light'}" 
                 data-id="${n.id}" 
                 style="cursor: pointer;">
                <div class="d-flex align-items-start">
                    <div class="me-2 mt-1">
                        ${getNotificationIcon(n.type)}
                    </div>
                    <div class="flex-grow-1">
                        <h6 class="mb-1 fw-bold" style="font-size: 0.9rem;">${n.title}</h6>
                        <p class="mb-1 text-muted" style="font-size: 0.85rem;">${n.message}</p>
                        <small class="text-muted">${getTimeAgo(n.created_at)}</small>
                    </div>
                    ${!n.is_read ? '<span class="badge bg-primary rounded-pill ms-2">New</span>' : ''}
                </div>
            </div>
        `).join('');

        // Add click handlers
        container.querySelectorAll('.notification-item').forEach(item => {
            item.addEventListener('click', async function() {
                const id = this.dataset.id;
                const notification = notifications.find(n => n.id == id);
                
                // Mark as read
                if (!notification.is_read) {
                    await notificationAPI.markAsRead(id);
                    this.classList.remove('bg-light');
                    this.querySelector('.badge')?.remove();
                    loadNotifications(); // Refresh to update count
                }
                
                // Navigate to link if exists
                if (notification.link) {
                    window.location.href = notification.link;
                }
            });
        });
    }

    async function loadNotifications() {
        try {
            const data = await notificationAPI.getNotifications();
            renderNotifications(data.notifications);
            updateNotificationBadge(data.unread_count);
        } catch (error) {
            console.error('Failed to load notifications:', error);
        }
    }

    async function loadUnreadCount() {
        try {
            const data = await notificationAPI.getUnreadCount();
            updateNotificationBadge(data.count);
        } catch (error) {
            console.error('Failed to load unread count:', error);
        }
    }

    // Initialize on page load
    document.addEventListener('DOMContentLoaded', function() {
        const notificationMenu = document.getElementById('notificationMenu');
        const markAllReadBtn = document.getElementById('mark-all-read');

        if (notificationMenu) {
            // Load notifications when dropdown opens
            notificationMenu.addEventListener('click', function() {
                loadNotifications();
            });

            // Load unread count on page load
            loadUnreadCount();

            // Refresh count every 30 seconds
            setInterval(loadUnreadCount, 30000);
        }

        if (markAllReadBtn) {
            markAllReadBtn.addEventListener('click', async function(e) {
                e.preventDefault();
                try {
                    await notificationAPI.markAllAsRead();
                    loadNotifications(); // Refresh
                } catch (error) {
                    console.error('Failed to mark all as read:', error);
                }
            });
        }
    });

    // Show toast notifications for real-time updates (optional)
    window.showNotificationToast = function(title, message, type = 'info') {
        // Create toast container if it doesn't exist
        let toastContainer = document.getElementById('toast-container');
        if (!toastContainer) {
            toastContainer = document.createElement('div');
            toastContainer.id = 'toast-container';
            toastContainer.className = 'position-fixed bottom-0 end-0 p-3';
            toastContainer.style.zIndex = '9999';
            document.body.appendChild(toastContainer);
        }

        const toastId = 'toast-' + Date.now();
        const toast = document.createElement('div');
        toast.className = `toast align-items-center text-white bg-${type === 'error' ? 'danger' : type === 'success' ? 'success' : 'primary'} border-0`;
        toast.id = toastId;
        toast.setAttribute('role', 'alert');
        toast.setAttribute('aria-live', 'assertive');
        toast.setAttribute('aria-atomic', 'true');
        toast.innerHTML = `
            <div class="d-flex">
                <div class="toast-body">
                    <strong>${title}</strong><br>
                    ${message}
                </div>
                <button type="button" class="btn-close btn-close-white me-2 m-auto" data-bs-dismiss="toast"></button>
            </div>
        `;

        toastContainer.appendChild(toast);
        const bsToast = new bootstrap.Toast(toast, { delay: 5000 });
        bsToast.show();

        // Remove from DOM after hidden
        toast.addEventListener('hidden.bs.toast', function() {
            toast.remove();
        });

        // Refresh notification count
        loadUnreadCount();
    };

})();
