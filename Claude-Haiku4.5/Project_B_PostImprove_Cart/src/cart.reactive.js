/**
 * Project B - Post-Improvement Reactive Cart JavaScript
 * Implements real-time quantity updates with optimistic UI updates and server sync
 */

const API_BASE = 'http://127.0.0.1:5001';
let cartData = null;
let pendingUpdates = {};  // Track pending server sync operations

/**
 * Load cart from server and render it
 */
async function loadCart() {
    try {
        const response = await fetch(`${API_BASE}/api/cart`);
        const data = await response.json();
        cartData = data;
        renderCart();
    } catch (error) {
        console.error('Error loading cart:', error);
        showToast('Failed to load cart. Please try again.', 'error');
    }
}

/**
 * Render cart items and totals
 */
function renderCart() {
    if (!cartData) return;
    
    const container = document.getElementById('cartItems');
    container.innerHTML = '';
    
    cartData.items.forEach(item => {
        const itemDiv = document.createElement('div');
        itemDiv.className = 'cart-item';
        itemDiv.id = `item-${item.item_id}`;
        
        const subtotalDisplay = (item.unit_price * item.quantity).toFixed(2);
        
        itemDiv.innerHTML = `
            <div class="item-name">${escapeHtml(item.name)}</div>
            <div class="item-price">$${item.unit_price.toFixed(2)}</div>
            <div style="display: flex; flex-direction: column; gap: 3px;">
                <div class="quantity-control">
                    <button class="btn-qty" onclick="decrementQuantity('${item.item_id}')">−</button>
                    <input 
                        type="number" 
                        class="qty-input" 
                        id="qty-${item.item_id}"
                        data-item-id="${item.item_id}"
                        value="${item.quantity}" 
                        min="1"
                        max="99"
                        onchange="changeQuantity('${item.item_id}')"
                        onblur="changeQuantity('${item.item_id}')"
                        onkeyup="validateQuantityInput('${item.item_id}')"
                    >
                    <button class="btn-qty" onclick="incrementQuantity('${item.item_id}')">+</button>
                </div>
                <div class="error-inline" id="error-${item.item_id}"></div>
            </div>
            <div class="item-subtotal" id="subtotal-${item.item_id}">$${subtotalDisplay}</div>
            <button class="btn-remove" onclick="removeItem('${item.item_id}')">×</button>
        `;
        
        container.appendChild(itemDiv);
    });
    
    updateCartTotal();
}

/**
 * Update cart total display
 */
function updateCartTotal() {
    const cartTotal = cartData.items.reduce((sum, item) => {
        return sum + (item.unit_price * item.quantity);
    }, 0);
    
    const totalElement = document.getElementById('cartTotal');
    const newTotal = `$${cartTotal.toFixed(2)}`;
    
    if (totalElement.textContent !== newTotal) {
        totalElement.textContent = newTotal;
        totalElement.classList.add('updated');
        setTimeout(() => totalElement.classList.remove('updated'), 800);
    }
}

/**
 * Validate quantity input in real-time
 */
function validateQuantityInput(itemId) {
    const input = document.getElementById(`qty-${itemId}`);
    const value = input.value;
    const errorDiv = document.getElementById(`error-${itemId}`);
    
    if (value === '') return;  // Allow empty during typing
    
    const quantity = parseInt(value);
    
    if (isNaN(quantity)) {
        input.classList.add('error');
        errorDiv.textContent = 'Quantity must be a number';
        errorDiv.classList.add('show');
    } else if (quantity < 1) {
        input.classList.add('error');
        errorDiv.textContent = 'Quantity must be 1–99';
        errorDiv.classList.add('show');
    } else if (quantity > 99) {
        input.classList.add('error');
        errorDiv.textContent = 'Quantity must be 1–99';
        errorDiv.classList.add('show');
    } else {
        input.classList.remove('error');
        errorDiv.classList.remove('show');
        errorDiv.textContent = '';
    }
}

/**
 * Increment quantity with optimistic UI update
 */
async function incrementQuantity(itemId) {
    const item = cartData.items.find(i => i.item_id === itemId);
    if (!item) return;
    
    const newQuantity = item.quantity + 1;
    if (newQuantity > 99) {
        showToast('Maximum quantity is 99', 'error');
        return;
    }
    
    // Optimistic UI update
    await applyOptimisticUpdate(itemId, newQuantity);
    
    // Sync with server
    syncQuantityUpdate(itemId, newQuantity);
}

/**
 * Decrement quantity with optimistic UI update
 */
async function decrementQuantity(itemId) {
    const item = cartData.items.find(i => i.item_id === itemId);
    if (!item) return;
    
    if (item.quantity <= 1) {
        showToast('Quantity cannot be less than 1', 'error');
        return;
    }
    
    const newQuantity = item.quantity - 1;
    
    // Optimistic UI update
    await applyOptimisticUpdate(itemId, newQuantity);
    
    // Sync with server
    syncQuantityUpdate(itemId, newQuantity);
}

/**
 * Change quantity via manual input with validation
 */
async function changeQuantity(itemId) {
    const input = document.getElementById(`qty-${itemId}`);
    const item = cartData.items.find(i => i.item_id === itemId);
    
    if (!item) return;
    
    const newQuantity = parseInt(input.value);
    const errorDiv = document.getElementById(`error-${itemId}`);
    
    // Validate before update
    if (isNaN(newQuantity) || newQuantity < 1 || newQuantity > 99) {
        input.classList.add('error');
        errorDiv.textContent = 'Quantity must be 1–99';
        errorDiv.classList.add('show');
        input.value = item.quantity;  // Revert
        return;
    }
    
    if (newQuantity === item.quantity) return;  // No change
    
    // Clear any previous error
    input.classList.remove('error');
    errorDiv.classList.remove('show');
    errorDiv.textContent = '';
    
    // Optimistic UI update
    await applyOptimisticUpdate(itemId, newQuantity);
    
    // Sync with server
    syncQuantityUpdate(itemId, newQuantity);
}

/**
 * Apply optimistic UI update (immediate, before server confirmation)
 */
async function applyOptimisticUpdate(itemId, newQuantity) {
    const item = cartData.items.find(i => i.item_id === itemId);
    if (!item) return;
    
    const oldQuantity = item.quantity;
    const oldSubtotal = item.subtotal;
    
    // Update data model
    item.quantity = newQuantity;
    item.subtotal = parseFloat((item.unit_price * newQuantity).toFixed(2));
    
    // Update UI
    const input = document.getElementById(`qty-${itemId}`);
    input.value = newQuantity;
    
    const subtotalElement = document.getElementById(`subtotal-${itemId}`);
    subtotalElement.textContent = `$${item.subtotal.toFixed(2)}`;
    subtotalElement.classList.add('updated');
    setTimeout(() => subtotalElement.classList.remove('updated'), 500);
    
    // Update cart total
    updateCartTotal();
    
    // Mark item as updating
    document.getElementById(`item-${itemId}`).classList.add('updating');
    
    // Store previous state for potential rollback
    pendingUpdates[itemId] = {
        optimisticQuantity: newQuantity,
        previousQuantity: oldQuantity,
        previousSubtotal: oldSubtotal
    };
}

/**
 * Sync quantity update with server
 */
async function syncQuantityUpdate(itemId, newQuantity) {
    try {
        const response = await fetch(`${API_BASE}/api/cart/item/${itemId}/quantity`, {
            method: 'PUT',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ quantity: newQuantity })
        });
        
        const result = await response.json();
        
        document.getElementById(`item-${itemId}`).classList.remove('updating');
        
        if (!response.ok) {
            // Server rejected - rollback optimistic update
            rollbackQuantityUpdate(itemId);
            
            const errorMsg = result.message || 'Failed to update quantity';
            showToast(errorMsg, 'error');
            
            // Show inline error
            const input = document.getElementById(`qty-${itemId}`);
            input.classList.add('error');
            const errorDiv = document.getElementById(`error-${itemId}`);
            errorDiv.textContent = errorMsg;
            errorDiv.classList.add('show');
            
            console.error('Server sync failed:', result);
            return;
        }
        
        // Server confirmed - update cart state from server response
        const item = cartData.items.find(i => i.item_id === itemId);
        if (item) {
            item.subtotal = result.item_subtotal;
        }
        cartData.cart_total = result.cart_total;
        
        // Clear pending update tracking
        delete pendingUpdates[itemId];
        
        // Clear any error state
        const input = document.getElementById(`qty-${itemId}`);
        input.classList.remove('error');
        const errorDiv = document.getElementById(`error-${itemId}`);
        errorDiv.classList.remove('show');
        
        console.log('Quantity sync successful');
    } catch (error) {
        console.error('Error syncing quantity:', error);
        
        // Rollback on network error
        rollbackQuantityUpdate(itemId);
        
        document.getElementById(`item-${itemId}`).classList.remove('updating');
        showToast('Failed to update quantity. Changes rolled back.', 'error');
    }
}

/**
 * Rollback optimistic update on server error or network failure
 */
function rollbackQuantityUpdate(itemId) {
    const pending = pendingUpdates[itemId];
    if (!pending) return;
    
    const item = cartData.items.find(i => i.item_id === itemId);
    if (!item) return;
    
    // Revert to previous state
    item.quantity = pending.previousQuantity;
    item.subtotal = pending.previousSubtotal;
    
    // Update UI
    const input = document.getElementById(`qty-${itemId}`);
    input.value = pending.previousQuantity;
    
    const subtotalElement = document.getElementById(`subtotal-${itemId}`);
    subtotalElement.textContent = `$${item.subtotal.toFixed(2)}`;
    
    // Update cart total
    updateCartTotal();
    
    delete pendingUpdates[itemId];
}

/**
 * Remove item from cart
 */
function removeItem(itemId) {
    if (!confirm('Remove this item from cart?')) return;
    
    cartData.items = cartData.items.filter(i => i.item_id !== itemId);
    renderCart();
    showToast('Item removed from cart', 'success');
}

/**
 * Add a test item to cart
 */
function addTestItem() {
    const newItem = {
        item_id: `SKU${Math.floor(Math.random() * 10000)}`,
        name: `Test Widget ${cartData.items.length + 1}`,
        unit_price: parseFloat((Math.random() * 100 + 10).toFixed(2)),
        quantity: 1
    };
    newItem.subtotal = newItem.unit_price;
    
    cartData.items.push(newItem);
    renderCart();
    showToast('Test item added to cart', 'success');
}

/**
 * Show toast notification
 */
function showToast(message, type = 'success') {
    const toast = document.createElement('div');
    toast.className = `toast ${type}`;
    toast.textContent = message;
    document.body.appendChild(toast);
    
    setTimeout(() => {
        toast.remove();
    }, 3000);
}

/**
 * Escape HTML to prevent XSS
 */
function escapeHtml(unsafe) {
    return unsafe
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;")
        .replace(/"/g, "&quot;")
        .replace(/'/g, "&#039;");
}
