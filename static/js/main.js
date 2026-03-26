function updateAeroClock() {
    const clockElement = document.getElementById('aero-clock');
    if (!clockElement) return;

    const now = new Date();
    const timeString = now.toLocaleTimeString('pt-BR', { 
        hour: '2-digit', 
        minute: '2-digit', 
        second: '2-digit' 
    });
    const dateString = now.toLocaleDateString('pt-BR');
    clockElement.innerText = `${dateString} ${timeString}`;
}

/**
 * Common toggle functionality for forms
 * @param {string} triggerId - ID of the checkbox/radio
 * @param {string} targetId - ID of the element to show/hide
 */
function setupToggle(triggerId, targetId) {
    const trigger = document.getElementById(triggerId);
    const target = document.getElementById(targetId);
    
    if (trigger && target) {
        const toggle = () => {
            if (trigger.checked) {
                target.classList.remove('hidden');
                // Adiciona um pequeno efeito de transição
                target.style.opacity = 0;
                setTimeout(() => target.style.opacity = 1, 50);
            } else {
                target.classList.add('hidden');
                target.style.opacity = 0;
            }
        };
        target.style.transition = 'opacity 0.3s ease';
        trigger.addEventListener('change', toggle);
        toggle(); // Initial state
    }
}

/**
 * Modal visibility helpers
 */
function openModal(id) {
    const el = document.getElementById(id);
    if (el) el.classList.add('active');
}

function closeModal(id) {
    const el = document.getElementById(id);
    if (el) el.classList.remove('active');
}

/**
 * Specialized: Unit Edit Modal
 */
function openEditUnit(id, name) {
    const idInput = document.getElementById('edit-id');
    const nameInput = document.getElementById('edit-name');
    if (idInput) idInput.value = id;
    if (nameInput) nameInput.value = name;
    openModal('edit-overlay');
}

/**
 * Specialized: Vehicle Form Ownership Toggle
 */
function setupOwnershipToggle() {
    const select = document.getElementById('ownership_type');
    const target = document.getElementById('mileage_group');
    if (select && target) {
        const update = () => {
            if (select.value === 'RENTED') {
                target.classList.remove('hidden');
                target.style.opacity = 0;
                setTimeout(() => target.style.opacity = 1, 50);
            } else {
                target.classList.add('hidden');
                target.style.opacity = 0;
            }
        };
        target.style.transition = 'opacity 0.3s ease';
        select.addEventListener('change', update);
        update();
    }
}

// Initialize on DOMContentLoaded
document.addEventListener('DOMContentLoaded', () => {
    updateAeroClock();
    setInterval(updateAeroClock, 1000);

    // Profile Toggle: Driver Request
    setupToggle('req-check', 'driver-fields');

    // Vehicle Form Toggle
    setupOwnershipToggle();
});
