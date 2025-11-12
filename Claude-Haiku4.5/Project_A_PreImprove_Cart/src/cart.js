/**
 * Project A - Pre-Improvement Cart JavaScript
 * Demonstrates stale totals: quantity changes are sent to server but UI does not update
 */

const API_BASE = 'http://127.0.0.1:5000';
let cartData = null;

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
        document.getElementById('cartItems').innerHTML = 
            '<div class="error-message">Failed to load cart. Please try again.</div>';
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
            <div class="quantity-control">
                <button class="btn-qty" onclick="decrementQuantity('${item.item_id}')">−</button>
                <input 
                    type="number" 
                    class="qty-input" 
                    id="qty-${item.item_id}"
                    value="${item.quantity}" 
                    min="1"
                    max="99"
                    onchange="changeQuantity('${item.item_id}')"
                    onblur="changeQuantity('${item.item_id}')"
                >
                <button class="btn-qty" onclick="incrementQuantity('${item.item_id}')">+</button>
            </div>
            <div class="item-subtotal">$${subtotalDisplay}</div>
            <button class="btn-remove" onclick="removeItem('${item.item_id}')">×</button>
        `;
        
        container.appendChild(itemDiv);
    });
    
    // Update cart total
    const cartTotal = cartData.items.reduce((sum, item) => {
        return sum + (item.unit_price * item.quantity);
    }, 0);
    
    document.getElementById('cartTotal').textContent = `$${cartTotal.toFixed(2)}`;
}

/**
 * Increment quantity (pre-improvement: UI does not update immediately)
 */
async function incrementQuantity(itemId) {
    const item = cartData.items.find(i => i.item_id === itemId);
    if (!item) return;
    
    const newQuantity = item.quantity + 1;
    if (newQuantity > 99) {
        alert('Maximum quantity is 99');
        return;
    }
    
    // Update input field optimistically (but don't update subtotal/total)
    document.getElementById(`qty-${itemId}`).value = newQuantity;
    
    // Send to server
    try {
        const response = await fetch(`${API_BASE}/api/cart/item/${itemId}/quantity`, {
            method: 'PUT',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ quantity: newQuantity })
        });
        
        if (!response.ok) {
            // Revert on error
            document.getElementById(`qty-${itemId}`).value = item.quantity;
            const errorData = await response.json();
            alert(`Error: ${errorData.message}`);
            return;
        }
        
        // Server updated, but we don't update UI - that's the problem!
        console.log('Quantity updated on server. UI remains stale until refresh.');
    } catch (error) {
        console.error('Error updating quantity:', error);
        document.getElementById(`qty-${itemId}`).value = item.quantity;
        alert('Failed to update quantity');
    }
}

/**
 * Decrement quantity (pre-improvement: UI does not update immediately)
 */
async function decrementQuantity(itemId) {
    const item = cartData.items.find(i => i.item_id === itemId);
    if (!item) return;
    
    if (item.quantity <= 1) {
        alert('Quantity cannot be less than 1');
        return;
    }
    
    const newQuantity = item.quantity - 1;
    
    // Update input field optimistically (but don't update subtotal/total)
    document.getElementById(`qty-${itemId}`).value = newQuantity;
    
    // Send to server
    try {
        const response = await fetch(`${API_BASE}/api/cart/item/${itemId}/quantity`, {
            method: 'PUT',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ quantity: newQuantity })
        });
        
        if (!response.ok) {
            // Revert on error
            document.getElementById(`qty-${itemId}`).value = item.quantity;
            const errorData = await response.json();
            alert(`Error: ${errorData.message}`);
            return;
        }
        
        // Server updated, but we don't update UI - that's the problem!
        console.log('Quantity updated on server. UI remains stale until refresh.');
    } catch (error) {
        console.error('Error updating quantity:', error);
        document.getElementById(`qty-${itemId}`).value = item.quantity;
        alert('Failed to update quantity');
    }
}

/**
 * Change quantity via manual input (pre-improvement: UI does not update immediately)
 */
async function changeQuantity(itemId) {
    const item = cartData.items.find(i => i.item_id === itemId);
    if (!item) return;
    
    const newQuantity = parseInt(document.getElementById(`qty-${itemId}`).value);
    
    if (isNaN(newQuantity) || newQuantity < 1 || newQuantity > 99) {
        // Revert to previous value
        document.getElementById(`qty-${itemId}`).value = item.quantity;
        alert('Quantity must be between 1 and 99');
        return;
    }
    
    // Send to server
    try {
        const response = await fetch(`${API_BASE}/api/cart/item/${itemId}/quantity`, {
            method: 'PUT',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ quantity: newQuantity })
        });
        
        if (!response.ok) {
            // Revert on error
            document.getElementById(`qty-${itemId}`).value = item.quantity;
            const errorData = await response.json();
            alert(`Error: ${errorData.message}`);
            return;
        }
        
        // Server updated, but we don't update UI - that's the problem!
        console.log('Quantity updated on server. UI remains stale until refresh.');
    } catch (error) {
        console.error('Error updating quantity:', error);
        document.getElementById(`qty-${itemId}`).value = item.quantity;
        alert('Failed to update quantity');
    }
}

/**
 * Remove item from cart
 */
async function removeItem(itemId) {
    if (!confirm('Remove this item from cart?')) return;
    
    cartData.items = cartData.items.filter(i => i.item_id !== itemId);
    renderCart();
}

/**
 * Add a test item to cart
 */
function addTestItem() {
    const newItem = {
        item_id: `SKU${Math.floor(Math.random() * 10000)}`,
        name: `Test Widget ${cartData.items.length + 1}`,
        unit_price: (Math.random() * 100 + 10).toFixed(2),
        quantity: 1,
        subtotal: (Math.random() * 100 + 10).toFixed(2)
    };
    
    cartData.items.push(newItem);
    renderCart();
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
