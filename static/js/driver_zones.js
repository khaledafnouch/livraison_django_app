(function () {
  const cfg = window.LIVRAISON_DRIVER_CONFIG || {};

  function buildUrl(template, id) {
    return template.replace("/0/", `/${id}/`);
  }

  document.querySelectorAll(".zone-checkbox").forEach((cb) => {
    cb.addEventListener("change", () => {
      const chip = cb.closest(".zone-chip");
      if (chip) chip.classList.toggle("selected", cb.checked);
    });
  });

  function renderZoneOrders(orders) {
    const listEl = document.getElementById("zone-orders-list");
    if (!listEl) return;
    if (!orders || orders.length === 0) {
      listEl.innerHTML = '<p class="muted">لا توجد طلبات متاحة حالياً في المناطق المختارة.</p>';
      return;
    }
    listEl.innerHTML = orders
      .map(
        (o) => `
        <div class="order-card" data-order-id="${o.id}">
          <div class="order-top">
            <div>
              <strong>${o.order_code}</strong> — <span class="badge badge-soft">${o.zone_name || "-"}</span>
              <div class="muted small">المزود: ${o.vendor_name} | الحريف: ${o.client_name} (${o.client_phone})</div>
            </div>
            <span class="status-pill status-${o.status}">${o.status_display}</span>
          </div>
          <div class="order-bottom">
            <div>
              <strong>الإجمالي: ${o.total_amount}</strong>
              <div class="muted small">${o.delivery_address || "نقطة GPS محددة"}</div>
              <a href="${o.maps_url}" target="_blank" rel="noopener" class="link-action">فتح GPS على Google Maps ↗</a>
            </div>
            <button type="button" class="btn btn-sm btn-primary accept-order-btn" data-order-id="${o.id}">قبول الطلب</button>
          </div>
        </div>`
      )
      .join("");
  }

  async function fetchZoneOrders() {
    try {
      const resp = await fetch(cfg.zoneOrdersUrl);
      const data = await resp.json();
      if (data.ok) {
        renderZoneOrders(data.orders);
      }
    } catch (err) {
      showToast("تعذّر تحديث طلبات المنطقة");
    }
  }

  const saveZonesBtn = document.getElementById("save-zones-btn");
  if (saveZonesBtn) {
    saveZonesBtn.addEventListener("click", async () => {
      const checkedIds = Array.from(document.querySelectorAll(".zone-checkbox:checked")).map((cb) =>
        parseInt(cb.value, 10)
      );
      const isOnline = document.getElementById("driver-online-checkbox")?.checked ?? true;
      try {
        await postJson(cfg.updateZonesUrl, { zone_ids: checkedIds, is_online: isOnline });
        showToast("تم حفظ مناطق العمل بنجاح");
        await fetchZoneOrders();
      } catch (err) {
        showToast(err.message);
      }
    });
  }

  const refreshBtn = document.getElementById("refresh-zone-orders-btn");
  if (refreshBtn) {
    refreshBtn.addEventListener("click", fetchZoneOrders);
  }

  const zoneOrdersContainer = document.getElementById("zone-orders-list");
  if (zoneOrdersContainer) {
    zoneOrdersContainer.addEventListener("click", async (e) => {
      const btn = e.target.closest(".accept-order-btn");
      if (!btn) return;
      const orderId = btn.dataset.orderId;
      try {
        await postJson(buildUrl(cfg.acceptOrderUrlTemplate, orderId), {});
        showToast("تم قبول الطلب وإضافته إلى طلباتك");
        setTimeout(() => window.location.reload(), 450);
      } catch (err) {
        showToast(err.message);
      }
    });
  }

  document.querySelectorAll(".driver-status-btn").forEach((btn) => {
    btn.addEventListener("click", async () => {
      const orderId = btn.dataset.orderId;
      const status = btn.dataset.status;
      try {
        const res = await postJson(buildUrl(cfg.driverStatusUrlTemplate, orderId), { status });
        const card = btn.closest(".order-card");
        const badge = card ? card.querySelector(".order-status-badge") : null;
        if (badge) {
          badge.textContent = res.status_display;
          badge.className = `status-pill status-${res.status} order-status-badge`;
        }
        showToast(`تم تحديث حالة التوصيل: ${res.status_display}`);
      } catch (err) {
        showToast(err.message);
      }
    });
  });
})();
