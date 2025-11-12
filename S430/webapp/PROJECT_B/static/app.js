// PROJECT_B: Post-Improvement Reactive Cart
// Key feature: REAL-TIME UPDATES
// Totals update instantly on quantity change with validation and sync feedback

const TAX_RATE = 0.08;
const PRODUCTS = [
    { id: 1, name: 'Laptop', price: 999.99, emoji: '💻' },
    { id: 2, name: 'Wireless Mouse', price: 29.99, emoji: '🖱️' },
    { id: 3, name: 'USB-C Cable', price: 15.50, emoji: '🔌' },
    { id: 4, name: 'Monitor Stand', price: 45.00, emoji: '📺' }
];

let cart = [];
let syncState = {}; // Track sync state per product

document.addEventListener('DOMContentLoaded', () => {
    initializeCart();
    renderCart();
    updateTotalsRealTime();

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
    
    // Initialize sync state
    cart.forEach(item => {
        syncState[item.id] = { synced: true, error: false };
    });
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
    div.id = `item-${item.id}`;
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
        <div class="item-total" data-product-id="${item.id}">$${itemTotal}</div>
        <button class="remove-btn" data-id="${item.id}">Remove</button>
    `;

    // Attach event listeners
    div.querySelector('.qty-minus').addEventListener('click', () => updateQuantity(item.id, -1));
    div.querySelector('.qty-plus').addEventListener('click', () => updateQuantity(item.id, 1));
    div.querySelector('.qty-input').addEventListener('change', (e) => {
        const newQty = parseInt(e.target.value) || item.quantity;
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
    const item = cart.find(p => p.id === productId);
    if (!item) return;

    // VALIDATION
    if (!Number.isInteger(newQty) || newQty < 1 || newQty > 99) {
        const inputElement = document.querySelector(`.qty-input[data-id="${productId}"]`);
        if (inputElement) {
            inputElement.classList.add('error');
            setTimeout(() => inputElement.classList.remove('error'), 2000);
        }
        showNotification('Quantity must be between 1 and 99', 'error');
        renderCart(); // Re-render to reset invalid input
        return;
    }

    // Update quantity immediately (OPTIMISTIC UPDATE)
    item.quantity = newQty;
    
    // Mark as updating
    markItemUpdating(productId, true);
    updateTotalsRealTime();

    // Simulate async sync with backend (in real app, this would be an API call)
    simulateSyncToBackend(productId, newQty)
        .then(() => {
            markItemUpdating(productId, false);
            markItemSynced(productId, true);
            showNotification('✓ Quantity updated', 'success');
        })
        .catch((error) => {
            markItemUpdating(productId, false);
            markItemSynced(productId, false);
            showNotification(`Error: ${error.message}`, 'error');
            // In real app, could rollback here
        });
}

function removeItem(productId) {
    const item = cart.find(p => p.id === productId);
    const itemName = item ? item.name : 'Item';
    
    cart = cart.filter(item => item.id !== productId);
    renderCart();
    updateTotalsRealTime();
    showNotification(`${itemName} removed from cart`, 'success');
}

function updateTotalsRealTime() {
    const subtotal = cart.reduce((sum, item) => sum + (item.price * item.quantity), 0);
    const tax = subtotal * TAX_RATE;
    const total = subtotal + tax;

    // Update with smooth animation
    animateValueChange('subtotal', subtotal.toFixed(2));
    animateValueChange('tax', tax.toFixed(2));
    animateValueChange('total', total.toFixed(2));

    // Update item totals
    cart.forEach(item => {
        const itemTotal = (item.price * item.quantity).toFixed(2);
        const totalElement = document.querySelector(`.item-total[data-product-id="${item.id}"]`);
        if (totalElement) {
            totalElement.textContent = `$${itemTotal}`;
        }
    });
}

function animateValueChange(elementId, newValue) {
    const element = document.getElementById(elementId);
    if (element) {
        const currentValue = element.textContent;
        if (currentValue !== `$${newValue}`) {
            element.style.opacity = '0.6';
            setTimeout(() => {
                element.textContent = `$${newValue}`;
                element.style.opacity = '1';
                element.style.transition = 'opacity 0.3s ease';
            }, 50);
        }
    }
}

function markItemUpdating(productId, isUpdating) {
    const itemElement = document.getElementById(`item-${productId}`);
    const statusElement = document.getElementById('sync-status');
    
    if (itemElement) {
        if (isUpdating) {
            itemElement.classList.add('updating');
            if (statusElement) {
                statusElement.classList.add('syncing');
                statusElement.textContent = '⟳ Syncing...';
            }
        } else {
            itemElement.classList.remove('updating');
        }
    }
}

function markItemSynced(productId, success) {
    const itemElement = document.getElementById(`item-${productId}`);
    const statusElement = document.getElementById('sync-status');
    
    if (itemElement) {
        if (success) {
            itemElement.classList.add('updated');
            itemElement.classList.remove('updating');
            setTimeout(() => itemElement.classList.remove('updated'), 600);
            
            if (statusElement) {
                statusElement.classList.remove('syncing', 'error');
                statusElement.classList.add('synced');
                statusElement.textContent = '✓ Synced';
            }
        } else {
            itemElement.classList.add('sync-error');
            if (statusElement) {
                statusElement.classList.add('error');
                statusElement.classList.remove('syncing');
                statusElement.textContent = '✗ Sync Failed';
            }
        }
    }
}

// Simulate backend sync - in real app, replace with actual API call
function simulateSyncToBackend(productId, quantity) {
    return new Promise((resolve, reject) => {
        const delay = Math.random() * 500 + 100; // 100-600ms simulated latency
        
        setTimeout(() => {
            // Simulate 5% failure rate for robustness testing
            if (Math.random() < 0.05) {
                reject(new Error('Failed to sync quantity update'));
            } else {
                resolve();
            }
        }, delay);
    });
}

function showNotification(message, type = 'info') {
    const notification = document.getElementById('notification');
    notification.textContent = message;
    notification.className = `notification show ${type}`;

    setTimeout(() => {
        notification.classList.remove('show');
    }, 3000);
}
