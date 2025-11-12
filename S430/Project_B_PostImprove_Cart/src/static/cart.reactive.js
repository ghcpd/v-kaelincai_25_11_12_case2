// Improved behavior: immediate subtotal & total recalculation, inline validation, optimistic update with rollback.

async function fetchCart() {
  const res = await fetch('/api/cart');
  const cart = await res.json();
  return cart;
}

function money(x) { return '$' + x.toFixed(2); }

function renderCart(cart) {
  const container = document.getElementById('cart');
  container.innerHTML = '';
  cart.items.forEach((item) => {
    const row = document.createElement('div');
    row.className = 'cart-item';
    row.innerHTML = `
<div class="name">${item.name}</div>
<div class="price">${money(item.price)}</div>
<button class="decr" data-sku="${item.id}">-</button>
<input class="qty" data-sku="${item.id}" value="${item.quantity}" aria-label="quantity-${item.id}" />
<button class="incr" data-sku="${item.id}">+</button>
<div class="subtotal">${money(item.price * item.quantity)}</div>
<div class="error" aria-live="polite" style="color:crimson"></div>
`;
    container.appendChild(row);
  });
  const total = document.createElement('div');
  total.id = 'total';
  total.textContent = `Total: ${money(cart.total)}`;
  container.appendChild(total);
}

function validateQuantity(q) {
  if (!Number.isInteger(q)) return 'Quantity must be 1–99';
  if (q < 1 || q > 99) return 'Quantity must be 1–99';
  return null;
}

async function init() {
  let cart = await fetchCart();
  renderCart(cart);

  function updateTotalsFromDOM() {
    const rows = document.querySelectorAll('.cart-item');
    let total = 0;
    rows.forEach((r) => {
      const priceText = r.querySelector('.price').textContent.replace('$','');
      const price = parseFloat(priceText);
      const qty = parseInt(r.querySelector('.qty').value) || 0;
      r.querySelector('.subtotal').textContent = '$' + (price*qty).toFixed(2);
      total += price * qty;
    });
    document.getElementById('total').textContent = `Total: $${total.toFixed(2)}`;
  }

  document.getElementById('cart').addEventListener('click', async e => {
    if (e.target.classList.contains('incr') || e.target.classList.contains('decr')) {
      const sku = e.target.getAttribute('data-sku');
      const input = document.querySelector(`input.qty[data-sku="${sku}"]`);
      let qty = parseInt(input.value) || 0;
      const prev = qty;
      qty = e.target.classList.contains('incr') ? qty + 1 : Math.max(0, qty - 1);
      input.value = qty;
      const msg = validateQuantity(qty);
      const row = input.closest('.cart-item');
      const errorEl = row.querySelector('.error');
      if (msg) {
        errorEl.textContent = msg;
        return;
      } else {
        errorEl.textContent = '';
      }
      // immediate update
      updateTotalsFromDOM();
      // optimistic sync
      try {
        const res = await fetch('/api/update_quantity', {method: 'POST', headers: {'Content-Type':'application/json'}, body: JSON.stringify({sku, quantity: qty})});
        const data = await res.json();
        if (!data.ok) {
          // rollback
          input.value = prev;
          updateTotalsFromDOM();
          alert(data.error || 'Server rejected update');
        }
      } catch (err) {
        input.value = prev;
        updateTotalsFromDOM();
        alert('Network error while syncing. Update rolled back.');
      }
    }
  });

  document.getElementById('cart').addEventListener('input', async e => {
    if (e.target.classList.contains('qty')) {
      const input = e.target;
      const row = input.closest('.cart-item');
      const errorEl = row.querySelector('.error');
      const sku = input.getAttribute('data-sku');
      const val = input.value.trim();
      const num = Number(val);
      // allow typing but highlight invalid values
      const msg = validateQuantity(Number(num)) || (val === '' ? 'Quantity required' : null);
      if (msg) {
        errorEl.textContent = msg;
      } else {
        errorEl.textContent = '';
      }
      updateTotalsFromDOM();
    }
  });

  document.getElementById('cart').addEventListener('blur', async e => {
    if (e.target.classList.contains('qty')) {
      const input = e.target;
      const sku = input.getAttribute('data-sku');
      const val = parseInt(input.value) || 0;
      const msg = validateQuantity(val);
      const row = input.closest('.cart-item');
      const errorEl = row.querySelector('.error');
      if (msg) {
        errorEl.textContent = msg;
        return;
      }
      // optimistic sync
      const prev = null; // previous stored in server-side for simplicity
      try {
        const res = await fetch('/api/update_quantity', {method: 'POST', headers: {'Content-Type':'application/json'}, body: JSON.stringify({sku, quantity: val})});
        const data = await res.json();
        if (!data.ok) {
          // rollback to server state
          input.value = data.server_quantity || 1;
          updateTotalsFromDOM();
          alert(data.error || 'Server rejected update');
        }
      } catch (err) {
        alert('Network error while syncing. Please retry.');
      }
    }
  }, true);
}

init();
