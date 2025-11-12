// PROJECT_A: Pre-Improvement Cart
// Key feature: NO REAL-TIME UPDATES
// Totals only update after full page refresh

const TAX_RATE = 0.08;
const PRODUCTS = [
    { id: 1, name: 'Laptop', price: 999.99, emoji: '💻' },
    { id: 2, name: 'Wireless Mouse', price: 29.99, emoji: '🖱️' },
    { id: 3, name: 'USB-C Cable', price: 15.50, emoji: '🔌' },
    { id: 4, name: 'Monitor Stand', price: 45.00, emoji: '📺' }
];

let cart = [];
let staleTotal = 0; // Stale total - does NOT update with interactions

document.addEventListener('DOMContentLoaded', () => {
    initializeCart();
    renderCart();
    calculateAndDisplayTotals();

    document.getElementById('refresh-btn').addEventListener('click', () => {
        location.reload(); // Force page reload to update totals
    });

    document.getElementById('checkout-btn').addEventListener('click', () => {
        showNotification('Proceed to checkout with current cart', 'success');
    });
});

function initializeCart() {
    cart = PRODUCTS.map(product => ({
        id: product.id,
        name: product.name,
        price: product.price,
        emoji: product.emoji,
        quantity: 1
    }));
}

function renderCart() {
    const cartItemsContainer = document.getElementById('cart-items');
    cartItemsContainer.innerHTML = '';

    if (cart.length === 0) {
        cartItemsContainer.innerHTML = '<div class="empty-cart"><p>Your cart is empty</p></div>';
        return;
    }

    cart.forEach(item => {
        const itemElement = createCartItemElement(item);
        cartItemsContainer.appendChild(itemElement);
    });
}

function createCartItemElement(item) {
    const div = document.createElement('div');
    div.className = 'cart-item';
    div.dataset.productId = item.id;

    const itemTotal = (item.price * item.quantity).toFixed(2);

    div.innerHTML = `
        <div class="product-image">${item.emoji}</div>
        <div class="product-info">
            <h3>${item.name}</h3>
            <p class="price">$${item.price.toFixed(2)} each</p>
        </div>
        <div class="quantity-control">
            <button class="qty-btn qty-minus" data-id="${item.id}">−</button>
            <input type="number" class="qty-input" data-id="${item.id}" value="${item.quantity}" min="1" max="99">
            <button class="qty-btn qty-plus" data-id="${item.id}">+</button>
        </div>
        <div class="item-total">$${itemTotal}</div>
        <button class="remove-btn" data-id="${item.id}">Remove</button>
    `;

    // Attach event listeners
    div.querySelector('.qty-minus').addEventListener('click', () => updateQuantity(item.id, -1));
    div.querySelector('.qty-plus').addEventListener('click', () => updateQuantity(item.id, 1));
    div.querySelector('.qty-input').addEventListener('change', (e) => {
        const newQty = parseInt(e.target.value);
        setQuantity(item.id, newQty);
    });
    div.querySelector('.remove-btn').addEventListener('click', () => removeItem(item.id));

    return div;
}

function updateQuantity(productId, change) {
    const item = cart.find(p => p.id === productId);
    if (item) {
        const newQty = item.quantity + change;
        setQuantity(productId, newQty);
    }
}

function setQuantity(productId, newQty) {
    // Validation
    if (!Number.isInteger(newQty) || newQty < 1 || newQty > 99) {
        showNotification('Quantity must be between 1 and 99', 'error');
        renderCart(); // Re-render to reset invalid input
        return;
    }

    const item = cart.find(p => p.id === productId);
    if (item) {
        item.quantity = newQty;
        renderCart();
        
        // IMPORTANT: In PROJECT_A, we do NOT update totals here
        // Totals remain stale until page refresh
        showNotification(`Quantity changed. Click "Refresh to Update Totals"`, 'warning');
    }
}

function removeItem(productId) {
    cart = cart.filter(item => item.id !== productId);
    renderCart();
    // Totals remain stale
    showNotification('Item removed. Click "Refresh to Update Totals"', 'warning');
}

function calculateAndDisplayTotals() {
    const subtotal = cart.reduce((sum, item) => sum + (item.price * item.quantity), 0);
    const tax = subtotal * TAX_RATE;
    const total = subtotal + tax;

    document.getElementById('subtotal').textContent = `$${subtotal.toFixed(2)}`;
    document.getElementById('tax').textContent = `$${tax.toFixed(2)}`;
    document.getElementById('total').textContent = `$${total.toFixed(2)}`;

    staleTotal = total;
}

function showNotification(message, type = 'info') {
    const notification = document.getElementById('notification');
    notification.textContent = message;
    notification.className = `notification show ${type}`;

    setTimeout(() => {
        notification.classList.remove('show');
    }, 4000);
}
