
(() => {
    const API = "http://127.0.0.1:8000/api/v1";
    const symbols = ["BTCUSDT","ETHUSDT","SOLUSDT","BNBUSDT","XRPUSDT","ADAUSDT"];
    const fmt = (v, d=2) => v == null || !Number.isFinite(Number(v))
        ? "—" : Number(v).toLocaleString("fa-IR",{maximumFractionDigits:d});
    const pct = v => v == null ? "—" : `${fmt(v)}٪`;
    const section = document.createElement("section");
    section.id = "backtest-dashboard";
    section.className = "panel";
    section.innerHTML = `
      <div class="section-header"><div><h2>بک‌تست مدل یادگیری ماشین</h2>
      <p>Random Forest · معاملات آزمایشی، بدون اجرای سفارش واقعی</p></div></div>
      <div class="analysis-controls">
        <div class="control-group"><label for="bt-symbol">دارایی</label>
        <select id="bt-symbol">${symbols.map(s=>`<option value="${s}">${s}</option>`).join("")}</select></div>
        <button id="bt-run" type="button">اجرای بک‌تست</button>
      </div>
      <p id="bt-message" class="analysis-message" role="status">برای بررسی عملکرد تاریخی، بک‌تست را اجرا کنید.</p>
      <div class="indicator-grid">
        <article class="indicator-card"><span>بازده استراتژی</span><h3 id="bt-return">—</h3></article>
        <article class="indicator-card"><span>بازده Buy &amp; Hold</span><h3 id="bt-benchmark">—</h3></article>
        <article class="indicator-card"><span>حداکثر افت سرمایه</span><h3 id="bt-drawdown">—</h3></article>
        <article class="indicator-card"><span>نرخ برد</span><h3 id="bt-win">—</h3></article>
        <article class="indicator-card"><span>Profit Factor</span><h3 id="bt-pf">—</h3></article>
        <article class="indicator-card"><span>تعداد ورودها</span><h3 id="bt-trades">—</h3></article>
      </div>
      <p class="analysis-message">نتایج تاریخی تضمین‌کننده عملکرد آینده نیستند. قیمت اجرای کندل بسته‌شده فرض ساده‌شده است؛ توصیه معاملاتی نیست.</p>`;
    document.querySelector("footer").before(section);
    const ids = ["bt-return","bt-benchmark","bt-drawdown","bt-win","bt-pf","bt-trades"];
    const button = section.querySelector("#bt-run");
    button.addEventListener("click", async () => {
        const get = id => section.querySelector("#"+id);
        ids.forEach(id => get(id).textContent="—");
        button.disabled=true;
        get("bt-message").textContent="در حال اجرای بک‌تست؛ ممکن است کمی طول بکشد…";
        try {
            const symbol=get("bt-symbol").value;
            const response=await fetch(`${API}/backtesting/${encodeURIComponent(symbol)}/forecasting?resolution=60&limit=2160`);
            if (!response.ok) {
                let detail=`HTTP ${response.status}`;
                try { const body=await response.json(); if(typeof body.detail==="string") detail=body.detail; } catch {}
                throw new Error(detail);
            }
            const result=await response.json();
            const m=result.metrics;
            if(!m) throw new Error("خروجی معیارهای بک‌تست موجود نیست.");
            get("bt-return").textContent=pct(m.strategy_return_pct);
            get("bt-benchmark").textContent=pct(m.buy_hold_return_pct);
            get("bt-drawdown").textContent=pct(m.strategy_max_drawdown_pct);
            get("bt-win").textContent=pct(m.win_rate_pct);
            get("bt-pf").textContent=fmt(m.profit_factor);
            get("bt-trades").textContent=fmt(m.trade_entries,0);
            get("bt-message").textContent=`${symbol} | کندل یک‌ساعته | هزینه و لغزش: ${pct(m.total_fees_and_slippage_pct)} (اثر تجمعی)`;
        } catch(error) {
            get("bt-message").textContent=`خطا در اجرای بک‌تست: ${error.message}`;
        } finally { button.disabled=false; }
    });
})();
