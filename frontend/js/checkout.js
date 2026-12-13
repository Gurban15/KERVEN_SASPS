/* checkout page */
(function () {
  var P = window.KERVEN_PRODUCTS || [], S = window.KervenStore, ICONS = window.KERVEN_ICONS || {};
  function lang() { return document.documentElement.lang === 'en' ? 'en' : 'ro'; }
  function svg(n, s, c) { return '<svg viewBox="0 0 24 24" width="' + s + '" height="' + s + '" fill="none" stroke="' + (c || 'currentColor') + '" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round">' + (ICONS[n] || '') + '</svg>'; }
  function money(n) { return Math.round(n).toLocaleString('ro-RO'); }
  function fin(p) { return Math.round(p.price * (1 - p.disc / 100)); }
  var T = {
    ro: { title: 'Finalizează comanda', empty: 'Coșul este gol.', shop: 'Mergi la cumpărături', sum: 'Sumarul comenzii', sub: 'Subtotal', deliv: 'Transport', free: 'Gratuit', total: 'Total', pay: 'Plasează comanda', ok: 'Comandă plasată cu succes!', okmsg: 'Mulțumim! Comanda ta a fost înregistrată.', name: 'Nume complet', phone: 'Telefon', addr: 'Adresă', method: 'Metodă de plată', card: 'Card bancar', ramburs: 'Ramburs la livrare', kcard: 'Card KERVEN', back: 'Înapoi la magazin', code: 'Cod de reducere (opțional)', orderno: 'Comanda nr.', paid: 'Total plătit', err: 'Serverul nu răspunde, comanda nu a fost salvată. Pornește backend-ul și încearcă din nou.', sending: 'Se trimite…', variant: 'Varianta de cod (studiul SASPS)', va: 'fără șabloane', vb: 'cu șabloane' },
    en: { title: 'Checkout', empty: 'Your cart is empty.', shop: 'Go shopping', sum: 'Order summary', sub: 'Subtotal', deliv: 'Delivery', free: 'Free', total: 'Total', pay: 'Place order', ok: 'Order placed successfully!', okmsg: 'Thank you! Your order has been registered.', name: 'Full name', phone: 'Phone', addr: 'Address', method: 'Payment method', card: 'Bank card', ramburs: 'Cash on delivery', kcard: 'KERVEN Card', back: 'Back to shop', code: 'Discount code (optional)', orderno: 'Order no.', paid: 'Total paid', err: 'The server is not responding, so the order was not saved. Start the backend and try again.', sending: 'Sending…', variant: 'Code variant (SASPS study)', va: 'without patterns', vb: 'with patterns' }
  };
  function t(k) { return (T[lang()] || T.ro)[k]; }

  var root = document.getElementById('checkout');
  function render() {
    var items = S.cartItems();
    if (!items.length) {
      root.innerHTML = '<div class="list-empty">' + svg('cart', 48, '#C4C9E0') + '<p>' + t('empty') + '</p><a href="index.html">' + t('shop') + '</a></div>';
      return;
    }
    var sub = 0;
    var rows = items.map(function (it) {
      var lt = fin(it.p) * it.qty; sub += lt;
      var src = window.KPHOTO ? window.KPHOTO(it.id, it.p) : null;
      return '<div class="co-row"><span class="co-th">' + (src ? '<img src="' + src + '" alt="">' : svg(it.p.ic, 28, '#9AA0C0')) + '</span>' +
        '<span class="co-nm">' + (lang() === 'ro' ? it.p.ro : it.p.en) + ' <em>×' + it.qty + '</em></span>' +
        '<span class="co-lt">' + money(lt) + ' Lei</span></div>';
    }).join('');
    var transport = sub >= 200 ? 0 : 15;
    var total = sub + transport;
    root.innerHTML =
      '<h1 class="co-title">' + t('title') + '</h1>' +
      '<div class="co-grid">' +
      '<form class="co-form" id="coForm">' +
      '<label>' + t('name') + '<input name="name" required></label>' +
      '<label>' + t('phone') + '<input name="phone" required></label>' +
      '<label>' + t('addr') + '<textarea name="addr" rows="2" required></textarea></label>' +
      '<label>' + t('code') + '<input name="code" placeholder="procent:10 · fix:50 · bundle"></label>' +
      '<label>' + t('variant') + '<select name="variant"><option value="B">B · ' + t('vb') + '</option><option value="A">A · ' + t('va') + '</option></select></label>' +
      '<fieldset class="co-pay"><legend>' + t('method') + '</legend>' +
      '<label class="co-opt"><input type="radio" name="pay" value="card" checked> ' + t('card') + '</label>' +
      '<label class="co-opt"><input type="radio" name="pay" value="ramburs"> ' + t('ramburs') + '</label>' +
      '<label class="co-opt"><input type="radio" name="pay" value="kerven_card"> ' + t('kcard') + '</label>' +
      '</fieldset>' +
      '<p class="co-err" id="coErr" hidden></p>' +
      '<button type="submit" class="co-pay-btn">' + t('pay') + ' · ' + money(total) + ' Lei</button>' +
      '</form>' +
      '<aside class="co-sum"><h3>' + t('sum') + '</h3>' + rows +
      '<div class="co-line"><span>' + t('sub') + '</span><span>' + money(sub) + ' Lei</span></div>' +
      '<div class="co-line"><span>' + t('deliv') + '</span><span>' + (transport ? money(transport) + ' Lei' : t('free')) + '</span></div>' +
      '<div class="co-line co-tot"><span>' + t('total') + '</span><b>' + money(total) + ' Lei</b></div>' +
      '</aside></div>';

    // ?variant=A in the address still works; it only preselects the menu
    if ((new URLSearchParams(location.search).get('variant') || '').toUpperCase() === 'A') document.getElementById('coForm').elements['variant'].value = 'A';
    document.getElementById('coForm').addEventListener('submit', function (e) {
      e.preventDefault();
      var f = e.target, btn = f.querySelector('.co-pay-btn'), err = document.getElementById('coErr');
      var variant = f.elements['variant'].value;
      var body = {
        variant: variant,
        name: f.elements['name'].value, phone: f.elements['phone'].value, address: f.elements['addr'].value,
        payment_method: f.elements['pay'].value, discount_code: f.elements['code'].value.trim(),
        items: items.map(function (it) { return { product_id: it.p.id, qty: it.qty }; })
      };
      btn.disabled = true; btn.textContent = t('sending'); err.hidden = true;
      fetch((window.KERVEN_API || 'http://127.0.0.1:8000') + '/api/orders/', {
        method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body)
      }).then(function (r) { return r.json().then(function (d) { if (!r.ok) throw new Error(d.error || r.status); return d; }); })
        .then(function (d) {
          S.clearCart();
          root.innerHTML = '<div class="co-done">' + svg('help', 54, '#1FA97A') + '<h2>' + t('ok') + '</h2>' +
            '<p>' + t('orderno') + ' <b>' + d.order_id + '</b> · ' + t('paid') + ': <b>' + d.total.toFixed(2) + ' Lei</b> · Variant ' + d.variant + '</p>' +
            '<p>' + t('okmsg') + '</p><a href="index.html">' + t('back') + '</a></div>';
        })
        .catch(function (x) {
          err.textContent = (x && x.message && x.message !== 'Failed to fetch') ? x.message : t('err');
          err.hidden = false; btn.disabled = false; btn.textContent = t('pay') + ' · ' + money(total) + ' Lei';
        });
    });
  }
  render();
  window.addEventListener('kerven:data', function () {
    var f = document.getElementById('coForm'), typed = false;
    if (f) f.querySelectorAll('input[name]:not([type=radio]),textarea').forEach(function (el) { if (el.value) typed = true; });
    if (!typed) render();
  });
})();
