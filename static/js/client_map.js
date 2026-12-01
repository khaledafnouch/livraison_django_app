(function () {
  const cfg = window.LIVRAISON_CLIENT_CONFIG || {};
  const cart = [];

  const cartListEl = document.getElementById("cart-items");
  const subtotalEl = document.getElementById("cart-subtotal");
  const feeEl = document.getElementById("cart-fee");
  const totalEl = document.getElementById("cart-total");
  const zoneSelectEl = document.getElementById("order-zone");
  const latInput = document.getElementById("delivery-lat");
  const lngInput = document.getElementById("delivery-lng");

  let mapInstance = null;
  let markerInstance = null;

  function getDeliveryFee() {
    if (!zoneSelectEl) return 0;
    const opt = zoneSelectEl.options[zoneSelectEl.selectedIndex];
    return opt ? parseFloat(opt.getAttribute("data-fee") || "0") : 0;
  }

  function renderCart() {
    if (!cartListEl) return;
    if (cart.length === 0) {
      cartListEl.innerHTML = '<p class="muted small">السلة فارغة حالياً.</p>';
    } else {
      cartListEl.innerHTML = cart
        .map(
          (item, idx) => `
          <div class="cart-item">
            <div>
              <strong>${item.name}</strong>
              <div class="muted small">${item.quantity} × ${item.price.toFixed(2)}</div>
            </div>
            <button type="button" class="btn btn-sm btn-outline remove-cart-item" data-idx="${idx}">حذف</button>
          </div>`
        )
        .join("");
    }

    const subtotal = cart.reduce((sum, item) => sum + item.price * item.quantity, 0);
    const fee = getDeliveryFee();
    if (subtotalEl) subtotalEl.textContent = subtotal.toFixed(2);
    if (feeEl) feeEl.textContent = fee.toFixed(2);
    if (totalEl) totalEl.textContent = (subtotal + fee).toFixed(2);
  }

  document.querySelectorAll(".add-to-cart-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      const id = parseInt(btn.dataset.id, 10);
      const name = btn.dataset.name;
      const price = parseFloat(btn.dataset.price);
      const existing = cart.find((i) => i.product_id === id);
      if (existing) {
        existing.quantity += 1;
      } else {
        cart.push({ product_id: id, name, price, quantity: 1 });
      }
      renderCart();
      showToast(`تمت إضافة "${name}" إلى السلة`);
    });
  });

  if (cartListEl) {
    cartListEl.addEventListener("click", (e) => {
      const btn = e.target.closest(".remove-cart-item");
      if (!btn) return;
      const idx = parseInt(btn.dataset.idx, 10);
      cart.splice(idx, 1);
      renderCart();
    });
  }

  function moveMapTo(lat, lng) {
    const numLat = parseFloat(lat);
    const numLng = parseFloat(lng);
    if (Number.isNaN(numLat) || Number.isNaN(numLng)) return;
    if (latInput) latInput.value = numLat.toFixed(7);
    if (lngInput) lngInput.value = numLng.toFixed(7);

    if (mapInstance && markerInstance && window.google && window.google.maps) {
      const pos = { lat: numLat, lng: numLng };
      markerInstance.setPosition(pos);
      mapInstance.panTo(pos);
    }
  }

  if (zoneSelectEl) {
    zoneSelectEl.addEventListener("change", () => {
      renderCart();
      const opt = zoneSelectEl.options[zoneSelectEl.selectedIndex];
      const zLat = opt.getAttribute("data-lat");
      const zLng = opt.getAttribute("data-lng");
      if (zLat && zLng) moveMapTo(zLat, zLng);
    });
  }

  const gpsBtn = document.getElementById("btn-use-gps");
  if (gpsBtn) {
    gpsBtn.addEventListener("click", () => {
      if (!navigator.geolocation) {
        showToast("المتصفح لا يدعم تحديد الموقع GPS");
        return;
      }
      gpsBtn.disabled = true;
      gpsBtn.textContent = "جاري التقاط موقع GPS...";
      navigator.geolocation.getCurrentPosition(
        (pos) => {
          moveMapTo(pos.coords.latitude, pos.coords.longitude);
          showToast("تم تحديد موقع GPS بنجاح");
          gpsBtn.disabled = false;
          gpsBtn.textContent = "📍 استخدام موقعي الحالي (GPS)";
        },
        () => {
          showToast("تعذّر الوصول إلى GPS؛ يمكنك تحريك الدبوس أو إدخال الإحداثيات");
          gpsBtn.disabled = false;
          gpsBtn.textContent = "📍 استخدام موقعي الحالي (GPS)";
        },
        { enableHighAccuracy: true, timeout: 10000 }
      );
    });
  }

  window.initLivraisonMap = function () {
    const mapContainer = document.getElementById("google-map");
    if (!mapContainer || !window.google || !window.google.maps) return;
    const initLat = parseFloat(latInput ? latInput.value : "36.8065") || 36.8065;
    const initLng = parseFloat(lngInput ? lngInput.value : "10.1815") || 10.1815;
    const center = { lat: initLat, lng: initLng };

    mapInstance = new window.google.maps.Map(mapContainer, {
      center,
      zoom: 14,
    });

    markerInstance = new window.google.maps.Marker({
      position: center,
      map: mapInstance,
      draggable: true,
      title: "مكان إقامة الحريف",
    });

    markerInstance.addListener("dragend", (event) => {
      moveMapTo(event.latLng.lat(), event.latLng.lng());
    });

    mapInstance.addListener("click", (event) => {
      moveMapTo(event.latLng.lat(), event.latLng.lng());
    });
  };

  const orderForm = document.getElementById("create-order-form");
  if (orderForm) {
    orderForm.addEventListener("submit", async (e) => {
      e.preventDefault();
      const submitBtn = document.getElementById("submit-order-btn");
      const resultBox = document.getElementById("order-result");
      submitBtn.disabled = true;

      try {
        const res = await postJson(cfg.createOrderUrl, {
          client_name: document.getElementById("client-name").value.trim(),
          client_phone: document.getElementById("client-phone").value.trim(),
          delivery_address: document.getElementById("delivery-address").value.trim(),
          zone_id: zoneSelectEl ? zoneSelectEl.value : null,
          delivery_lat: latInput ? latInput.value.trim() : "36.8065",
          delivery_lng: lngInput ? lngInput.value.trim() : "10.1815",
          items: cart,
        });

        cart.length = 0;
        renderCart();
        orderForm.reset();
        if (resultBox) {
          resultBox.classList.remove("hidden");
          resultBox.innerHTML = `
            <strong>تم إرسال طلبك بنجاح!</strong>
            <div>رمز الطلب: <strong>${res.order_code}</strong> | الإجمالي: <strong>${res.total_amount}</strong></div>
            <div class="mt-12"><a href="${res.maps_url}" target="_blank" rel="noopener" class="link-action">معاينة نقطة GPS على Google Maps ↗</a></div>
          `;
        }
        showToast("تم إنشاء الطلب وإرسال نقطة GPS بنجاح");
      } catch (err) {
        showToast(err.message);
      } finally {
        submitBtn.disabled = false;
      }
    });
  }

  renderCart();
})();
