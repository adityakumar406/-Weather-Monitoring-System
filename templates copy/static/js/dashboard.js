let tempChart;

document.addEventListener('DOMContentLoaded', function() {
    loadDashboardData();
    
    // Refresh every 30 seconds
    setInterval(loadDashboardData, 30000);
});

function loadDashboardData() {
    fetch('/api/history')
        .then(response => response.json())
        .then(data => {
            updateStats(data);
            updateRecentUpdates(data);
            updateTemperatureChart(data);
        });
}

function updateStats(data) {
    document.getElementById('totalUpdates').textContent = data.length;
    document.getElementById('uniqueCities').textContent = new Set(data.map(d => d.city)).size;
    
    if (data.length > 0) {
        const lastUpdate = new Date(data[data.length - 1].timestamp).toLocaleString();
        document.getElementById('lastUpdate').textContent = lastUpdate;
    }
}

function updateRecentUpdates(data) {
    const recentDiv = document.getElementById('recentUpdates');
    const recent = data.slice(-5);
    recentDiv.innerHTML = recent.map(entry => `
        <div class="d-flex justify-content-between align-items-center py-2 border-bottom">
            <span>${entry.city}</span>
            <small class="text-muted">${new Date(entry.timestamp).toLocaleString()}</small>
        </div>
    `).join('');
}

function updateTemperatureChart(data) {
    const ctx = document.getElementById('tempChart').getContext('2d');
    const labels = data.slice(-24).map(d => new Date(d.timestamp).toLocaleTimeString());
    const temps = data.slice(-24)
        .map(d => {
            try {
                return Math.round(d.data.current.main.temp);
            } catch {
                return null;
            }
        })
        .filter(t => t !== null);

    if (tempChart) {
        tempChart.destroy();
    }

    tempChart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: labels.slice(-temps.length),
            datasets: [{
                label: 'Temperature (°C)',
                data: temps,
                borderColor: 'rgb(54, 162, 235)',
                backgroundColor: 'rgba(54, 162, 235, 0.1)',
                tension: 0.4,
                fill: true
            }]
        },
        options: {
            responsive: true,
            scales: {
                y: {
                    beginAtZero: false
                }
            }
        }
    });
}