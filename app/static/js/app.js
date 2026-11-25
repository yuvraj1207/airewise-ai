// Front-end behaviour for AirWise AI.
document.addEventListener("DOMContentLoaded", function () {
    drawHistoryChart();
});

// Draws the 24-hour line chart, if this page has one and Chart.js has loaded.
function drawHistoryChart() {
    const canvas = document.getElementById("historyChart");
    const dataScript = document.getElementById("chart-data");
    if (!canvas || !dataScript || typeof Chart === "undefined") {
        return;
    }

    const chartData = JSON.parse(dataScript.textContent);
    const colours = ["#1f7a5c", "#d9822b", "#3b6ea5"];

    new Chart(canvas, {
        type: "line",
        data: {
            labels: chartData.labels,
            datasets: chartData.datasets.map(function (dataset, index) {
                return {
                    label: dataset.label,
                    data: dataset.data,
                    borderColor: colours[index % colours.length],
                    backgroundColor: colours[index % colours.length],
                    tension: 0.25,
                };
            }),
        },
        options: {
            responsive: true,
            plugins: { legend: { position: "bottom" } },
            scales: {
                y: { beginAtZero: true, title: { display: true, text: "µg/m³" } },
            },
        },
    });
}