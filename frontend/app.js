const API_BASE = "http://127.0.0.1:8000/api/v1";

const SYMBOLS = [
    "BTCUSDT",
    "ETHUSDT",
    "SOLUSDT",
    "BNBUSDT",
    "XRPUSDT",
    "ADAUSDT",
];

const REFRESH_INTERVAL = 60000;

let charts = {
    performance: null,
    price: null,
    rsi: null,
    macd: null,
    bollinger: null,
};

const $ = (id) => document.getElementById(id);

const elements = {
    assetCount: $("asset-count"),
    availableCount: $("available-count"),
    topPerformer: $("top-performer"),
    topReturn: $("top-return"),
    marketStatus: $("market-status"),
    lastUpdated: $("last-updated"),
    apiStatus: $("api-status"),
    marketTable: $("market-table"),
    refreshButton: $("refresh-btn"),
    assetSelect: $("asset-select"),
    resolutionSelect: $("resolution-select"),
    analysisLimit: $("analysis-limit"),
    analyzeButton: $("analyze-btn"),
    analysisMessage: $("analysis-message"),
};

function formatNumber(value, digits = 2) {
    if (
        value === null ||
        value === undefined ||
        !Number.isFinite(value)
    ) {
        return "--";
    }

    return new Intl.NumberFormat("en-US", {
        maximumFractionDigits: digits,
    }).format(value);
}

function formatPrice(value) {
    return formatNumber(value, 8);
}

function formatPercent(value) {
    if (
        value === null ||
        value === undefined ||
        !Number.isFinite(value)
    ) {
        return "--";
    }

    return `${value > 0 ? "+" : ""}${formatNumber(value)}%`;
}

async function fetchJSON(endpoint) {
    const response = await fetch(`${API_BASE}${endpoint}`);

    if (!response.ok) {
        throw new Error(`API error: ${response.status}`);
    }

    return response.json();
}

function setAPIStatus(online, message = "") {
    elements.apiStatus.textContent = online ? "متصل" : "آفلاین";
    elements.apiStatus.className = online
        ? "status online"
        : "status offline";

    elements.marketStatus.textContent = online ? "متصل" : "قطع";

    if (message) {
        elements.lastUpdated.textContent = message;
    }
}

function createCell(value, className = "") {
    const cell = document.createElement("td");
    cell.textContent = value;

    if (className) {
        cell.className = className;
    }

    return cell;
}

function renderMarketTable(assets) {
    elements.marketTable.replaceChildren();

    for (const symbol of SYMBOLS) {
        const asset = assets[symbol];
        const row = document.createElement("tr");

        if (!asset || asset.status !== "ok") {
            row.append(
                createCell(symbol, "asset-name"),
                createCell("داده موجود نیست"),
                createCell("--"),
                createCell("--"),
                createCell("--"),
                createCell("--")
            );

            elements.marketTable.appendChild(row);
            continue;
        }

        const changeClass = asset.change_pct > 0
            ? "positive"
            : asset.change_pct < 0
                ? "negative"
                : "neutral";

        const returnClass = asset.latest_period_return_pct > 0
            ? "positive"
            : asset.latest_period_return_pct < 0
                ? "negative"
                : "neutral";

        row.append(
            createCell(symbol, "asset-name"),
            createCell(formatPrice(asset.last_price)),
            createCell(formatPercent(asset.change_pct), changeClass),
            createCell(
                formatPercent(asset.latest_period_return_pct),
                returnClass
            ),
            createCell(formatNumber(asset.rsi_14)),
            createCell(formatPercent(asset.historical_volatility_pct))
        );

        elements.marketTable.appendChild(row);
    }
}

function renderSummary(dashboard, performance) {
    elements.assetCount.textContent = dashboard.assets_count;
    elements.availableCount.textContent = dashboard.available_assets;

    const rankedAssets = Object.entries(performance.assets)
        .filter(([, asset]) => Number.isFinite(asset.total_return_pct))
        .sort(
            (a, b) => b[1].total_return_pct - a[1].total_return_pct
        );

    if (rankedAssets.length) {
        const [symbol, asset] = rankedAssets[0];

        elements.topPerformer.textContent = symbol;
        elements.topReturn.textContent =
            `${formatPercent(asset.total_return_pct)} بازده کل`;
    } else {
        elements.topPerformer.textContent = "--";
        elements.topReturn.textContent = "داده موجود نیست";
    }
}

function destroyChart(name) {
    if (charts[name]) {
        charts[name].destroy();
        charts[name] = null;
    }
}

function renderPerformanceChart(performance) {
    if (typeof Chart === "undefined") return;

    const datasets = SYMBOLS
        .filter(symbol =>
            performance.assets[symbol]?.cumulative_returns_pct?.length
        )
        .map(symbol => ({
            label: symbol,
            data: performance.assets[symbol].cumulative_returns_pct,
            tension: 0.25,
            pointRadius: 0,
            borderWidth: 2,
        }));

    const maxLength = Math.max(
        0,
        ...datasets.map(dataset => dataset.data.length)
    );

    destroyChart("performance");

    charts.performance = new Chart($("performance-chart"), {
        type: "line",
        data: {
            labels: Array.from(
                { length: maxLength },
                (_, index) => `دوره ${index + 1}`
            ),
            datasets,
        },
        options: baseChartOptions("بازده تجمعی (%)"),
    });
}

function baseChartOptions(title = "") {
    return {
        responsive: true,
        maintainAspectRatio: false,
        interaction: {
            intersect: false,
            mode: "index",
        },
        plugins: {
            legend: {
                position: "bottom",
                labels: {
                    color: "#cbd5e1",
                    usePointStyle: true,
                },
            },
        },
        scales: {
            x: {
                ticks: {
                    color: "#94a3b8",
                    maxTicksLimit: 8,
                },
                grid: {
                    color: "#263449",
                },
            },
            y: {
                title: {
                    display: Boolean(title),
                    text: title,
                    color: "#94a3b8",
                },
                ticks: {
                    color: "#94a3b8",
                },
                grid: {
                    color: "#263449",
                },
            },
        },
    };
}

async function loadDashboard() {
    elements.refreshButton.disabled = true;
    elements.refreshButton.textContent = "در حال دریافت...";

    try {
        const symbols = SYMBOLS.join(",");

        const [dashboard, performance] = await Promise.all([
            fetchJSON("/dashboard/overview?resolution=60&limit=100"),
            fetchJSON(
                `/analytics/performance?symbols=${symbols}&resolution=60&limit=100`
            ),
        ]);

        renderSummary(dashboard, performance);
        renderMarketTable(dashboard.assets);
        renderPerformanceChart(performance);

        setAPIStatus(
            true,
            `آخرین بروزرسانی: ${new Date().toLocaleTimeString("fa-IR")}`
        );
    } catch (error) {
        console.error("Dashboard error:", error);

        setAPIStatus(false, "خطا در دریافت اطلاعات");

        elements.marketTable.replaceChildren();

        const row = document.createElement("tr");
        row.appendChild(createCell("اتصال به API برقرار نشد."));
        elements.marketTable.appendChild(row);
    } finally {
        elements.refreshButton.disabled = false;
        elements.refreshButton.textContent = "↻ بروزرسانی اطلاعات";
    }
}

function getLabels(rows) {
    return rows.map(item =>
        new Date(item.timestamp * 1000).toLocaleString("fa-IR")
    );
}

function setIndicator(id, value, digits = 2) {
    $(id).textContent = formatNumber(value, digits);
}

function getRsiStatus(value) {
    if (value === null || !Number.isFinite(value)) return "داده ناکافی";
    if (value >= 70) return "اشباع خرید";
    if (value <= 30) return "اشباع فروش";
    if (value > 50) return "تمایل مثبت";
    if (value < 50) return "تمایل منفی";
    return "خنثی";
}

function analyzeMarket(latest) {
    const signals = [];

    if (Number.isFinite(latest.close) && Number.isFinite(latest.sma_20)) {
        signals.push(latest.close > latest.sma_20 ? 1 : -1);
    }

    if (Number.isFinite(latest.macd) && Number.isFinite(latest.macd_signal)) {
        signals.push(latest.macd > latest.macd_signal ? 1 : -1);
    }

    if (Number.isFinite(latest.rsi_14)) {
        if (latest.rsi_14 > 50 && latest.rsi_14 < 70) {
            signals.push(1);
        } else if (latest.rsi_14 < 50 && latest.rsi_14 > 30) {
            signals.push(-1);
        } else {
            signals.push(0);
        }
    }

    if (!signals.length) {
        return {
            label: "داده ناکافی",
            description: "برای ارزیابی، اطلاعات کافی وجود ندارد.",
            className: "neutral",
        };
    }

    const score = signals.reduce((sum, value) => sum + value, 0);

    if (score >= 2) {
        return {
            label: "تمایل صعودی",
            description: "بیشتر شاخص‌های بررسی‌شده وضعیت مثبت دارند.",
            className: "bullish",
        };
    }

    if (score <= -2) {
        return {
            label: "تمایل نزولی",
            description: "بیشتر شاخص‌های بررسی‌شده وضعیت منفی دارند.",
            className: "bearish",
        };
    }

    return {
        label: "خنثی / ترکیبی",
        description: "شاخص‌ها سیگنال یکسانی ارائه نمی‌کنند.",
        className: "neutral",
    };
}

function renderIndicators(data) {
    const rows = data.data;

    if (!rows.length) {
        throw new Error("No candle data available");
    }

    const latest = rows[rows.length - 1];

    $("asset-price").textContent = formatPrice(latest.close);
    $("asset-rsi").textContent = formatNumber(latest.rsi_14);
    $("asset-macd").textContent = formatNumber(latest.macd, 6);
    $("asset-sma").textContent = formatPrice(latest.sma_20);
    $("asset-ema").textContent = formatPrice(latest.ema_20);
    $("asset-volatility").textContent =
        formatPercent(latest.historical_volatility);

    $("rsi-status").textContent = getRsiStatus(latest.rsi_14);

    $("macd-status").textContent =
        Number.isFinite(latest.macd) &&
        Number.isFinite(latest.macd_signal)
            ? latest.macd > latest.macd_signal
                ? "بالاتر از Signal"
                : "پایین‌تر از Signal"
            : "داده ناکافی";

    const signal = analyzeMarket(latest);

    $("market-signal").textContent = signal.description;

    const badge = $("signal-badge");
    badge.textContent = signal.label;
    badge.className = `signal-badge ${signal.className}`;

    elements.analysisMessage.textContent =
        `${data.symbol} | بازه: ${data.resolution} | تعداد کندل: ${data.count} | آخرین قیمت: ${formatPrice(latest.close)} USDT`;
}

function renderPriceChart(rows) {
    destroyChart("price");

    charts.price = new Chart($("asset-price-chart"), {
        type: "line",
        data: {
            labels: getLabels(rows),
            datasets: [
                {
                    label: "قیمت",
                    data: rows.map(item => item.close),
                    borderColor: "#38bdf8",
                    borderWidth: 2,
                    pointRadius: 0,
                    tension: 0.2,
                },
                {
                    label: "SMA 20",
                    data: rows.map(item => item.sma_20),
                    borderColor: "#f59e0b",
                    borderWidth: 1.5,
                    pointRadius: 0,
                    spanGaps: true,
                },
                {
                    label: "EMA 20",
                    data: rows.map(item => item.ema_20),
                    borderColor: "#a78bfa",
                    borderWidth: 1.5,
                    pointRadius: 0,
                    spanGaps: true,
                },
            ],
        },
        options: baseChartOptions("قیمت (USDT)"),
    });
}

function renderRsiChart(rows) {
    destroyChart("rsi");

    charts.rsi = new Chart($("asset-rsi-chart"), {
        type: "line",
        data: {
            labels: getLabels(rows),
            datasets: [
                {
                    label: "RSI 14",
                    data: rows.map(item => item.rsi_14),
                    borderColor: "#38bdf8",
                    borderWidth: 2,
                    pointRadius: 0,
                    spanGaps: true,
                },
                {
                    label: "محدوده ۷۰",
                    data: rows.map(() => 70),
                    borderColor: "#ef4444",
                    borderDash: [6, 5],
                    pointRadius: 0,
                    borderWidth: 1,
                },
                {
                    label: "محدوده ۳۰",
                    data: rows.map(() => 30),
                    borderColor: "#22c55e",
                    borderDash: [6, 5],
                    pointRadius: 0,
                    borderWidth: 1,
                },
            ],
        },
        options: {
            ...baseChartOptions("RSI"),
            scales: {
                ...baseChartOptions("RSI").scales,
                y: {
                    min: 0,
                    max: 100,
                    ticks: { color: "#94a3b8" },
                    grid: { color: "#263449" },
                },
            },
        },
    });
}

function renderMacdChart(rows) {
    destroyChart("macd");

    charts.macd = new Chart($("asset-macd-chart"), {
        data: {
            labels: getLabels(rows),
            datasets: [
                {
                    type: "bar",
                    label: "Histogram",
                    data: rows.map(item => item.macd_histogram),
                    backgroundColor: rows.map(item =>
                        Number.isFinite(item.macd_histogram) &&
                        item.macd_histogram >= 0
                            ? "#22c55e99"
                            : "#ef444499"
                    ),
                    borderWidth: 0,
                },
                {
                    type: "line",
                    label: "MACD",
                    data: rows.map(item => item.macd),
                    borderColor: "#38bdf8",
                    borderWidth: 2,
                    pointRadius: 0,
                    spanGaps: true,
                },
                {
                    type: "line",
                    label: "Signal",
                    data: rows.map(item => item.macd_signal),
                    borderColor: "#f59e0b",
                    borderWidth: 2,
                    pointRadius: 0,
                    spanGaps: true,
                },
            ],
        },
        options: baseChartOptions("MACD"),
    });
}

function renderBollingerChart(rows) {
    destroyChart("bollinger");

    charts.bollinger = new Chart($("asset-bollinger-chart"), {
        type: "line",
        data: {
            labels: getLabels(rows),
            datasets: [
                {
                    label: "قیمت",
                    data: rows.map(item => item.close),
                    borderColor: "#38bdf8",
                    borderWidth: 2,
                    pointRadius: 0,
                },
                {
                    label: "باند بالا",
                    data: rows.map(item => item.bb_upper),
                    borderColor: "#ef4444",
                    borderDash: [5, 5],
                    borderWidth: 1,
                    pointRadius: 0,
                    spanGaps: true,
                },
                {
                    label: "میانگین",
                    data: rows.map(item => item.bb_middle),
                    borderColor: "#f59e0b",
                    borderWidth: 1,
                    pointRadius: 0,
                    spanGaps: true,
                },
                {
                    label: "باند پایین",
                    data: rows.map(item => item.bb_lower),
                    borderColor: "#22c55e",
                    borderDash: [5, 5],
                    borderWidth: 1,
                    pointRadius: 0,
                    spanGaps: true,
                },
            ],
        },
        options: baseChartOptions("قیمت (USDT)"),
    });
}

async function loadAssetAnalysis() {
    const symbol = elements.assetSelect.value;
    const resolution = elements.resolutionSelect.value;
    const limit = elements.analysisLimit.value;

    elements.analyzeButton.disabled = true;
    elements.analyzeButton.textContent = "در حال تحلیل...";
    elements.analysisMessage.textContent = "در حال دریافت داده‌ها...";

    try {
        const data = await fetchJSON(
            `/analytics/${encodeURIComponent(symbol)}?resolution=${encodeURIComponent(resolution)}&limit=${encodeURIComponent(limit)}`
        );

        if (!data.data?.length) {
            throw new Error("No data available");
        }

        if (typeof Chart === "undefined") {
            throw new Error("Chart.js is unavailable");
        }

        renderIndicators(data);
        renderPriceChart(data.data);
        renderRsiChart(data.data);
        renderMacdChart(data.data);
        renderBollingerChart(data.data);

    } catch (error) {
        console.error("Asset analysis failed:", error);

        elements.analysisMessage.textContent =
            `خطا در تحلیل: ${error.message}`;

    } finally {
        elements.analyzeButton.disabled = false;
        elements.analyzeButton.textContent = "تحلیل دارایی";
    }
}

elements.refreshButton.addEventListener("click", loadDashboard);
elements.analyzeButton.addEventListener("click", loadAssetAnalysis);

loadDashboard();

setInterval(() => {
    if (!elements.refreshButton.disabled) {
        loadDashboard();
    }
}, REFRESH_INTERVAL);