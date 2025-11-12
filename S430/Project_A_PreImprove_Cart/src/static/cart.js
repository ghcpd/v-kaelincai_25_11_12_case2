// Baseline behavior: changing quantity does NOT update subtotal client-side; requires manual refresh to show server totals.

async function fetchCart() {
  const res = await fetch('/api/cart');
  const cart = await res.json();
  return cart;
}

function renderCart(cart) {
  const container = document.getElementById('cart');
  container.innerHTML = '';
  cart.items.forEach(item => {
    const row = document.createElement('div');
    row.className = 'cart-item';
    row.innerHTML = `
<div class="name">${item.name}</div>
<div class="price">$${item.price.toFixed(2)}</div>
<button class="decr" data-sku="${item.id}">-</button>
<input class="qty" data-sku="${item.id}" value="${item.quantity}" />
<button class="incr" data-sku="${item.id}">+</button>
<div class="subtotal">$${(item.price * item.quantity).toFixed(2)}</div>
`;
    container.appendChild(row);
  });
  const total = document.createElement('div');
  total.id = 'total';
  total.textContent = `Total: $${cart.total.toFixed(2)}`;
  container.appendChild(total);
}

async function init() {
  const cart = await fetchCart();
  renderCart(cart);

  document.getElementById('cart').addEventListener('click', async (e) => {
    if (e.target.classList.contains('incr') || e.target.classList.contains('decr')) {
      const button = e.target;
      const sku = button.getAttribute('data-sku');
      // Baseline: change quantity value locally but do not recalc subtotal
      const input = document.querySelector(`input.qty[data-sku="${sku}"]`);
      let qty = parseInt(input.value) || 0;
      qty = button.classList.contains('incr') ? qty + 1 : Math.max(0, qty - 1);
      input.value = qty;
      // Call server update but DO NOT apply server response to UI until explicit refresh
      await fetch('/api/update_quantity', {method: 'POST', headers: {'Content-Type':'application/json'}, body: JSON.stringify({sku, quantity: qty})});
    }
  });

  document.getElementById('cart').addEventListener('input', async (e) => {
    if (e.target.classList.contains('qty')) {
      // typing does nothing for subtotal
      // keep showing old subtotal
    }
  });

  document.getElementById('refresh').addEventListener('click', async () => {
    const c = await fetchCart();
    renderCart(c);
  });
}

init();
