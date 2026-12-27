// Textile Insights Pro - Client-side Application Logic
const API_BASE_URL = window.location.origin.includes("http") ? window.location.origin : "http://localhost:8000";

let chartInstances = {};

// DOM Ready
document.addEventListener("DOMContentLoaded", () => {
    initNavigation();
    initForms();
    checkBackendHealth();
    loadDashboardStats();

    document.getElementById("btn-refresh-data")?.addEventListener("click", () => {
        loadDashboardStats();
    });
});

/* -------------------------------------------------------------
   1. NAVIGATION & ROUTING
------------------------------------------------------------- */
function initNavigation() {
    const navButtons = document.querySelectorAll(".nav-item");
    const pageViews = document.querySelectorAll(".page-view");
    const titleElem = document.getElementById("current-page-title");
    const subtitleElem = document.getElementById("current-page-subtitle");

    const pageMeta = {
        "dashboard": { title: "Executive Dashboard", subtitle: "Real-time textile enterprise analytics & AI predictions" },
        "sales-prediction": { title: "Sales Revenue Prediction", subtitle: "Linear Regression model trained on 50,000 invoices" },
        "demand-prediction": { title: "Demand Level Classification", subtitle: "Random Forest model evaluating customer and inventory patterns" },
        "segmentation": { title: "Customer Segmentation", subtitle: "K-Means clustering grouping buyer behavior into strategic tiers" },
        "inventory": { title: "Inventory Analytics", subtitle: "Stock levels, replenishment alerts, and inventory turn analysis" },
        "customer-analytics": { title: "Customer Intelligence", subtitle: "Loyalty, retail vs wholesale splits, and channel preferences" },
        "reports": { title: "Business Intelligence Reports", subtitle: "Strategic category and fabric sales insights" },
        "about": { title: "System Architecture", subtitle: "Dataset documentation, model parameters, and technical stack" }
    };

    navButtons.forEach(btn => {
        btn.addEventListener("click", () => {
            const targetPage = btn.getAttribute("data-page");
            
            navButtons.forEach(b => b.classList.remove("active"));
            btn.classList.add("active");

            pageViews.forEach(view => {
                view.classList.remove("active");
                if (view.id === `page-${targetPage}`) {
                    view.classList.add("active");
                }
            });

            if (pageMeta[targetPage]) {
                titleElem.textContent = pageMeta[targetPage].title;
                subtitleElem.textContent = pageMeta[targetPage].subtitle;
            }

            // Trigger chart resize if needed
            window.dispatchEvent(new Event('resize'));
        });
    });
}

/* -------------------------------------------------------------
   2. HEALTH & LIVE DATA LOADING
------------------------------------------------------------- */
async function checkBackendHealth() {
    const badge = document.getElementById("api-status-badge");
    try {
        const res = await fetch(`${API_BASE_URL}/api/health`);
        const data = await res.json();
        if (data.status === "healthy") {
            badge.innerHTML = `<span class="pulse-indicator"></span> Backend Connected`;
            badge.style.color = "var(--accent-emerald)";
            badge.style.background = "#ecfdf5";
            badge.style.borderColor = "#a7f3d0";
        }
    } catch (e) {
        badge.innerHTML = `<span class="pulse-indicator" style="background: var(--accent-rose)"></span> Backend Disconnected`;
        badge.style.color = "var(--accent-rose)";
        badge.style.background = "#fff1f2";
        badge.style.borderColor = "#fecdd3";
    }
}

async function loadDashboardStats() {
    try {
        const res = await fetch(`${API_BASE_URL}/api/dashboard-stats`);
        if (!res.ok) throw new Error("Failed to load dashboard data");
        const data = await res.json();

        // Update KPI Cards
        const s = data.summary;
        document.getElementById("kpi-revenue").textContent = `₹${formatNumber(s.total_revenue)}`;
        document.getElementById("kpi-profit").textContent = `₹${formatNumber(s.gross_profit)}`;
        document.getElementById("kpi-quantity").textContent = s.quantity_sold.toLocaleString();
        document.getElementById("kpi-rating").textContent = `${s.avg_rating} ★`;
        document.getElementById("kpi-margin").textContent = `${s.profit_margin}% Margin`;
        document.getElementById("kpi-orders").textContent = `${s.total_orders.toLocaleString()} Invoices`;

        // Render Dashboard Charts
        renderMonthlyRevenueChart(data.monthly_sales);
        renderDemandDistributionChart(data.demand_distribution);
        renderCategorySalesChart(data.category_sales);
        renderCitySalesChart(data.city_sales);

        // Render Analytics Sub-tabs
        renderInventoryAnalytics(data.inventory_analytics);
        renderCustomerAnalytics(data.customer_analytics);
        renderReports(data);

    } catch (err) {
        console.error("Error loading dashboard stats:", err);
    }
}

/* -------------------------------------------------------------
   3. CHARTS RENDERING (Chart.js)
------------------------------------------------------------- */
function renderMonthlyRevenueChart(monthlyData) {
    const ctx = document.getElementById("chart-monthly-revenue");
    if (!ctx) return;
    if (chartInstances.monthlyRevenue) chartInstances.monthlyRevenue.destroy();

    chartInstances.monthlyRevenue = new Chart(ctx, {
        type: 'line',
        data: {
            labels: monthlyData.labels,
            datasets: [{
                label: 'Monthly Revenue (₹)',
                data: monthlyData.values,
                borderColor: '#2563eb',
                backgroundColor: 'rgba(37, 99, 235, 0.08)',
                borderWidth: 2.5,
                fill: true,
                tension: 0.35,
                pointRadius: 4,
                pointBackgroundColor: '#2563eb'
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { display: false },
                tooltip: {
                    callbacks: {
                        label: (c) => ` Revenue: ₹${c.parsed.y.toLocaleString()}`
                    }
                }
            },
            scales: {
                y: {
                    ticks: {
                        callback: (val) => `₹${(val / 1000000).toFixed(1)}M`
                    },
                    grid: { color: '#f1f5f9' }
                },
                x: { grid: { display: false } }
            }
        }
    });
}

function renderDemandDistributionChart(demandData) {
    const ctx = document.getElementById("chart-demand-dist");
    if (!ctx) return;
    if (chartInstances.demandDist) chartInstances.demandDist.destroy();

    chartInstances.demandDist = new Chart(ctx, {
        type: 'doughnut',
        data: {
            labels: demandData.labels,
            datasets: [{
                data: demandData.values,
                backgroundColor: ['#10b981', '#f59e0b', '#ef4444'],
                borderWidth: 0
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { position: 'bottom' }
            },
            cutout: '70%'
        }
    });
}

function renderCategorySalesChart(catData) {
    const ctx = document.getElementById("chart-category-sales");
    if (!ctx) return;
    if (chartInstances.catSales) chartInstances.catSales.destroy();

    chartInstances.catSales = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: catData.labels,
            datasets: [{
                label: 'Total Sales (₹)',
                data: catData.values,
                backgroundColor: '#3b82f6',
                borderRadius: 6
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { display: false },
                tooltip: {
                    callbacks: {
                        label: (c) => ` Sales: ₹${c.parsed.y.toLocaleString()}`
                    }
                }
            },
            scales: {
                y: {
                    ticks: {
                        callback: (val) => `₹${(val / 1000000).toFixed(1)}M`
                    },
                    grid: { color: '#f1f5f9' }
                },
                x: { grid: { display: false } }
            }
        }
    });
}

function renderCitySalesChart(cityData) {
    const ctx = document.getElementById("chart-city-sales");
    if (!ctx) return;
    if (chartInstances.citySales) chartInstances.citySales.destroy();

    chartInstances.citySales = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: cityData.labels,
            datasets: [{
                label: 'Revenue by City (₹)',
                data: cityData.values,
                backgroundColor: '#0ea5e9',
                borderRadius: 6
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { display: false },
                tooltip: {
                    callbacks: {
                        label: (c) => ` Revenue: ₹${c.parsed.y.toLocaleString()}`
                    }
                }
            },
            scales: {
                y: {
                    ticks: {
                        callback: (val) => `₹${(val / 1000000).toFixed(1)}M`
                    },
                    grid: { color: '#f1f5f9' }
                },
                x: { grid: { display: false } }
            }
        }
    });
}

function renderInventoryAnalytics(invData) {
    const ctx = document.getElementById("chart-inventory-movement");
    if (ctx && invData) {
        if (chartInstances.inventoryMove) chartInstances.inventoryMove.destroy();

        chartInstances.inventoryMove = new Chart(ctx, {
            type: 'bar',
            data: {
                labels: invData.categories,
                datasets: [
                    {
                        label: 'Inventory Before',
                        data: invData.inventory_before,
                        backgroundColor: '#94a3b8',
                        borderRadius: 4
                    },
                    {
                        label: 'Inventory After',
                        data: invData.inventory_after,
                        backgroundColor: '#3b82f6',
                        borderRadius: 4
                    },
                    {
                        label: 'Units Dispatched',
                        data: invData.quantity_sold,
                        backgroundColor: '#10b981',
                        borderRadius: 4
                    }
                ]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: { legend: { position: 'top' } },
                scales: {
                    y: { grid: { color: '#f1f5f9' } },
                    x: { grid: { display: false } }
                }
            }
        });
    }

    // Populate low stock watchlist
    const tbody = document.getElementById("low-stock-tbody");
    if (tbody && invData?.low_stock_items) {
        tbody.innerHTML = invData.low_stock_items.map(item => `
            <tr>
                <td><strong>${item.Product_Category}</strong></td>
                <td>${item.Fabric}</td>
                <td>${item.Brand}</td>
                <td><span class="tag-badge tag-danger">${item.Inventory_After} units</span></td>
                <td><span class="tag-badge ${item.Demand_Level === 'High' ? 'tag-danger' : 'tag-warning'}">${item.Demand_Level}</span></td>
            </tr>
        `).join("");
    }
}

function renderCustomerAnalytics(custData) {
    // 1. Customer Types (Retail vs Wholesale)
    const ctxType = document.getElementById("chart-customer-types");
    if (ctxType && custData?.customer_types) {
        if (chartInstances.custTypes) chartInstances.custTypes.destroy();
        chartInstances.custTypes = new Chart(ctxType, {
            type: 'pie',
            data: {
                labels: Object.keys(custData.customer_types),
                datasets: [{
                    data: Object.values(custData.customer_types),
                    backgroundColor: ['#2563eb', '#8b5cf6'],
                    borderWidth: 0
                }]
            },
            options: { responsive: true, maintainAspectRatio: false }
        });
    }

    // 2. Repeat Customers
    const ctxRepeat = document.getElementById("chart-repeat-customers");
    if (ctxRepeat && custData?.repeat_vs_new) {
        if (chartInstances.custRepeat) chartInstances.custRepeat.destroy();
        chartInstances.custRepeat = new Chart(ctxRepeat, {
            type: 'doughnut',
            data: {
                labels: ['Repeat Buyer', 'First-time Buyer'],
                datasets: [{
                    data: [custData.repeat_vs_new['Yes'] || 0, custData.repeat_vs_new['No'] || 0],
                    backgroundColor: ['#10b981', '#cbd5e1'],
                    borderWidth: 0
                }]
            },
            options: { responsive: true, maintainAspectRatio: false, cutout: '65%' }
        });
    }

    // 3. Payment Modes
    const ctxPay = document.getElementById("chart-payment-modes");
    if (ctxPay && custData?.payment_modes) {
        if (chartInstances.custPay) chartInstances.custPay.destroy();
        chartInstances.custPay = new Chart(ctxPay, {
            type: 'bar',
            data: {
                labels: Object.keys(custData.payment_modes),
                datasets: [{
                    label: 'Transaction Count',
                    data: Object.values(custData.payment_modes),
                    backgroundColor: ['#0ea5e9', '#f59e0b', '#10b981', '#8b5cf6'],
                    borderRadius: 6
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: { legend: { display: false } },
                scales: {
                    y: { grid: { color: '#f1f5f9' } },
                    x: { grid: { display: false } }
                }
            }
        });
    }
}

function renderReports(data) {
    const listElem = document.getElementById("report-top-categories");
    if (listElem && data.top_categories) {
        listElem.innerHTML = data.top_categories.slice(0, 5).map((cat, idx) => `
            <div class="insight-item">
                <div class="insight-item-title">#${idx + 1} ${cat.category}</div>
                <div class="insight-item-value">₹${cat.sales.toLocaleString()}</div>
            </div>
        `).join("");
    }

    // Fabric sales chart
    const ctxFabric = document.getElementById("chart-fabric-sales");
    if (ctxFabric && data.fabric_sales) {
        if (chartInstances.fabricSales) chartInstances.fabricSales.destroy();
        chartInstances.fabricSales = new Chart(ctxFabric, {
            type: 'bar',
            data: {
                labels: data.fabric_sales.labels,
                datasets: [{
                    label: 'Sales (₹)',
                    data: data.fabric_sales.values,
                    backgroundColor: '#8b5cf6',
                    borderRadius: 6
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                indexAxis: 'y',
                plugins: { legend: { display: false } },
                scales: {
                    x: {
                        ticks: { callback: (v) => `₹${(v/1000000).toFixed(1)}M` },
                        grid: { color: '#f1f5f9' }
                    },
                    y: { grid: { display: false } }
                }
            }
        });
    }
}

/* -------------------------------------------------------------
   4. FORM SUBMISSION & ML PREDICTION HANDLERS
------------------------------------------------------------- */
function initForms() {
    // 1. Sales Prediction Form
    const salesForm = document.getElementById("form-sales-predict");
    salesForm?.addEventListener("submit", async (e) => {
        e.preventDefault();
        const resultBox = document.getElementById("sales-result-box");
        const btn = document.getElementById("btn-run-sales");

        const payload = {
            Customer_Type: document.getElementById("sales-customer-type").value,
            City: document.getElementById("sales-city").value,
            Product_Category: document.getElementById("sales-category").value,
            Fabric: document.getElementById("sales-fabric").value,
            Brand: document.getElementById("sales-brand").value,
            Quantity: parseInt(document.getElementById("sales-quantity").value),
            Unit_Price: parseFloat(document.getElementById("sales-unit-price").value),
            Discount_Percent: parseFloat(document.getElementById("sales-discount").value),
            Cost_Price: parseFloat(document.getElementById("sales-cost-price").value),
            Payment_Mode: document.getElementById("sales-payment").value,
            Festival_Season: document.getElementById("sales-festival").value,
            Marketing_Campaign: document.getElementById("sales-campaign").value,
            Inventory_Before: parseInt(document.getElementById("sales-inventory").value),
            Customer_Rating: parseFloat(document.getElementById("sales-rating").value),
            Repeat_Customer: document.getElementById("sales-repeat").value
        };

        btn.disabled = true;
        btn.innerHTML = `<i class="ph ph-spinner ph-spin"></i> Calculating Prediction...`;

        try {
            const res = await fetch(`${API_BASE_URL}/api/predict/sales`, {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify(payload)
            });
            const data = await res.json();
            if (!res.ok) throw new Error(data.detail || "Prediction request failed");

            resultBox.innerHTML = `
                <div class="active-result-card">
                    <div class="result-badge-header">
                        <span class="ml-confidence-tag"><i class="ph ph-check-circle"></i> Linear Regression Model</span>
                        <span class="tag-badge tag-success">R² = 0.81</span>
                    </div>

                    <div class="primary-result-box">
                        <div class="result-label">Predicted Total Sales</div>
                        <div class="result-number">₹${data.predicted_sales.toLocaleString('en-IN', { minimumFractionDigits: 2 })}</div>
                        <div class="result-subtext">${data.insight}</div>
                    </div>

                    <div class="result-breakdown-list">
                        <div class="breakdown-item">
                            <span>Gross List Value (Qty × Unit Price):</span>
                            <span>₹${data.gross_value.toLocaleString('en-IN', { minimumFractionDigits: 2 })}</span>
                        </div>
                        <div class="breakdown-item">
                            <span>Discount Allowed (${payload.Discount_Percent}%):</span>
                            <span>- ₹${data.discount_amount.toLocaleString('en-IN', { minimumFractionDigits: 2 })}</span>
                        </div>
                        <div class="breakdown-item">
                            <span>Theoretical Base (After Discount):</span>
                            <span>₹${data.expected_base.toLocaleString('en-IN', { minimumFractionDigits: 2 })}</span>
                        </div>
                    </div>

                    <div class="recommendation-box">
                        <strong><i class="ph ph-info"></i> Commercial Guidance:</strong>
                        Expected margin after cost price of ₹${(payload.Quantity * payload.Cost_Price).toLocaleString()} is approx ₹${Math.max(0, data.predicted_sales - (payload.Quantity * payload.Cost_Price)).toLocaleString('en-IN', { minimumFractionDigits: 2 })}.
                    </div>
                </div>
            `;
        } catch (err) {
            resultBox.innerHTML = `
                <div class="active-result-card">
                    <div class="recommendation-box" style="background:#fee2e2; border-color:#fca5a5; color:#991b1b;">
                        <strong><i class="ph ph-warning"></i> Error:</strong>
                        ${err.message}
                    </div>
                </div>
            `;
        } finally {
            btn.disabled = false;
            btn.innerHTML = `<i class="ph ph-lightning"></i> Run Sales Prediction`;
        }
    });

    // 2. Demand Prediction Form
    const demandForm = document.getElementById("form-demand-predict");
    demandForm?.addEventListener("submit", async (e) => {
        e.preventDefault();
        const resultBox = document.getElementById("demand-result-box");
        const btn = document.getElementById("btn-run-demand");

        const payload = {
            Customer_Type: document.getElementById("demand-customer-type").value,
            City: document.getElementById("demand-city").value,
            Product_Category: document.getElementById("demand-category").value,
            Fabric: document.getElementById("demand-fabric").value,
            Brand: document.getElementById("demand-brand").value,
            Quantity: parseInt(document.getElementById("demand-quantity").value),
            Unit_Price: parseFloat(document.getElementById("demand-unit-price").value),
            Discount_Percent: parseFloat(document.getElementById("demand-discount").value),
            Cost_Price: parseFloat(document.getElementById("demand-cost-price").value),
            Payment_Mode: document.getElementById("demand-payment").value,
            Festival_Season: document.getElementById("demand-festival").value,
            Marketing_Campaign: document.getElementById("demand-campaign").value,
            Inventory_Before: parseInt(document.getElementById("demand-inventory").value),
            Customer_Rating: parseFloat(document.getElementById("demand-rating").value),
            Repeat_Customer: document.getElementById("demand-repeat").value
        };

        btn.disabled = true;
        btn.innerHTML = `<i class="ph ph-spinner ph-spin"></i> Classifying Demand...`;

        try {
            const res = await fetch(`${API_BASE_URL}/api/predict/demand`, {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify(payload)
            });
            const data = await res.json();
            if (!res.ok) throw new Error(data.detail || "Demand prediction failed");

            const levelClass = data.demand_level.toLowerCase();

            resultBox.innerHTML = `
                <div class="active-result-card">
                    <div class="result-badge-header">
                        <span class="ml-confidence-tag"><i class="ph ph-tree-structure"></i> Random Forest (100 Trees)</span>
                        <span class="tag-badge tag-success">100% Accuracy</span>
                    </div>

                    <div class="primary-result-box">
                        <div class="result-label">Predicted Demand Level</div>
                        <div class="result-number badge-${levelClass}">${data.demand_level.toUpperCase()} DEMAND</div>
                        <div class="result-subtext">${payload.Fabric} ${payload.Product_Category} in ${payload.City}</div>
                    </div>

                    <div class="recommendation-box" style="margin-bottom: 16px;">
                        <strong><i class="ph ph-lightbulb"></i> Recommended Action:</strong>
                        ${data.recommendation}
                    </div>

                    <div class="result-breakdown-list">
                        <div class="breakdown-item">
                            <span>Festival Period Active:</span>
                            <span>${data.festival_boost ? 'Yes (+Surge Expected)' : 'No'}</span>
                        </div>
                        <div class="breakdown-item">
                            <span>Marketing Campaign Active:</span>
                            <span>${data.campaign_active ? 'Yes (Higher Inbound)' : 'No'}</span>
                        </div>
                    </div>
                </div>
            `;
        } catch (err) {
            resultBox.innerHTML = `
                <div class="active-result-card">
                    <div class="recommendation-box" style="background:#fee2e2; border-color:#fca5a5; color:#991b1b;">
                        <strong><i class="ph ph-warning"></i> Error:</strong>
                        ${err.message}
                    </div>
                </div>
            `;
        } finally {
            btn.disabled = false;
            btn.innerHTML = `<i class="ph ph-sparkle"></i> Predict Demand`;
        }
    });

    // 3. Customer Segmentation Form
    const segForm = document.getElementById("form-segmentation");
    segForm?.addEventListener("submit", async (e) => {
        e.preventDefault();
        const resultBox = document.getElementById("segment-result-box");
        const btn = document.getElementById("btn-run-segmentation");

        const payload = {
            quantity: parseFloat(document.getElementById("seg-quantity").value),
            total_sales: parseFloat(document.getElementById("seg-sales").value)
        };

        btn.disabled = true;
        btn.innerHTML = `<i class="ph ph-spinner ph-spin"></i> Clustering Customer...`;

        try {
            const res = await fetch(`${API_BASE_URL}/api/predict/segmentation`, {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify(payload)
            });
            const data = await res.json();
            if (!res.ok) throw new Error(data.detail || "Segmentation failed");

            const segClass = data.segment.toLowerCase();

            resultBox.innerHTML = `
                <div class="active-result-card">
                    <div class="result-badge-header">
                        <span class="ml-confidence-tag"><i class="ph ph-circles-three-plus"></i> K-Means (k=3)</span>
                        <span class="tag-badge tag-success">Cluster ID #${data.cluster}</span>
                    </div>

                    <div class="primary-result-box">
                        <div class="result-label">Assigned Customer Segment</div>
                        <div class="result-number badge-${segClass}">${data.segment.toUpperCase()}</div>
                        <div class="result-subtext">${payload.quantity} Units • ₹${payload.total_sales.toLocaleString()} Total Sales</div>
                    </div>

                    <div class="recommendation-box" style="margin-bottom: 16px;">
                        <strong><i class="ph ph-gift"></i> Targeted Strategy:</strong>
                        ${data.recommendation}
                    </div>

                    <div class="result-breakdown-list">
                        <div class="breakdown-item">
                            <span>Segment Characteristics:</span>
                            <span>${getSegmentDescription(data.segment)}</span>
                        </div>
                    </div>
                </div>
            `;
        } catch (err) {
            resultBox.innerHTML = `
                <div class="active-result-card">
                    <div class="recommendation-box" style="background:#fee2e2; border-color:#fca5a5; color:#991b1b;">
                        <strong><i class="ph ph-warning"></i> Error:</strong>
                        ${err.message}
                    </div>
                </div>
            `;
        } finally {
            btn.disabled = false;
            btn.innerHTML = `<i class="ph ph-fingerprint"></i> Assign Segment`;
        }
    });
}

function setSegmentationPreset(qty, sales) {
    document.getElementById("seg-quantity").value = qty;
    document.getElementById("seg-sales").value = sales;
}

function getSegmentDescription(segment) {
    switch (segment) {
        case "Premium": return "High volume, high order value wholesale & elite retail clients.";
        case "Regular": return "Medium basket size with steady recurring transactions.";
        case "Budget": return "Price-sensitive buyers with low unit volume transactions.";
        default: return "Standard commercial tier.";
    }
}

function formatNumber(num) {
    if (num >= 10000000) {
        return (num / 10000000).toFixed(2) + " Cr";
    } else if (num >= 100000) {
        return (num / 100000).toFixed(2) + " L";
    }
    return num.toLocaleString('en-IN', { maximumFractionDigits: 2 });
}
