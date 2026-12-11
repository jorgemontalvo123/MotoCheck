document.addEventListener('DOMContentLoaded', function() {
    const flashMessages = document.querySelectorAll('.flash');
    flashMessages.forEach(function(msg) {
        setTimeout(function() {
            msg.style.opacity = '0';
            msg.style.transform = 'translateY(-10px)';
            msg.style.transition = 'opacity 0.3s ease, transform 0.3s ease';
            setTimeout(function() {
                msg.remove();
            }, 300);
        }, 5000);
    });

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
    });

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
});

function showFlash(message, category = 'success') {
    const container = document.querySelector('.flash-messages') || createFlashContainer();
    const flash = document.createElement('div');
    flash.className = `flash flash-${category}`;
    flash.textContent = message;
    container.appendChild(flash);

    setTimeout(function() {
        flash.style.opacity = '0';
        flash.style.transform = 'translateY(-10px)';
        flash.style.transition = 'opacity 0.3s ease, transform 0.3s ease';
        setTimeout(function() {
            flash.remove();
        }, 300);
    }, 5000);
}

function createFlashContainer() {
    const container = document.createElement('div');
    container.className = 'flash-messages';
    const main = document.querySelector('.main');
    if (main && main.firstChild) {
        main.insertBefore(container, main.firstChild);
    }
    return container;
}