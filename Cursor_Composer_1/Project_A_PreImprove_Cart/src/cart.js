// Baseline cart implementation - requires page refresh to update totals
let cartData = {
    items: []
};

// Initialize cart from server
async function loadCart() {
    try {
        const response = await fetch('http://localhost:5000/api/cart');
        const data = await response.json();
        cartData = data;
        renderCart();
    } catch (error) {
        console.error('Failed to load cart:', error);
    }
}

// Render cart items
function renderCart() {
    const container = document.getElementById('cart-items');
    container.innerHTML = '';
    
    cartData.items.forEach(item => {
        const itemDiv = document.createElement('div');
        itemDiv.className = 'cart-item';
        itemDiv.innerHTML = `
            <div class="item-info">
                <div class="item-name">${item.name}</div>
                <div class="item-price">$${item.price.toFixed(2)} each</div>
            </div>
            <div class="quantity-controls">
                <button onclick="decrementQuantity('${item.item_id}')">-</button>
                <input type="number" 
                       id="qty-${item.item_id}" 
                       class="quantity-input" 
                       value="${item.quantity}" 
                       min="1" 
                       max="99"
                       onchange="updateQuantity('${item.item_id}', this.value)">
                <button onclick="incrementQuantity('${item.item_id}')">+</button>
            </div>
            <div class="subtotal">
                $<span id="subtotal-${item.item_id}">${(item.price * item.quantity).toFixed(2)}</span>
            </div>
        `;
        container.appendChild(itemDiv);
    });
    
    updateTotal();
}

// Update quantity locally (does NOT update totals immediately)
function updateQuantity(itemId, newQuantity) {
    const item = cartData.items.find(i => i.item_id === itemId);
    if (item) {
        item.quantity = parseInt(newQuantity) || 1;
        // NOTE: In baseline, subtotal and total are NOT updated here
        // User must click "Update Cart" button to refresh
    }
}

function incrementQuantity(itemId) {
    const item = cartData.items.find(i => i.item_id === itemId);
    if (item && item.quantity < 99) {
        item.quantity++;
        document.getElementById(`qty-${itemId}`).value = item.quantity;
        // NOTE: Subtotal and total NOT updated - requires refresh
    }
}

function decrementQuantity(itemId) {
    const item = cartData.items.find(i => i.item_id === itemId);
    if (item && item.quantity > 1) {
        item.quantity--;
        document.getElementById(`qty-${itemId}`).value = item.quantity;
        // NOTE: Subtotal and total NOT updated - requires refresh
    }
}

// Update total display (only called on initial render or manual refresh)
function updateTotal() {
    const total = cartData.items.reduce((sum, item) => {
        return sum + (item.price * item.quantity);
    }, 0);
    document.getElementById('cart-total').textContent = total.toFixed(2);
}

// Manual update button - requires full page interaction
async function updateCart() {
    // Send updated quantities to server
    try {
        const updates = cartData.items.map(item => ({
            item_id: item.item_id,
            quantity: item.quantity
        }));
        
        const response = await fetch('http://localhost:5000/api/cart/update', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ updates })
        });
        
        if (response.ok) {
            // Reload cart from server to get updated totals
            await loadCart();
        } else {
            alert('Failed to update cart');
        }
    } catch (error) {
        console.error('Update failed:', error);
        alert('Failed to update cart');
    }
}

// Initialize on page load
window.addEventListener('DOMContentLoaded', loadCart);

