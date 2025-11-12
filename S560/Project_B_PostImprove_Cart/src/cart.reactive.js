const CART_API = 'http://localhost:5002';

function formatCurrency(n){ return `$${n.toFixed(2)}` }

function render(cart){
  const container = document.getElementById('cart');
  container.innerHTML = '';
  cart.items.forEach(item => {
    const div = document.createElement('div');
    div.className = 'item';
    div.innerHTML = `
      <span>${item.name} — ${formatCurrency(item.unit_price)}</span>
      <input aria-label="qty-${item.item_id}" data-item-id="${item.item_id}" value="${item.quantity}" style="width:50px" />
      <button data-action="incr" data-item-id="${item.item_id}">+</button>
      <button data-action="decr" data-item-id="${item.item_id}">-</button>
      <span class="subtotal" data-subtotal-for="${item.item_id}">Subtotal: ${formatCurrency(item.unit_price * item.quantity)}</span>
      <span class="error" id="err-${item.item_id}" aria-live="polite"></span>
    `;
    container.appendChild(div);
  });
  document.getElementById('cart_total').innerText = formatCurrency(cart.cart_total);
  attachHandlers();
}

function attachHandlers(){
  document.querySelectorAll('button[data-action]').forEach(btn => {
    btn.addEventListener('click', (e) => {
      const itemId = e.target.getAttribute('data-item-id');
      const action = e.target.getAttribute('data-action');
      const input = document.querySelector(`input[data-item-id="${itemId}"]`);
      let qty = parseInt(input.value, 10) || 0;
      const oldQty = qty;
      if (action === 'incr') qty += 1; else qty = Math.max(0, qty - 1);
      input.value = qty;
      // We update UI immediately
      updateLocalUi(itemId, qty);
      // Optimistic update with server sync
      syncWithServer(itemId, qty, oldQty);
    });
  });

  document.querySelectorAll('input[aria-label^="qty-"]').forEach(input => {
    input.addEventListener('change', (e) => {
      const raw = e.target.value;
      let qty = parseInt(raw, 10);
      const itemId = e.target.getAttribute('data-item-id');
      const oldQty = Number(e.target.getAttribute('data-old') || 0);
      if (!Number.isInteger(qty) || qty < 1 || qty > 99) {
        // Inline validation
        document.getElementById(`err-${itemId}`).innerText = 'Quantity must be 1–99';
        // revert to old value
        e.target.value = oldQty;
        return;
      }
      document.getElementById(`err-${itemId}`).innerText = '';
      e.target.setAttribute('data-old', qty);
      // Update UI optimistically
      updateLocalUi(itemId, qty);
      // Sync
      syncWithServer(itemId, qty, oldQty);
    });
  });
}

function updateLocalUi(itemId, qty) {
  const priceText = document.querySelector(`input[data-item-id="${itemId}"]`).previousElementSibling.innerText; // name — $x
  const price = Number(priceText.split('$').pop());
  const subtotalEl = document.querySelector(`[data-subtotal-for="${itemId}"]`);
  subtotalEl.innerText = `Subtotal: ${formatCurrency(price * qty)}`;
  // recalc cart total
  let total = 0;
  document.querySelectorAll('[data-subtotal-for]').forEach(s => {
    const p = Number(s.innerText.split('$').pop());
    total += p;
  });
  document.getElementById('cart_total').innerText = formatCurrency(total);
}

async function syncWithServer(itemId, qty, oldQty){
  try {
    const inputEl = document.querySelector(`input[data-item-id="${itemId}"]`);
    const body = {item_id:itemId, quantity:qty};
    if(inputEl && inputEl.getAttribute('data-simulate') === 'fail') body['simulate']='fail';
    const resp = await fetch(`${CART_API}/cart/update`, {method: 'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify(body)});
    const json = await resp.json();
    if(!resp.ok || json.success === false) {
      // rollback UI
      showToast('Server failed to update quantity. Rolled back.');
      updateLocalUi(itemId, oldQty);
      const input = document.querySelector(`input[data-item-id="${itemId}"]`);
      input.value = oldQty;
      document.getElementById(`err-${itemId}`).innerText = json.error || 'Sync failed';
    }
  } catch(e){
    showToast('Network error while syncing to server. Rolling back');
    updateLocalUi(itemId, oldQty);
    const input = document.querySelector(`input[data-item-id="${itemId}"]`);
    input.value = oldQty;
    document.getElementById(`err-${itemId}`).innerText = 'Network error';
  }
}

function showToast(msg){
  const t = document.getElementById('toast');
  t.innerText = msg; t.classList.remove('hidden');
  setTimeout(()=>t.classList.add('hidden'), 2500);
}

fetch(`${CART_API}/cart`).then(r=>r.json()).then(render);
