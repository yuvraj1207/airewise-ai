// Front-end behaviour for AirWise AI.
const SERIES_COLOURS = ["#4C4541", "#AEAC78", "#F2C46A"];

document.addEventListener("DOMContentLoaded", function () {
    setupNavToggle();
    drawHistoryChart();
    drawForecastChart();
    drawSevenDayHistoryChart();
});

function setupNavToggle() {
    const toggle = document.getElementById("navToggle");
    const menu = document.getElementById("navMenu");
    if (!toggle || !menu) {
        return;
    }
    toggle.addEventListener("click", function () {
        menu.classList.toggle("open");
    });
}

// Read the JSON data that the server placed in a <script> tag, if it exists.
function readJsonScript(id) {
    const element = document.getElementById(id);
    return element ? JSON.parse(element.textContent) : null;
}

// Draws the 24-hour pollutant chart, if this page has one.
function drawHistoryChart() {
    const canvas = document.getElementById("historyChart");
    const chartData = readJsonScript("chart-data");
    if (!canvas || !chartData || typeof Chart === "undefined") {
        return;
    }

    new Chart(canvas, {
        type: "line",
        data: {
            labels: chartData.labels,
            datasets: chartData.datasets.map(function (dataset, index) {
                const colour = SERIES_COLOURS[index % SERIES_COLOURS.length];
                return {
                    label: dataset.label,
                    data: dataset.data,
                    borderColor: colour,
                    backgroundColor: colour,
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

// Draws the 72-hour AQI forecast, if this page has one.
function drawForecastChart() {
    const canvas = document.getElementById("forecastChart");
    const forecast = readJsonScript("forecast-data");
    if (!canvas || !forecast || typeof Chart === "undefined") {
        return;
    }

    new Chart(canvas, {
        type: "line",
        data: {
            labels: forecast.labels,
            datasets: [
                {
                    label: "AQI",
                    data: forecast.aqi,
                    borderColor: SERIES_COLOURS[0],
                    backgroundColor: SERIES_COLOURS[2],
                    tension: 0.25,
                },
            ],
        },
        options: {
            responsive: true,
            plugins: { legend: { display: false } },
            scales: {
                y: { beginAtZero: true, title: { display: true, text: "AQI" } },
            },
        },
    });
}

// Draws the 7-day daily average AQI history chart, if this page has one.
function drawSevenDayHistoryChart() {
    const canvas = document.getElementById("sevenDayHistoryChart");
    const historyData = readJsonScript("seven-day-history-data");
    if (!canvas || !historyData || typeof Chart === "undefined") {
        return;
    }

    new Chart(canvas, {
        type: "line",
        data: {
            labels: historyData.labels,
            datasets: [
                {
                    label: "Daily Average AQI",
                    data: historyData.aqi,
                    borderColor: "#4C4541",
                    backgroundColor: "rgba(242, 196, 106, 0.35)",
                    fill: true,
                    tension: 0.25,
                },
            ],
        },
        options: {
            responsive: true,
            plugins: { legend: { position: "bottom" } },
            scales: {
                y: { beginAtZero: true, suggestedMax: 300, title: { display: true, text: "Indian AQI (CPCB)" } },
            },
        },
    });
}
