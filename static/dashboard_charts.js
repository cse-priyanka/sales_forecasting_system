const dataScript = document.getElementById("dashboard-data");
const futureScript = document.getElementById("future-data");

const data = JSON.parse(dataScript?.textContent || "{}");
const future = JSON.parse(futureScript?.textContent || "[]");

// ================= TREND CHART =================
if (data.trend_values && data.trend_values.length > 0) {

    const labels = [
        ...data.trend_labels,
        ...Array(future.length).fill("").map((_, i) => "F" + (i + 1))
    ];

    const actualData = [
        ...data.trend_values,
        ...Array(future.length).fill(null)
    ];

    const futureData = [
        ...Array(data.trend_values.length).fill(null),
        ...future
    ];

    new Chart(document.getElementById("trendChart"), {
        type: "line",
        data: {
            labels: labels,
            datasets: [
                {
                    label: "Actual Sales",
                    data: actualData,
                    borderColor: "blue"
                },
                {
                    label: "Future Forecast",
                    data: futureData,
                    borderColor: "orange",
                    borderDash: [5, 5]
                }
            ]
        }
    });
}

// ================= PIE CHART =================
if (data.store_values && data.store_values.length > 0 && document.getElementById("pieChart")) {

    new Chart(document.getElementById("pieChart"), {
        type: "doughnut",
        data: {
            labels: data.store_labels,
            datasets: [{
                data: data.store_values
            }]
        }
    });
}