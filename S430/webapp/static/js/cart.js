// Shared helper
function formatCurrency(v) {
  return `$${v.toFixed(2)}`;
}

function getItemPrice(el) {
  // price from DOM
  const priceText = el.querySelector('.text-sm').textContent;
  const m = priceText.match(/\$([0-9.]+)/);
  return m ? parseFloat(m[1]) : 0;
}

function validateQuantity(q) {
  if (!Number.isInteger(q)) return 'Quantity must be an integer';
  if (q < 1 || q > 99) return 'Quantity must be 1–99';
  return '';
}

// Pre-Improvement: does not auto-update totals until refresh/refresh button
(function bindPre() {
  const preCart = document.querySelector('#pre .cart');
  const qtyInput = preCart.querySelector('.quantity');
  const subtotalEl = preCart.querySelector('.subtotal');
  const totalEl = document.getElementById('pre-total');
  const refreshBtn = document.getElementById('pre-refresh');
  const price = getItemPrice(preCart);

  function displaySubtotal() {
    const q = parseInt(qtyInput.value) || 0;
    const validation = validateQuantity(q);
    if (validation) {
      subtotalEl.textContent = validation;
      subtotalEl.classList.add('text-red-500');
      return;
    }
    subtotalEl.classList.remove('text-red-500');
    subtotalEl.textContent = formatCurrency(price * q);
  }

  // Change quantity but do not recalc total—this simulates stale cart
  preCart.addEventListener('click', (e) => {
    if (e.target.matches('.increment')) {
      qtyInput.stepUp();
      displaySubtotal();
    } else if (e.target.matches('.decrement')) {
      qtyInput.stepDown();
      displaySubtotal();
    }
  });
  qtyInput.addEventListener('input', displaySubtotal);

  refreshBtn.addEventListener('click', async () => {
    // fetch from server to compute totals
    const resp = await fetch('/api/pre/totals?q=' + qtyInput.value);
    const j = await resp.json();
    totalEl.textContent = formatCurrency(j.total);
    displaySubtotal();
  });

  // initial display
  displaySubtotal();
})();

// Post-Improvement: optimistic live updates + server-sync and rollback
(function bindPost() {
  const cart = document.querySelector('#post .cart');
  const qtyInput = cart.querySelector('.quantity');
  const subtotalEl = cart.querySelector('.subtotal');
  const totalEl = document.getElementById('post-total');
  const price = getItemPrice(cart);

  let lastConfirmedQty = parseInt(qtyInput.value);

  function setVisualSubtotal(q) {
    subtotalEl.textContent = formatCurrency(price * q);
  }

  function setError(message) {
    subtotalEl.textContent = message;
    subtotalEl.classList.add('text-red-500');
  }

  function clearError() {
    subtotalEl.classList.remove('text-red-500');
  }

  async function syncWithServer(q) {
    // optimistic UI update already applied
    try {
      const resp = await fetch('/api/post/update', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({qty: q}),
      });
      const j = await resp.json();
      if (!resp.ok) {
        // rollback
        lastConfirmedQty = j.confirmed !== undefined ? j.confirmed : lastConfirmedQty;
        setVisualSubtotal(lastConfirmedQty);
        setError('Server rejected update; rolled back');
      } else {
        lastConfirmedQty = q;
        clearError();
        totalEl.textContent = formatCurrency(j.total);
      }
    } catch (err) {
      // network or unexpected error
      setVisualSubtotal(lastConfirmedQty);
      setError('Network error; rolled back');
    }
  }

  // handlers
  cart.addEventListener('click', async (e) => {
    if (e.target.matches('.increment')) {
      qtyInput.stepUp();
      const q = parseInt(qtyInput.value);
      const validation = validateQuantity(q);
      if (validation) {
        setError(validation);
        return;
      }
      setVisualSubtotal(q); // optimistic
      await syncWithServer(q);
    } else if (e.target.matches('.decrement')) {
      qtyInput.stepDown();
      const q = parseInt(qtyInput.value);
      const validation = validateQuantity(q);
      if (validation) {
        setError(validation);
        return;
      }
      setVisualSubtotal(q); // optimistic
      await syncWithServer(q);
    }
  });

  qtyInput.addEventListener('input', async (e) => {
    const q = parseInt(qtyInput.value);
    const validation = validateQuantity(q);
    if (validation) {
      setError(validation);
      return;
    }
    clearError();
    setVisualSubtotal(q);
    // optimistic sync (no UI block)
    syncWithServer(q);
  });

  // set initial totals
  setVisualSubtotal(lastConfirmedQty);
  (async () => {
    // initial total from server
    try {
      const resp = await fetch('/api/post/totals?q=' + lastConfirmedQty);
      const j = await resp.json();
      totalEl.textContent = formatCurrency(j.total);
    } catch (e) {
      // ignore
    }
  })();
})();
