function getCsrfToken() {
  const name = "csrftoken=";
  const decoded = decodeURIComponent(document.cookie || "");
  const parts = decoded.split(";");
  for (let i = 0; i < parts.length; i++) {
    const c = parts[i].trim();
    if (c.indexOf(name) === 0) {
      return c.substring(name.length);
    }
  }
  const hiddenInput = document.querySelector('input[name="csrfmiddlewaretoken"]');
  return hiddenInput ? hiddenInput.value : "";
}

function showToast(message) {
  const el = document.getElementById("toast-banner");
  if (!el) return;
  el.textContent = message;
  el.classList.remove("hidden");
  clearTimeout(window.__toastTimer);
  window.__toastTimer = setTimeout(() => {
    el.classList.add("hidden");
  }, 3200);
}

async function postJson(url, data) {
  const response = await fetch(url, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      "X-CSRFToken": getCsrfToken(),
    },
    body: JSON.stringify(data),
  });
  const result = await response.json();
  if (!response.ok || !result.ok) {
    throw new Error(result.error || "حدث خطأ أثناء تنفيذ الطلب");
  }
  return result;
}
