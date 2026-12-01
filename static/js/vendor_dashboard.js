(function () {
  const cfg = window.LIVRAISON_VENDOR_CONFIG || {};

  function buildUrl(template, id) {
    return template.replace("/0/", `/${id}/`);
  }

  const addForm = document.getElementById("add-product-form");
  if (addForm) {
    addForm.addEventListener("submit", async (e) => {
      e.preventDefault();
      const vendorId = addForm.dataset.vendorId;
      const name = document.getElementById("prod-name").value.trim();
      const price = document.getElementById("prod-price").value.trim();
      const stockQty = document.getElementById("prod-stock").value.trim();
      const description = document.getElementById("prod-desc").value.trim();

      try {
        const res = await postJson(cfg.addProductUrl, {
          vendor_id: vendorId,
          name,
          price,
          stock_qty: stockQty,
          description,
        });
        showToast(`تمت إضافة السلعة "${res.product.name}" بسعر ${res.product.price}`);
        setTimeout(() => window.location.reload(), 500);
      } catch (err) {
        showToast(err.message);
      }
    });
  }

  document.querySelectorAll(".save-price-btn").forEach((btn) => {
    btn.addEventListener("click", async () => {
      const row = btn.closest(".vendor-product-row");
      const pid = row.dataset.productId;
      const priceInput = row.querySelector(".price-input");
      try {
        const res = await postJson(buildUrl(cfg.updatePriceUrlTemplate, pid), {
          price: priceInput.value,
        });
        showToast(`تم تحديث السعر إلى ${res.price}`);
      } catch (err) {
        showToast(err.message);
      }
    });
  });

  document.querySelectorAll(".toggle-avail-btn").forEach((btn) => {
    btn.addEventListener("click", async () => {
      const row = btn.closest(".vendor-product-row");
      const pid = row.dataset.productId;
      try {
        const res = await postJson(buildUrl(cfg.toggleProductUrlTemplate, pid), {});
        btn.textContent = res.is_available ? "متاح (إخفاء)" : "غير متاح (إظهار)";
        showToast(res.is_available ? "السلعة متاحة الآن" : "تم إخفاء السلعة مؤقتاً");
      } catch (err) {
        showToast(err.message);
      }
    });
  });

  document.querySelectorAll(".vendor-status-btn").forEach((btn) => {
    btn.addEventListener("click", async () => {
      const card = btn.closest(".order-card");
      const oid = card.dataset.orderId;
      const status = btn.dataset.status;
      try {
        const res = await postJson(buildUrl(cfg.orderStatusUrlTemplate, oid), { status });
        const badge = card.querySelector(".order-status-badge");
        if (badge) {
          badge.textContent = res.status_display;
          badge.className = `status-pill status-${res.status} order-status-badge`;
        }
        showToast(`تم تحديث حالة الطلب إلى: ${res.status_display}`);
      } catch (err) {
        showToast(err.message);
      }
    });
  });
})();
