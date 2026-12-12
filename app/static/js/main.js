document.addEventListener('DOMContentLoaded', function() {
    initSidebar();
    initFlashMessages();
    initFormValidation();
    initNumberInputs();
});

function initSidebar() {
    const sidebar = document.getElementById('sidebar');
    const sidebarToggle = document.getElementById('sidebarToggle');
    const mobileMenuToggle = document.getElementById('mobileMenuToggle');
    const sidebarOverlay = document.getElementById('sidebarOverlay');

    if (!sidebar || !sidebarToggle || !mobileMenuToggle || !sidebarOverlay) return;

    const sidebarIcon = sidebarToggle.querySelector('svg');

    function setSidebarCollapsed(collapsed) {
        sidebar.classList.toggle('collapsed', collapsed);
        sidebarToggle.setAttribute('aria-expanded', collapsed.toString());
        if (sidebarIcon) {
            sidebarIcon.style.transform = collapsed ? 'rotate(180deg)' : 'rotate(0deg)';
        }
        localStorage.setItem('sidebarCollapsed', collapsed.toString());
    }

    function setSidebarOpen(open) {
        sidebar.classList.toggle('open', open);
        sidebarOverlay.classList.toggle('open', open);
        mobileMenuToggle.setAttribute('aria-expanded', open.toString());
        document.body.style.overflow = open ? 'hidden' : '';
    }

    const savedCollapsed = localStorage.getItem('sidebarCollapsed') === 'true';
    if (savedCollapsed && window.innerWidth > 1024) {
        setSidebarCollapsed(true);
    }

    sidebarToggle.addEventListener('click', function() {
        const isCollapsed = sidebar.classList.contains('collapsed');
        setSidebarCollapsed(!isCollapsed);
    });

    mobileMenuToggle.addEventListener('click', function() {
        const isOpen = sidebar.classList.contains('open');
        setSidebarOpen(!isOpen);
    });

    sidebarOverlay.addEventListener('click', function() {
        setSidebarOpen(false);
    });

    document.addEventListener('keydown', function(e) {
        if (e.key === 'Escape' && sidebar.classList.contains('open')) {
            setSidebarOpen(false);
        }
    });

    window.addEventListener('resize', function() {
        if (window.innerWidth > 1024) {
            setSidebarOpen(false);
        }
    });

    const navItems = sidebar.querySelectorAll('.nav-item');
    navItems.forEach(item => {
        item.addEventListener('click', function() {
            if (window.innerWidth <= 1024) {
                setSidebarOpen(false);
            }
        });
    });
}

function initFlashMessages() {
    const container = document.getElementById('flashMessages');
    if (!container) return;

    const flashes = container.querySelectorAll('.flash');
    flashes.forEach(function(flash) {
        const closeBtn = flash.querySelector('.flash-close');
        if (closeBtn) {
            closeBtn.addEventListener('click', function() {
                dismissFlash(flash);
            });
        }

        setTimeout(function() {
            dismissFlash(flash);
        }, 6000);
    });
}

function dismissFlash(flash) {
    flash.style.opacity = '0';
    flash.style.transform = 'translateX(100%)';
    flash.style.transition = 'opacity 0.3s ease, transform 0.3s ease';
    setTimeout(function() {
        flash.remove();
    }, 300);
}

function initFormValidation() {
    const forms = document.querySelectorAll('form[novalidate]');
    forms.forEach(function(form) {
        form.addEventListener('submit', function(e) {
            if (!form.checkValidity()) {
                e.preventDefault();
                e.stopPropagation();
                const firstInvalid = form.querySelector(':invalid');
                if (firstInvalid) {
                    firstInvalid.focus();
                    firstInvalid.reportValidity();
                }
            }
        });

        const inputs = form.querySelectorAll('input, select, textarea');
        inputs.forEach(input => {
            input.addEventListener('blur', function() {
                if (this.checkValidity()) {
                    this.classList.remove('invalid');
                } else {
                    this.classList.add('invalid');
                }
            });
        });
    });
}

function initNumberInputs() {
    const kmInputs = document.querySelectorAll('input[name="km"]');
    kmInputs.forEach(function(input) {
        input.addEventListener('input', function() {
            if (this.validity.rangeUnderflow) {
                this.setCustomValidity('El kilometraje debe ser mayor o igual al mínimo permitido');
            } else {
                this.setCustomValidity('');
            }
        });
    });

    const dateInputs = document.querySelectorAll('input[name="date"]');
    dateInputs.forEach(function(input) {
        input.addEventListener('input', function() {
            if (this.validity.rangeOverflow) {
                this.setCustomValidity('La fecha no puede ser futura');
            } else {
                this.setCustomValidity('');
            }
        });
    });

    const plateInput = document.querySelector('input[name="license_plate"]');
    if (plateInput) {
        plateInput.addEventListener('input', function() {
            this.value = this.value.toUpperCase();
        });
    }
}

function showFlash(message, category = 'success') {
    const container = document.getElementById('flashMessages');
    if (!container) return;

    const flash = document.createElement('div');
    flash.className = `flash flash-${category}`;
    flash.setAttribute('role', 'alert');
    flash.innerHTML = `
        <svg class="flash-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
            ${category === 'success' ? '<path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"></path><polyline points="22 4 12 14.01 9 11.01"></polyline>' : ''}
            ${category === 'error' ? '<circle cx="12" cy="12" r="10"></circle><line x1="15" y1="9" x2="9" y2="15"></line><line x1="9" y1="9" x2="15" y2="15"></line>' : ''}
            ${category === 'warning' ? '<path d="M10.29 3.86L1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z"></path><line x1="12" y1="9" x2="12" y2="13"></line><line x1="12" y1="17" x2="12.01" y2="17"></line>' : ''}
            ${category === 'info' ? '<circle cx="12" cy="12" r="10"></circle><line x1="12" y1="16" x2="12" y2="12"></line><line x1="12" y1="8" x2="12.01" y2="12"></line>' : ''}
        </svg>
        <div class="flash-content">
            <div class="flash-title">${category === 'success' ? 'Éxito' : category === 'error' ? 'Error' : category === 'warning' ? 'Advertencia' : 'Información'}</div>
            <div class="flash-message">${message}</div>
        </div>
        <button class="flash-close" aria-label="Cerrar notificación">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
                <line x1="18" y1="6" x2="6" y2="18"></line>
                <line x1="6" y1="6" x2="18" y2="18"></line>
            </svg>
        </button>
    `;

    const closeBtn = flash.querySelector('.flash-close');
    closeBtn.addEventListener('click', function() {
        dismissFlash(flash);
    });

    container.appendChild(flash);

    setTimeout(function() {
        dismissFlash(flash);
    }, 6000);
}