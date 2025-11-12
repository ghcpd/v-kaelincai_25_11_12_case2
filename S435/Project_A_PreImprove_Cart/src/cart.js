// cart.js - PreImprove: quantities change in inputs but UI totals are stale until refresh
const CART_ENDPOINT = '/cart';

async function loadCart(){
    const response = await fetch(CART_ENDPOINT);
    const data = await response.json();
    renderCart(data);
}

function renderCart(cart){
    const container = document.getElementById('cart');
    container.innerHTML = '';
    cart.items.forEach(item => {
        const el = document.createElement('div');
        el.className = 'item';
        el.innerHTML = `
            <div class="name">${item.name}</div>
            <div class="price">$${item.price.toFixed(2)}</div>
            <input class="qty" data-id="${item.id}" type="number" value="${item.quantity}" min="1" max="999" />
            <div class="subtotal">$${(item.price * item.quantity).toFixed(2)}</div>
        `;
        container.appendChild(el);
    });
    const total = document.createElement('div');
    total.className = 'total';
    total.innerText = `Total: $${cart.cart_total.toFixed(2)}`;
    container.appendChild(total);
}

// Behavior: changing inputs does NOT update subtotal/totals on the client.
// Only clicking refresh triggers fetching server values.

window.addEventListener('DOMContentLoaded', async () =>{
    await loadCart();
    document.getElementById('refresh').addEventListener('click', async ()=>{
        await loadCart();
    });
});