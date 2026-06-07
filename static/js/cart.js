// =======================================================
// 🛒 BraOS WORKING SHOP ENGINE Interaction Script
// =======================================================

// Updates quantity using the unique cart key string mapping
function updateQty(cartKey, newQty) {
    const qty = parseInt(newQty);
    if (isNaN(qty) || qty < 1) return;

    fetch('/update_qty', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify({
            cartKey: cartKey,
            qty: qty
        })
    })
    .then(response => response.json())
    .then(data => {
        if (data.status === 'updated') {
            window.location.reload();
        } else {
            console.error("Failed to update registry database partition:", data.message);
        }
    })
    .catch(err => console.error("Error communicating with session registry:", err));
}

// Drops item via cartKey
function removeFromCart(cartKey) {
    fetch('/remove_from_cart', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify({ cartKey: cartKey })
    })
    .then(response => response.json())
    .then(data => {
        if (data.status === 'removed') {
            window.location.reload();
        }
    })
    .catch(err => console.error("Error dropping partition row:", err));
}

// Routes to purchase checkout screen terminal
function checkout() {
    window.location.href = '/checkout';
}

// =======================================================
// 🌐 RETRO SYSTEM LANGUAGE SWITCH ENGINE
// =======================================================
function toggleLang() {
    const currentLang = localStorage.getItem('lang') === 'bn' ? 'en' : 'bn';
    localStorage.setItem('lang', currentLang);
    applyLang(currentLang);
}

function applyLang(lang) {
    document.querySelectorAll('.label-en').forEach(el => {
        el.style.display = lang === 'en' ? 'inline' : 'none';
    });
    document.querySelectorAll('.label-bn').forEach(el => {
        el.style.display = lang === 'bn' ? 'inline' : 'none';
    });
}

// Initialize interface layout languages once windows frame loads
document.addEventListener('DOMContentLoaded', () => {
    const savedLang = localStorage.getItem('lang') || 'en';
    applyLang(savedLang);
});