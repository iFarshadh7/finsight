/* =========================================
   FinSight Machine Learning Dashboard
   ========================================= */

(() => {
    const API_BASE = "http://127.0.0.1:8000/api/v1";

    let evaluationChart = null;
    let importanceChart = null;

    const formatNumber = (value, digits = 3) => {
        if (value === null || value === undefined) {
            return "--";
        }

        const number = Number(value);

        if (!Number.isFinite(number)) {
            return "--";
        }

        return number.toFixed(digits);
    };

    const formatPercent = (value, digits = 3) => {
        if (value === null || value === undefined) {
            return "--";
        }

        const number = Number(value);

        if (!Number.isFinite(number)) {
            return "--";
        }

        const sign = number > 0 ? "+" : "";

        return `${sign}${number.toFixed(digits)}%`;
    };

    const percentFromDecimal = (value) => {
        const number = Number(value);

        return Number.isFinite(number)
            ? number * 100
            : null;
    };

    const setText = (id, value) => {
        const element = document.getElementById(id);

        if (element) {
            element.textContent = value;
        }
    };

    const setDirectionColor = (id, direction) => {
        const element = document.getElementById(id);

        if (!element) {
            return;
        }

        element.classList.remove(
            "ml-positive",
            "ml-negative"
        );

        if (direction === "up") {
            element.classList.add("ml-positive");
        }

        if (direction === "down") {
            element.classList.add("ml-negative");
        }
    };

    const getDirectionLabel = (direction) => {
        const labels = {
            up: "صعودی",
            down: "نزولی",
            flat: "خنثی",
        };

        return labels[direction] || "--";
    };

    const setMessage = (message, isError = false) => {
        const element = document.getElementById("ml-message");

        if (!element) {
            return;
        }

        element.textContent = message;
        element.classList.toggle("error", isError);
    };

    const destroyCharts = () => {
        if (evaluationChart) {
            evaluationChart.destroy();
            evaluationChart = null;
        }

        if (importanceChart) {
            importanceChart.destroy();
            importanceChart = null;
        }
    };

    const resetDashboard = () => {
        const fields = [
            "ml-return",
            "ml-direction",
            "ml-samples",
            "ml-accuracy",
            "ml-mae",
            "ml-rmse",
            "ml-folds",
        ];

        fields.forEach((id) => setText(id, "--"));

        setDirectionColor("ml-return", null);
        setDirectionColor("ml-direction", null);

        destroyCharts();
    };

    async function fetchJSON(url) {
        const response = await fetch(url);

        if (!response.ok) {
            let detail = `HTTP ${response.status}`;

            try {
                const error = await response.json();

                if (typeof error.detail === "string") {
                    detail = error.detail;
                }
            } catch {
                // Keep HTTP error message.
            }

            throw new Error(detail);
        }

        return response.json();
    }

    async function getForecast(symbol, resolution) {
        const params = new URLSearchParams({
            resolution: resolution,
        });

        return fetchJSON(
            `${API_BASE}/forecasting/${encodeURIComponent(symbol)}?${params}`
        );
    }

    async function getEvaluation(symbol, resolution) {
        const params = new URLSearchParams({
            resolution: resolution,
        });

        return fetchJSON(
            `${API_BASE}/forecasting/${encodeURIComponent(symbol)}/evaluate?${params}`
        );
    }

    function renderForecast(result) {
        const prediction = result.prediction || {};

        const predictedReturn = prediction.next_return_pct;
        const direction = prediction.direction;

        setText(
            "ml-return",
            formatPercent(predictedReturn)
        );

        setText(
            "ml-direction",
            getDirectionLabel(direction)
        );

        setText(
            "ml-samples",
            result.training_samples ?? "--"
        );

        setDirectionColor("ml-return", direction);
        setDirectionColor("ml-direction", direction);

        renderFeatureImportance(
            result.feature_importance || {}
        );
    }

    function renderEvaluation(result) {
        const metrics = result.metrics || {};

        const mae = percentFromDecimal(metrics.mae);
        const rmse = percentFromDecimal(metrics.rmse);

        setText(
            "ml-accuracy",
            formatPercent(metrics.direction_accuracy_pct, 2)
        );

        setText(
            "ml-mae",
            mae === null ? "--" : `${formatNumber(mae, 3)}%`
        );

        setText(
            "ml-rmse",
            rmse === null ? "--" : `${formatNumber(rmse, 3)}%`
        );

        setText(
            "ml-folds",
            result.folds?.length ?? "--"
        );

        renderEvaluationChart(
            result.actuals || [],
            result.predictions || []
        );
    }

    function renderEvaluationChart(actuals, predictions) {
        const canvas = document.getElementById(
            "ml-evaluation-chart"
        );

        if (!canvas || typeof Chart === "undefined") {
            return;
        }

        if (
            !Array.isArray(actuals) ||
            !Array.isArray(predictions) ||
            actuals.length !== predictions.length ||
            actuals.length === 0
        ) {
            return;
        }

        const labels = actuals.map(
            (_, index) => `نمونه ${index + 1}`
        );

        const actualReturns = actuals.map(
            percentFromDecimal
        );

        const predictedReturns = predictions.map(
            percentFromDecimal
        );

        if (evaluationChart) {
            evaluationChart.destroy();
        }

        evaluationChart = new Chart(canvas, {
            type: "line",

            data: {
                labels: labels,

                datasets: [
                    {
                        label: "بازده واقعی",
                        data: actualReturns,
                        borderColor: "#38bdf8",
                        backgroundColor: "#38bdf8",
                        borderWidth: 2,
                        pointRadius: 2,
                        tension: 0.2,
                    },
                    {
                        label: "بازده پیش‌بینی‌شده",
                        data: predictedReturns,
                        borderColor: "#f59e0b",
                        backgroundColor: "#f59e0b",
                        borderWidth: 2,
                        pointRadius: 2,
                        tension: 0.2,
                    },
                ],
            },

            options: {
                responsive: true,
                maintainAspectRatio: false,

                interaction: {
                    mode: "index",
                    intersect: false,
                },

                plugins: {
                    legend: {
                        position: "bottom",
                        labels: {
                            color: "#94a3b8",
                        },
                    },

                    tooltip: {
                        callbacks: {
                            label: (context) => {
                                return `${context.dataset.label}: ${context.parsed.y.toFixed(3)}%`;
                            },
                        },
                    },
                },

                scales: {
                    x: {
                        ticks: {
                            color: "#94a3b8",
                            maxTicksLimit: 10,
                        },

                        grid: {
                            color: "rgba(148, 163, 184, 0.08)",
                        },
                    },

                    y: {
                        title: {
                            display: true,
                            text: "بازده (%)",
                            color: "#94a3b8",
                        },

                        ticks: {
                            color: "#94a3b8",

                            callback: (value) => `${value}%`,
                        },

                        grid: {
                            color: "rgba(148, 163, 184, 0.12)",
                        },
                    },
                },
            },
        });
    }

    function renderFeatureImportance(featureImportance) {
        const canvas = document.getElementById(
            "ml-importance-chart"
        );

        if (!canvas || typeof Chart === "undefined") {
            return;
        }

        const labelsMap = {
            return_1: "بازده دوره ۱",
            return_3: "بازده دوره ۳",
            return_6: "بازده دوره ۶",
            sma_ratio: "نسبت میانگین متحرک",
            volatility_20: "نوسان ۲۰ دوره",
            rsi_14: "RSI 14",
            volume_change: "تغییر حجم",
        };

        const entries = Object.entries(featureImportance)
            .filter(([, value]) => Number.isFinite(Number(value)))
            .sort((a, b) => Number(b[1]) - Number(a[1]));

        if (!entries.length) {
            return;
        }

        const labels = entries.map(
            ([key]) => labelsMap[key] || key
        );

        const values = entries.map(
            ([, value]) => Number(value) * 100
        );

        if (importanceChart) {
            importanceChart.destroy();
        }

        importanceChart = new Chart(canvas, {
            type: "bar",

            data: {
                labels: labels,

                datasets: [
                    {
                        label: "اهمیت نسبی (%)",
                        data: values,

                        backgroundColor: [
                            "#38bdf8",
                            "#818cf8",
                            "#22c55e",
                            "#f59e0b",
                            "#a78bfa",
                            "#14b8a6",
                            "#ec4899",
                        ],

                        borderRadius: 6,
                    },
                ],
            },

            options: {
                indexAxis: "y",
                responsive: true,
                maintainAspectRatio: false,

                plugins: {
                    legend: {
                        display: false,
                    },

                    tooltip: {
                        callbacks: {
                            label: (context) => {
                                return `${context.parsed.x.toFixed(2)}%`;
                            },
                        },
                    },
                },

                scales: {
                    x: {
                        beginAtZero: true,

                        ticks: {
                            color: "#94a3b8",
                            callback: (value) => `${value}%`,
                        },

                        grid: {
                            color: "rgba(148, 163, 184, 0.12)",
                        },
                    },

                    y: {
                        ticks: {
                            color: "#94a3b8",
                        },

                        grid: {
                            display: false,
                        },
                    },
                },
            },
        });
    }

    async function runMLAnalysis() {
        const symbol = document.getElementById(
            "ml-asset-select"
        ).value;

        const resolution = document.getElementById(
            "ml-resolution-select"
        ).value;

        const button = document.getElementById(
            "ml-analyze-btn"
        );

        button.disabled = true;
        button.textContent = "در حال تحلیل...";

        resetDashboard();

        setMessage(
            `در حال اجرای مدل و ارزیابی ${symbol} ...`
        );

        try {
            const results = await Promise.allSettled([
                getForecast(symbol, resolution),
                getEvaluation(symbol, resolution),
            ]);

            const forecast = results[0];
            const evaluation = results[1];

            const errors = [];

            if (forecast.status === "fulfilled") {
                renderForecast(forecast.value);
            } else {
                errors.push(
                    `پیش‌بینی: ${forecast.reason.message}`
                );
            }

            if (evaluation.status === "fulfilled") {
                renderEvaluation(evaluation.value);
            } else {
                errors.push(
                    `ارزیابی: ${evaluation.reason.message}`
                );
            }

            if (errors.length === 2) {
                setMessage(errors.join(" | "), true);
            } else if (errors.length === 1) {
                setMessage(
                    `بخشی از تحلیل انجام شد. ${errors.join(" | ")}`,
                    true
                );
            } else {
                setMessage(
                    `${symbol} | تایم‌فریم ${resolution} | پیش‌بینی و ارزیابی با موفقیت انجام شد.`
                );
            }
        } catch (error) {
            setMessage(
                `خطا در اجرای تحلیل: ${error.message}`,
                true
            );
        } finally {
            button.disabled = false;
            button.textContent = "اجرای مدل هوش مصنوعی";
        }
    }

    function createMLDashboard() {
        const footer = document.querySelector("footer");

        if (!footer) {
            console.error("FinSight ML: footer not found");
            return;
        }

        if (document.getElementById("ml-dashboard")) {
            return;
        }

        const section = document.createElement("section");

        section.id = "ml-dashboard";
        section.className = "panel";

        section.innerHTML = `
            <div class="section-header">
                <div>
                    <h2>پیش‌بینی هوشمند بازار</h2>
                    <p class="ml-description">
                        تحلیل بازده کندل بعدی با یادگیری ماشین
                    </p>
                </div>
            </div>

            <div class="ml-controls">
                <div class="ml-control">
                    <label for="ml-asset-select">دارایی</label>

                    <select id="ml-asset-select">
                        <option value="BTCUSDT">Bitcoin (BTC)</option>
                        <option value="ETHUSDT">Ethereum (ETH)</option>
                        <option value="SOLUSDT">Solana (SOL)</option>
                        <option value="BNBUSDT">BNB</option>
                        <option value="XRPUSDT">XRP</option>
                        <option value="ADAUSDT">Cardano (ADA)</option>
                    </select>
                </div>

                <div class="ml-control">
                    <label for="ml-resolution-select">
                        بازه زمانی
                    </label>

                    <select id="ml-resolution-select">
                        <option value="60">۱ ساعته</option>
                        <option value="240">۴ ساعته</option>
                        <option value="D">روزانه</option>
                    </select>
                </div>

                <button id="ml-analyze-btn">
                    اجرای مدل هوش مصنوعی
                </button>
            </div>

            <div id="ml-message" class="ml-message">
                برای شروع، دارایی را انتخاب و مدل را اجرا کنید.
            </div>

            <div class="ml-metrics-grid">

                <article class="ml-metric">
                    <span>بازده پیش‌بینی‌شده</span>
                    <strong id="ml-return">--</strong>
                    <small>کندل بعدی</small>
                </article>

                <article class="ml-metric">
                    <span>جهت احتمالی بازار</span>
                    <strong id="ml-direction">--</strong>
                    <small>خروجی مدل</small>
                </article>

                <article class="ml-metric">
                    <span>نمونه‌های آموزشی</span>
                    <strong id="ml-samples">--</strong>
                    <small>تعداد نمونه</small>
                </article>

                <article class="ml-metric">
                    <span>دقت تشخیص جهت</span>
                    <strong id="ml-accuracy">--</strong>
                    <small>ارزیابی تاریخی</small>
                </article>

                <article class="ml-metric">
                    <span>MAE</span>
                    <strong id="ml-mae">--</strong>
                    <small>میانگین خطای مطلق</small>
                </article>

                <article class="ml-metric">
                    <span>RMSE</span>
                    <strong id="ml-rmse">--</strong>
                    <small>ریشه میانگین مربع خطا</small>
                </article>

                <article class="ml-metric">
                    <span>بخش‌های ارزیابی</span>
                    <strong id="ml-folds">--</strong>
                    <small>Walk-forward</small>
                </article>

            </div>

            <div class="ml-warning">
                <strong>محدودیت مدل:</strong>
                پیش‌بینی بر اساس داده‌های تاریخی انجام می‌شود
                و تضمینی برای حرکت آینده بازار نیست.
                عملکرد گذشته مدل را پیش از هر نتیجه‌گیری
                بررسی کنید. این خروجی توصیه معاملاتی نیست.
            </div>

            <div class="ml-chart-grid">

                <article class="ml-chart-card">
                    <h3>
                        مقایسه بازده واقعی و پیش‌بینی‌شده
                    </h3>

                    <div class="ml-chart-wrapper">
                        <canvas id="ml-evaluation-chart">
                        </canvas>
                    </div>

                    <p class="ml-chart-caption">
                        مقایسه نتایج واقعی با پیش‌بینی‌های
                        ارزیابی تاریخی، به‌ترتیب نمونه‌ها.
                    </p>
                </article>

                <article class="ml-chart-card">
                    <h3>
                        اهمیت ویژگی‌های مدل
                    </h3>

                    <div class="ml-chart-wrapper">
                        <canvas id="ml-importance-chart">
                        </canvas>
                    </div>

                    <p class="ml-chart-caption">
                        سهم نسبی ویژگی‌ها در مدل پیش‌بینی فعلی؛
                        به‌معنی رابطه علت و معلولی نیست.
                    </p>
                </article>

            </div>
        `;

        footer.before(section);

        document
            .getElementById("ml-analyze-btn")
            .addEventListener("click", runMLAnalysis);
    }

    function loadMLStyles() {
        if (document.getElementById("ml-stylesheet")) {
            return;
        }

        const link = document.createElement("link");

        link.id = "ml-stylesheet";
        link.rel = "stylesheet";
        link.href = "ml.css";

        document.head.appendChild(link);
    }

    function init() {
        loadMLStyles();
        createMLDashboard();
    }

    if (document.readyState === "loading") {
        document.addEventListener(
            "DOMContentLoaded",
            init
        );
    } else {
        init();
    }
})();