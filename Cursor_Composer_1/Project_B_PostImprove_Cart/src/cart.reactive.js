// Improved reactive cart implementation - immediate updates, inline validation, optimistic sync
let cartData = {
    items: []
};

let pendingUpdates = new Map(); // Track pending server syncs for rollback
let updateTimeouts = new Map(); // Debounce rapid input changes

// Initialize cart from server
async function loadCart() {
    try {
        const response = await fetch('http://localhost:5001/api/cart');
        const data = await response.json();
        cartData = data;
        renderCart();
    } catch (error) {
        console.error('Failed to load cart:', error);
        showSyncStatus('Failed to load cart', 'error');
    }
}

// Render cart items with real-time updates
function renderCart() {
    const container = document.getElementById('cart-items');
    container.innerHTML = '';
    
    cartData.items.forEach(item => {
        const itemDiv = document.createElement('div');
        itemDiv.className = 'cart-item';
        itemDiv.id = `item-${item.item_id}`;
        
        const subtotal = calculateSubtotal(item);
        const error = getItemError(item);
        
        itemDiv.innerHTML = `
            <div class="item-info">
                <div class="item-name">${item.name}</div>
                <div class="item-price">$${item.price.toFixed(2)} each</div>
                ${error ? `<span class="error-message" id="error-${item.item_id}">${error}</span>` : ''}
            </div>
            <div class="quantity-controls">
                <button onclick="decrementQuantity('${item.item_id}')" 
                        ${item.quantity <= 1 ? 'disabled' : ''}>-</button>
                <input type="text" 
                       id="qty-${item.item_id}" 
                       class="quantity-input ${error ? 'invalid' : ''}" 
                       value="${item.quantity}" 
                       oninput="handleQuantityInput('${item.item_id}', this.value)"
                       onblur="validateAndSyncQuantity('${item.item_id}')">
                <button onclick="incrementQuantity('${item.item_id}')" 
                        ${item.quantity >= 99 ? 'disabled' : ''}>+</button>
            </div>
            <div class="subtotal" id="subtotal-${item.item_id}">
                ${error ? '—' : '$' + subtotal.toFixed(2)}
            </div>
        `;
        container.appendChild(itemDiv);
    });
    
    updateTotal();
}

// Calculate subtotal for an item
function calculateSubtotal(item) {
    if (!isValidQuantity(item.quantity)) {
        return 0;
    }
    return item.price * item.quantity;
}

// Validate quantity
function isValidQuantity(qty) {
    const num = typeof qty === 'string' ? parseFloat(qty) : qty;
    return !isNaN(num) && num >= 1 && num <= 99 && Number.isInteger(num);
}

// Get error message for item
function getItemError(item) {
    const qty = item.quantity;
    
    if (typeof qty === 'string' && qty.trim() === '') {
        return null; // Allow empty during typing
    }
    
    const num = typeof qty === 'string' ? parseFloat(qty) : qty;
    
    if (isNaN(num)) {
        return 'Quantity must be a number';
    }
    
    if (!Number.isInteger(num)) {
        return 'Quantity must be a whole number';
    }
    
    if (num < 1 || num > 99) {
        return 'Quantity must be between 1 and 99';
    }
    
    return null;
}

// Handle quantity input with debouncing
function handleQuantityInput(itemId, value) {
    const item = cartData.items.find(i => i.item_id === itemId);
    if (!item) return;
    
    // Clear previous timeout
    if (updateTimeouts.has(itemId)) {
        clearTimeout(updateTimeouts.get(itemId));
    }
    
    // Update local state immediately for UI responsiveness
    item.quantity = value;
    
    // Debounce validation and sync
    const timeout = setTimeout(() => {
        validateAndSyncQuantity(itemId);
        updateTimeouts.delete(itemId);
    }, 300);
    
    updateTimeouts.set(itemId, timeout);
    
    // Update UI immediately
    updateItemDisplay(itemId);
}

// Validate and sync quantity
async function validateAndSyncQuantity(itemId) {
    const item = cartData.items.find(i => i.item_id === itemId);
    if (!item) return;
    
    const error = getItemError(item);
    
    if (error) {
        // Invalid - don't sync, show error
        updateItemDisplay(itemId);
        return;
    }
    
    // Valid - sync with server
    const quantity = parseInt(item.quantity);
    await syncQuantityToServer(itemId, quantity);
}

// Update item display immediately (client-side)
function updateItemDisplay(itemId) {
    const item = cartData.items.find(i => i.item_id === itemId);
    if (!item) return;
    
    const error = getItemError(item);
    const subtotal = calculateSubtotal(item);
    const itemDiv = document.getElementById(`item-${itemId}`);
    const subtotalElem = document.getElementById(`subtotal-${itemId}`);
    const inputElem = document.getElementById(`qty-${itemId}`);
    const errorElem = document.getElementById(`error-${itemId}`);
    
    // Update input styling
    if (inputElem) {
        inputElem.classList.toggle('invalid', error !== null);
        inputElem.value = item.quantity;
    }
    
    // Update error message
    if (error) {
        if (!errorElem) {
            const errorSpan = document.createElement('span');
            errorSpan.className = 'error-message';
            errorSpan.id = `error-${itemId}`;
            const itemInfo = itemDiv.querySelector('.item-info');
            itemInfo.appendChild(errorSpan);
        }
        document.getElementById(`error-${itemId}`).textContent = error;
        if (subtotalElem) subtotalElem.textContent = '—';
    } else {
        if (errorElem) errorElem.remove();
        if (subtotalElem) {
            subtotalElem.textContent = '$' + subtotal.toFixed(2);
            subtotalElem.classList.add('updating');
            setTimeout(() => subtotalElem.classList.remove('updating'), 200);
        }
    }
    
    // Update item container styling
    if (itemDiv) {
        itemDiv.classList.toggle('error', error !== null);
    }
    
    // Update total
    updateTotal();
}

// Increment quantity
function incrementQuantity(itemId) {
    const item = cartData.items.find(i => i.item_id === itemId);
    if (item && item.quantity < 99) {
        const newQty = parseInt(item.quantity) + 1;
        item.quantity = newQty;
        updateItemDisplay(itemId);
        syncQuantityToServer(itemId, newQty);
    }
}

// Decrement quantity
function decrementQuantity(itemId) {
    const item = cartData.items.find(i => i.item_id === itemId);
    if (item && item.quantity > 1) {
        const newQty = parseInt(item.quantity) - 1;
        item.quantity = newQty;
        updateItemDisplay(itemId);
        syncQuantityToServer(itemId, newQty);
    }
}

// Update total display (immediate)
function updateTotal() {
    const total = cartData.items.reduce((sum, item) => {
        return sum + calculateSubtotal(item);
    }, 0);
    
    const totalElem = document.getElementById('cart-total');
    if (totalElem) {
        totalElem.textContent = total.toFixed(2);
        const cartTotalDiv = document.querySelector('.cart-total');
        if (cartTotalDiv) {
            cartTotalDiv.classList.add('updating');
            setTimeout(() => cartTotalDiv.classList.remove('updating'), 200);
        }
    }
}

// Sync quantity to server with optimistic update
async function syncQuantityToServer(itemId, quantity) {
    const item = cartData.items.find(i => i.item_id === itemId);
    if (!item) return;
    
    // Store previous state for rollback
    const previousQuantity = item.quantity;
    pendingUpdates.set(itemId, previousQuantity);
    
    // Optimistic update already done in updateItemDisplay
    showSyncStatus('Syncing...', 'syncing');
    
    try {
        const response = await fetch('http://localhost:5001/api/cart/update', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                updates: [{
                    item_id: itemId,
                    quantity: quantity
                }]
            })
        });
        
        if (!response.ok) {
            throw new Error(`Server error: ${response.status}`);
        }
        
        const data = await response.json();
        
        // Update with server response
        if (data.cart) {
            cartData = data.cart;
            renderCart();
        }
        
        pendingUpdates.delete(itemId);
        showSyncStatus('Cart updated', 'success');
        setTimeout(() => showSyncStatus('', ''), 2000);
        
    } catch (error) {
        console.error('Sync failed:', error);
        
        // Rollback optimistic update
        if (pendingUpdates.has(itemId)) {
            item.quantity = pendingUpdates.get(itemId);
            pendingUpdates.delete(itemId);
            updateItemDisplay(itemId);
        }
        
        showSyncStatus('Failed to update cart. Please try again.', 'error');
    }
}

// Show sync status
function showSyncStatus(message, type) {
    const statusElem = document.getElementById('sync-status');
    if (statusElem) {
        statusElem.textContent = message;
        statusElem.className = `sync-status ${type}`;
        if (!message) {
            statusElem.classList.add('hidden');
        } else {
            statusElem.classList.remove('hidden');
        }
    }
}

// Initialize on page load
window.addEventListener('DOMContentLoaded', loadCart);

