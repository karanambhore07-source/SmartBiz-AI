const ctx = document.getElementById("revenueChart");

if (ctx && typeof Chart !== "undefined") {
    fetch("/api/monthly-revenue")
        .then(response => {
            if (!response.ok) {
                throw new Error("Failed to fetch revenue data");
            }
            return response.json();
        })
        .then(data => {
            if (!Array.isArray(data)) {
                throw new Error(data.error || "Invalid revenue data");
            }

            const labels = data.map(item => item.sales_month);
            const revenue = data.map(item => Number(item.monthly_revenue) || 0);

            new Chart(ctx, {
                type: "line",
                data: {
                    labels,
                    datasets: [{
                        label: "Monthly Revenue (₹)",
                        data: revenue,
                        borderWidth: 3,
                        tension: 0.3,
                        fill: false
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: {
                        legend: {
                            display: true
                        }
                    },
                    scales: {
                        y: {
                            beginAtZero: true
                        }
                    }
                }
            });
        })
        .catch(error => {
            console.error("Revenue Chart Error:", error);
        });
}









    // Load Dynamic KPI Data
fetch("/api/kpis")
    .then(response => {
        if (!response.ok) {
            throw new Error("Failed to fetch KPI data");
        }
        return response.json();
    })
    .then(data => {
        if (!data.error) {
            const totalRevenue = document.getElementById("totalRevenue");
            const totalCustomers = document.getElementById("totalCustomers");
            const totalTransactions = document.getElementById("totalTransactions");

            if (totalRevenue) {
                totalRevenue.textContent =
                    "₹" + (Number(data.total_revenue) || 0).toLocaleString("en-IN");
            }
            if (totalCustomers) {
                totalCustomers.textContent =
                    (Number(data.total_customers) || 0).toLocaleString("en-IN");
            }
            if (totalTransactions) {
                totalTransactions.textContent =
                    (Number(data.total_transactions) || 0).toLocaleString("en-IN");
            }
        }
    })
    .catch(error => {
        console.error("KPI Error:", error);
    });

const predictionButton = document.getElementById("predictionButton");
const predictionResult = document.getElementById("predictionResult");

if (predictionButton && predictionResult) {
    predictionButton.addEventListener("click", function () {
        predictionButton.disabled = true;
        predictionResult.textContent = "Generating prediction...";

        fetch("/api/prediction")
            .then(response => {
                if (!response.ok) {
                    throw new Error("Prediction request failed");
                }
                return response.json();
            })
            .then(data => {
                if (data.status !== "success") {
                    throw new Error(data.message || "Prediction unavailable");
                }

                predictionResult.textContent =
                    "₹" + Number(data.predicted_next_month_revenue).toLocaleString("en-IN");
            })
            .catch(error => {
                predictionResult.textContent = error.message;
            })
            .finally(() => {
                predictionButton.disabled = false;
            });
    });
}