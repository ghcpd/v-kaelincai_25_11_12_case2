// Reactive cart: updates subtotal and total immediately, validates, optimistic sync with rollback
const CART_ENDPOINT = '/cart';
const UPDATE_ENDPOINT = '/cart/update';

let cartData = null;

async function loadCart(){
    const response = await fetch(CART_ENDPOINT);
    cartData = await response.json();
    renderCart(cartData);
}

function formatCurrency(n){
    return `$${n.toFixed(2)}`;
}

function renderCart(cart){
    const container = document.getElementById('cart');
    container.innerHTML = '';
    cart.items.forEach(item => {
        const el = document.createElement('div');
        el.className = 'item';
        el.innerHTML = `
            <div class="name">${item.name}</div>
            <div class="price">${formatCurrency(item.price)}</div>
            <input class="qty" data-id="${item.id}" type="number" value="${item.quantity}" min="1" max="999" />
            <div class="subtotal">${formatCurrency(item.price * item.quantity)}</div>
            <div class="inline-error" aria-live="assertive"></div>
        `;
        const input = el.querySelector('.qty');
        input.addEventListener('input', (ev) => onQuantityInput(ev, item));
        input.addEventListener('blur', (ev) => onQuantityBlur(ev, item));
        container.appendChild(el);
    });
    const total = document.createElement('div');
    total.className = 'total';
    total.innerText = `Total: ${formatCurrency(cart.cart_total)}`;
    container.appendChild(total);
}

function validateQty(q){
    if (!Number.isInteger(q)) return 'Quantity must be an integer';
    if (q < 1 || q > 99) return 'Quantity must be 1–99';
    return null;
}

function showInlineError(el, msg){
    el.innerText = msg || '';
    el.style.display = msg ? 'inline-block' : 'none';
}

function showToast(msg){
    const t = document.getElementById('toast');
    t.innerText = msg;
    t.className = 'toast';
    setTimeout(()=>{ t.innerText=''; t.className=''; }, 3000);
}

async function onQuantityInput(ev, item){
    const input = ev.target;
    const value = input.value;
    const intVal = parseInt(value, 10);
    const inline = input.parentElement.querySelector('.inline-error');
    const validationMsg = Number.isNaN(intVal) ? 'Quantity must be a number' : validateQty(intVal);
    showInlineError(inline, validationMsg);
    if (!validationMsg){
        // optimistic update: recalc local subtotal and totals
        const oldQty = item.quantity;
        item.quantity = intVal;
        updateLocalUI();
    }
}

function updateLocalUI(){
    const container = document.getElementById('cart');
    // update subtotals and total
    let newTotal = 0;
    cartData.items.forEach((it, idx) =>{
        newTotal += it.price * it.quantity;
        const subtotalEl = container.querySelectorAll('.subtotal')[idx];
        subtotalEl.innerText = formatCurrency(it.price * it.quantity);
        container.querySelectorAll('input.qty')[idx].value = it.quantity;
    });
    const totalEl = container.querySelector('.total');
    totalEl.innerText = `Total: ${formatCurrency(newTotal)}`;
}

async function onQuantityBlur(ev, item){
    const input = ev.target;
    const value = parseInt(input.value, 10);
    const inline = input.parentElement.querySelector('.inline-error');
    const validationMsg = Number.isNaN(value) ? 'Quantity must be a number' : validateQty(value);
    if (validationMsg){
        showInlineError(inline, validationMsg);
        return;
    }
    showInlineError(inline, null);

    const prevQty = item.quantity;
    item.quantity = value; // already optimistic
    updateLocalUI();

    try{
        const res = await fetch(UPDATE_ENDPOINT, {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({item_id: item.id, quantity: value})
        });
        if (!res.ok){
            throw new Error('Server rejected update');
        }
        const data = await res.json();
        cartData = data;
        updateLocalUI();
    } catch (err){
        // rollback
        item.quantity = prevQty;
        updateLocalUI();
        showToast('Failed to update quantity; changes rolled back.');
    }
}

window.addEventListener('DOMContentLoaded', async ()=>{
    await loadCart();
});