/**
 * Utility Functions for Placement System
 * Includes: Toast notifications, Modals, Form validation, Pagination
 */

// ============================================================================
// TOAST NOTIFICATIONS
// ============================================================================

/**
 * Show a toast notification
 * @param {string} message - Message to display
 * @param {string} type - Type: 'success', 'error', 'warning', 'info'
 * @param {number} duration - Duration in milliseconds (default: 5000)
 */
function showToast(message, type = 'info', duration = 5000) {
    const toastContainer = document.getElementById('toastContainer') || createToastContainer();
    
    const toastId = 'toast-' + Date.now();
    const bgColor = {
        'success': 'bg-success',
        'error': 'bg-danger',
        'warning': 'bg-warning',
        'info': 'bg-info'
    }[type] || 'bg-info';
    
    const icon = {
        'success': '✓',
        'error': '✕',
        'warning': '⚠',
        'info': 'ℹ'
    }[type] || 'ℹ';
    
    const toastHTML = `
        <div id="${toastId}" class="toast show" role="alert" aria-live="assertive" aria-atomic="true">
            <div class="toast-header ${bgColor} text-white">
                <strong class="me-auto">${icon} ${type.charAt(0).toUpperCase() + type.slice(1)}</strong>
                <button type="button" class="btn-close btn-close-white" data-bs-dismiss="toast" aria-label="Close"></button>
            </div>
            <div class="toast-body">
                ${message}
            </div>
        </div>
    `;
    
    toastContainer.insertAdjacentHTML('beforeend', toastHTML);
    
    const toastElement = document.getElementById(toastId);
    const toast = new bootstrap.Toast(toastElement, {
        autohide: true,
        delay: duration
    });
    
    toast.show();
    
    // Remove element after hiding
    toastElement.addEventListener('hidden.bs.toast', () => {
        toastElement.remove();
    });
}

function createToastContainer() {
    const container = document.createElement('div');
    container.id = 'toastContainer';
    container.className = 'position-fixed bottom-0 end-0 p-3';
    container.style.zIndex = '1100';
    container.setAttribute('aria-live', 'polite');
    container.setAttribute('aria-atomic', 'true');
    document.body.appendChild(container);
    return container;
}

// ============================================================================
// MODALS
// ============================================================================

/**
 * Show a confirmation modal
 * @param {string} title - Modal title
 * @param {string} message - Modal message
 * @param {Function} onConfirm - Callback function when confirmed
 * @param {string} confirmText - Confirm button text (default: 'Confirm')
 * @param {string} cancelText - Cancel button text (default: 'Cancel')
 */
function showConfirmModal(title, message, onConfirm, confirmText = 'Confirm', cancelText = 'Cancel') {
    const modalId = 'confirmModal-' + Date.now();
    
    const modalHTML = `
        <div class="modal fade" id="${modalId}" tabindex="-1" aria-labelledby="${modalId}Label" aria-hidden="true">
            <div class="modal-dialog">
                <div class="modal-content">
                    <div class="modal-header">
                        <h5 class="modal-title" id="${modalId}Label">${title}</h5>
                        <button type="button" class="btn-close" data-bs-dismiss="modal" aria-label="Close"></button>
                    </div>
                    <div class="modal-body">
                        ${message}
                    </div>
                    <div class="modal-footer">
                        <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">${cancelText}</button>
                        <button type="button" class="btn btn-primary" id="${modalId}Confirm">${confirmText}</button>
                    </div>
                </div>
            </div>
        </div>
    `;
    
    document.body.insertAdjacentHTML('beforeend', modalHTML);
    const modalElement = document.getElementById(modalId);
    const modal = new bootstrap.Modal(modalElement);
    
    document.getElementById(modalId + 'Confirm').addEventListener('click', () => {
        modal.hide();
        if (onConfirm) onConfirm();
        modalElement.remove();
    });
    
    modalElement.addEventListener('hidden.bs.modal', () => {
        modalElement.remove();
    });
    
    modal.show();
}

/**
 * Show an info modal
 * @param {string} title - Modal title
 * @param {string} message - Modal message
 */
function showInfoModal(title, message) {
    const modalId = 'infoModal-' + Date.now();
    
    const modalHTML = `
        <div class="modal fade" id="${modalId}" tabindex="-1" aria-labelledby="${modalId}Label" aria-hidden="true">
            <div class="modal-dialog">
                <div class="modal-content">
                    <div class="modal-header">
                        <h5 class="modal-title" id="${modalId}Label">${title}</h5>
                        <button type="button" class="btn-close" data-bs-dismiss="modal" aria-label="Close"></button>
                    </div>
                    <div class="modal-body">
                        ${message}
                    </div>
                    <div class="modal-footer">
                        <button type="button" class="btn btn-primary" data-bs-dismiss="modal">OK</button>
                    </div>
                </div>
            </div>
        </div>
    `;
    
    document.body.insertAdjacentHTML('beforeend', modalHTML);
    const modalElement = document.getElementById(modalId);
    const modal = new bootstrap.Modal(modalElement);
    
    modalElement.addEventListener('hidden.bs.modal', () => {
        modalElement.remove();
    });
    
    modal.show();
}

// ============================================================================
// FORM VALIDATION
// ============================================================================

/**
 * Validate email format
 * @param {string} email - Email to validate
 * @returns {boolean}
 */
function validateEmail(email) {
    const re = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    return re.test(email);
}

/**
 * Validate password strength (for registration/password creation only)
 * @param {string} password - Password to validate
 * @returns {Object} {valid: boolean, message: string, strength: string}
 */
function validatePasswordStrength(password) {
    const checks = {
        length: password.length >= 8,
        uppercase: /[A-Z]/.test(password),
        lowercase: /[a-z]/.test(password),
        number: /[0-9]/.test(password),
        special: /[!@#$%^&*(),.?":{}|<>]/.test(password)
    };
    
    const passedChecks = Object.values(checks).filter(v => v).length;
    
    let strength = 'weak';
    let message = '';
    
    if (!checks.length) {
        message = 'Password must be at least 8 characters long';
    } else if (!checks.uppercase) {
        message = 'Password must contain at least one uppercase letter';
    } else if (!checks.lowercase) {
        message = 'Password must contain at least one lowercase letter';
    } else if (!checks.number) {
        message = 'Password must contain at least one number';
    }
    
    if (passedChecks >= 4) strength = 'strong';
    else if (passedChecks >= 3) strength = 'medium';
    
    return { 
        valid: checks.length && checks.uppercase && checks.lowercase && checks.number,
        message: message,
        strength: strength
    };
}

/**
 * Add validation to login forms (simple validation only)
 * @param {HTMLFormElement} form - Login form element
 */
function addLoginFormValidation(form) {
    const emailField = form.querySelector('input[type="email"]');
    const passwordField = form.querySelector('input[type="password"]');
    
    if (emailField) {
        emailField.addEventListener('blur', () => {
            if (!emailField.value.trim()) {
                emailField.classList.add('is-invalid');
                showFieldError(emailField, 'Email is required');
            } else if (!validateEmail(emailField.value)) {
                emailField.classList.add('is-invalid');
                showFieldError(emailField, 'Enter a valid email address');
            } else {
                emailField.classList.remove('is-invalid');
                hideFieldError(emailField);
            }
        });
        
        emailField.addEventListener('input', () => {
            if (emailField.classList.contains('is-invalid')) {
                emailField.classList.remove('is-invalid');
                hideFieldError(emailField);
            }
        });
    }
    
    if (passwordField) {
        passwordField.addEventListener('blur', () => {
            if (!passwordField.value) {
                passwordField.classList.add('is-invalid');
                showFieldError(passwordField, 'Password is required');
            } else {
                passwordField.classList.remove('is-invalid');
                hideFieldError(passwordField);
            }
        });
        
        passwordField.addEventListener('input', () => {
            if (passwordField.classList.contains('is-invalid')) {
                passwordField.classList.remove('is-invalid');
                hideFieldError(passwordField);
            }
        });
    }
    
    // Form submission validation
    form.addEventListener('submit', (e) => {
        let hasErrors = false;
        
        if (emailField && !emailField.value.trim()) {
            emailField.classList.add('is-invalid');
            showFieldError(emailField, 'Email is required');
            hasErrors = true;
        } else if (emailField && !validateEmail(emailField.value)) {
            emailField.classList.add('is-invalid');
            showFieldError(emailField, 'Enter a valid email address');
            hasErrors = true;
        }
        
        if (passwordField && !passwordField.value) {
            passwordField.classList.add('is-invalid');
            showFieldError(passwordField, 'Password is required');
            hasErrors = true;
        }
        
        if (hasErrors) {
            e.preventDefault();
        }
    });
}

/**
 * Add validation to registration/password forms (with strength validation)
 * @param {HTMLFormElement} form - Registration form element
 */
function addRegistrationFormValidation(form) {
    const emailFields = form.querySelectorAll('input[type="email"]');
    emailFields.forEach(field => {
        field.addEventListener('blur', () => {
            if (field.value && !validateEmail(field.value)) {
                field.classList.add('is-invalid');
                showFieldError(field, 'Please enter a valid email address');
            } else {
                field.classList.remove('is-invalid');
                field.classList.add('is-valid');
                hideFieldError(field);
            }
        });
    });
    
    const passwordFields = form.querySelectorAll('input[type="password"]');
    passwordFields.forEach(field => {
        if (field.name === 'password' && !field.name.includes('confirm')) {
            field.addEventListener('input', () => {
                const validation = validatePasswordStrength(field.value);
                if (field.value && !validation.valid) {
                    field.classList.add('is-invalid');
                    showFieldError(field, validation.message);
                } else if (field.value) {
                    field.classList.remove('is-invalid');
                    field.classList.add('is-valid');
                    hideFieldError(field);
                }
            });
        }
    });
    
    // Password confirmation matching
    const confirmPasswordFields = form.querySelectorAll('input[name*="confirm"], input[name*="Confirm"]');
    confirmPasswordFields.forEach(confirmField => {
        const passwordField = form.querySelector('input[name="password"]') || 
                             form.querySelector('input[type="password"]:not([name*="confirm"])');
        if (passwordField) {
            confirmField.addEventListener('blur', () => {
                if (confirmField.value !== passwordField.value) {
                    confirmField.classList.add('is-invalid');
                    showFieldError(confirmField, 'Passwords do not match');
                } else {
                    confirmField.classList.remove('is-invalid');
                    confirmField.classList.add('is-valid');
                    hideFieldError(confirmField);
                }
            });
        }
    });
}

function showFieldError(field, message) {
    let feedback = field.parentElement.querySelector('.invalid-feedback');
    if (!feedback) {
        feedback = document.createElement('div');
        feedback.className = 'invalid-feedback';
        field.parentElement.appendChild(feedback);
    }
    feedback.textContent = message;
    feedback.style.display = 'block';
}

function hideFieldError(field) {
    const feedback = field.parentElement.querySelector('.invalid-feedback');
    if (feedback) {
        feedback.style.display = 'none';
    }
}

// ============================================================================
// PAGINATION
// ============================================================================

/**
 * Initialize pagination for tables
 * @param {string} tableId - ID of table element
 * @param {number} itemsPerPage - Items per page (default: 10)
 */
function initPagination(tableId, itemsPerPage = 10) {
    const table = document.getElementById(tableId);
    if (!table) return;
    
    const tbody = table.querySelector('tbody');
    if (!tbody) return;
    
    const rows = Array.from(tbody.querySelectorAll('tr'));
    const totalPages = Math.ceil(rows.length / itemsPerPage);
    
    if (totalPages <= 1) return; // No pagination needed
    
    // Hide all rows initially
    rows.forEach(row => row.style.display = 'none');
    
    // Show first page
    rows.slice(0, itemsPerPage).forEach(row => row.style.display = '');
    
    // Create pagination controls
    const paginationContainer = document.createElement('div');
    paginationContainer.className = 'd-flex justify-content-center mt-3';
    paginationContainer.innerHTML = createPaginationHTML(totalPages, 1);
    
    table.parentElement.appendChild(paginationContainer);
    
    // Add event listeners
    paginationContainer.addEventListener('click', (e) => {
        if (e.target.classList.contains('page-link')) {
            e.preventDefault();
            const page = parseInt(e.target.dataset.page);
            if (page && page >= 1 && page <= totalPages) {
                showPage(rows, page, itemsPerPage);
                paginationContainer.innerHTML = createPaginationHTML(totalPages, page);
            }
        }
    });
}

function showPage(rows, page, itemsPerPage) {
    const start = (page - 1) * itemsPerPage;
    const end = start + itemsPerPage;
    
    rows.forEach((row, index) => {
        row.style.display = (index >= start && index < end) ? '' : 'none';
    });
}

function createPaginationHTML(totalPages, currentPage) {
    let html = '<nav><ul class="pagination">';
    
    // Previous button
    html += `<li class="page-item ${currentPage === 1 ? 'disabled' : ''}">
        <a class="page-link" href="#" data-page="${currentPage - 1}">Previous</a>
    </li>`;
    
    // Page numbers
    for (let i = 1; i <= totalPages; i++) {
        if (i === 1 || i === totalPages || (i >= currentPage - 2 && i <= currentPage + 2)) {
            html += `<li class="page-item ${i === currentPage ? 'active' : ''}">
                <a class="page-link" href="#" data-page="${i}">${i}</a>
            </li>`;
        } else if (i === currentPage - 3 || i === currentPage + 3) {
            html += '<li class="page-item disabled"><span class="page-link">...</span></li>';
        }
    }
    
    // Next button
    html += `<li class="page-item ${currentPage === totalPages ? 'disabled' : ''}">
        <a class="page-link" href="#" data-page="${currentPage + 1}">Next</a>
    </li>`;
    
    html += '</ul></nav>';
    return html;
}

// ============================================================================
// INITIALIZATION
// ============================================================================

// Initialize on page load
document.addEventListener('DOMContentLoaded', () => {
    // Add validation to forms based on their type
    document.querySelectorAll('form').forEach(form => {
        const formAction = form.action || '';
        const formDataType = form.dataset.formType;
        const submitButton = form.querySelector('button[type="submit"]');
        const submitButtonText = submitButton ? submitButton.textContent : '';
        
        const isLoginForm = formDataType === 'login' || 
                           formAction.includes('/login') || 
                           submitButtonText.includes('Sign In');
                           
        const isRegistrationForm = formAction.includes('/register') || 
                                  formAction.includes('/reset') ||
                                  formAction.includes('/change-password') ||
                                  form.querySelector('input[name="confirm_password"]');
        
        if (isLoginForm) {
            addLoginFormValidation(form);
        } else if (isRegistrationForm) {
            addRegistrationFormValidation(form);
        }
    });
    
    // Show flash messages as toasts
    const flashMessages = document.querySelectorAll('.alert');
    flashMessages.forEach(alert => {
        const message = alert.textContent.trim();
        const category = alert.classList.contains('alert-success') ? 'success' :
                        alert.classList.contains('alert-danger') ? 'error' :
                        alert.classList.contains('alert-warning') ? 'warning' : 'info';
        showToast(message, category);
    });
    
    // Initialize pagination for tables with data-paginate attribute
    document.querySelectorAll('table[data-paginate]').forEach(table => {
        const itemsPerPage = parseInt(table.dataset.itemsPerPage) || 10;
        initPagination(table.id, itemsPerPage);
    });
});

// Export functions for global use
window.showToast = showToast;
window.showConfirmModal = showConfirmModal;
window.showInfoModal = showInfoModal;
window.validateEmail = validateEmail;
window.validatePasswordStrength = validatePasswordStrength;
window.addLoginFormValidation = addLoginFormValidation;
window.addRegistrationFormValidation = addRegistrationFormValidation;

