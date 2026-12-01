(function () {
  const tg = window.Telegram && window.Telegram.WebApp ? window.Telegram.WebApp : null;
  if (tg) {
    tg.ready();
    tg.expand();
  }

  const params = new URLSearchParams(window.location.search);
  const orderId = params.get("order_id");
  const summaryEl = document.getElementById("order-summary");
  const providersEl = document.getElementById("providers");
  const badgeEl = document.getElementById("mode-badge");
  const testNoticeEl = document.getElementById("test-notice");
  const statusEl = document.getElementById("status-msg");

  function setStatus(text, isError) {
    statusEl.textContent = text;
    statusEl.className = isError ? "status-msg error" : "status-msg";
  }

  function formatUzs(amount) {
    return Number(amount || 0).toLocaleString("ru-RU") + " so‘m";
  }

  async function loadOrder() {
    if (!orderId) {
      summaryEl.innerHTML = "<p>Buyurtma ID topilmadi.</p>";
      return;
    }

    const headers = {};
    if (tg && tg.initData) {
      headers["X-Telegram-Init-Data"] = tg.initData;
    }

    const res = await fetch(`/api/orders/${encodeURIComponent(orderId)}`, { headers });
    if (!res.ok) {
      summaryEl.innerHTML = "<p>Buyurtmani yuklab bo‘lmadi yoki ruxsat yo‘q.</p>";
      return;
    }

    const data = await res.json();
    const isTest = data.payment_mode === "test";
    badgeEl.textContent = isTest ? "TEST REJIMI" : "RASMIY TO‘LOV";
    badgeEl.className = isTest ? "badge test" : "badge";

    if (isTest) {
      testNoticeEl.classList.remove("hidden");
    }

    summaryEl.innerHTML = `
      <div><strong>Buyurtma ID:</strong> ${data.order_id}</div>
      <div><strong>Kitob:</strong> ${data.book_title} (${data.book_id})</div>
      <div><strong>Summa:</strong> ${formatUzs(data.amount_uzs)}</div>
      <div><strong>To‘lov holati:</strong> ${data.payment_status}</div>
    `;

    providersEl.innerHTML = "";
    if (data.payment_status === "paid") {
      setStatus("To‘lov allaqachon tasdiqlangan. Botga qaytib chekni yuboring.", false);
      return;
    }

    Object.entries(data.providers || {}).forEach(([key, info]) => {
      const btn = document.createElement("button");
      btn.className = `pay-btn ${key}`;
      const label = key === "payme" ? "Payme orqali to‘lash" : "Click orqali to‘lash";
      btn.textContent = info.is_test_mode ? `${label} (Test simulyatsiya)` : label;

      btn.addEventListener("click", async () => {
        if (!info.is_test_mode && info.checkout_url) {
          if (tg && tg.openLink) {
            tg.openLink(info.checkout_url);
          } else {
            window.location.href = info.checkout_url;
          }
          return;
        }

        btn.disabled = true;
        setStatus("Test webhook yuborilmoqda...", false);
        const simRes = await fetch("/api/payments/test-simulate", {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
            ...headers,
          },
          body: JSON.stringify({ order_id: data.order_id, provider: key }),
        });

        if (simRes.ok) {
          setStatus("Test to‘lov tasdiqlandi! Botga qaytib to‘lov chekini yuboring.", false);
          if (tg) {
            setTimeout(() => tg.close(), 1500);
          }
        } else {
          btn.disabled = false;
          setStatus("To‘lovni tasdiqlashda xatolik yuz berdi.", true);
        }
      });

      providersEl.appendChild(btn);
    });
  }

  loadOrder().catch(() => {
    setStatus("Server bilan ulanishda xatolik.", true);
  });
})();
