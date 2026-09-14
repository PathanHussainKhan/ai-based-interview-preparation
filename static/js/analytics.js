/**
 * Performance Analytics & Chart.js Visualizations
 */

document.addEventListener('DOMContentLoaded', () => {
    // 1. Dashboard Charts
    const perfChartCanvas = document.getElementById('perfTrendChart');
    const radarChartCanvas = document.getElementById('skillsRadarChart');

    if (perfChartCanvas || radarChartCanvas) {
        fetch('/api/user/analytics')
            .then(res => res.json())
            .then(data => {
                // Line Chart: Performance Trend
                if (perfChartCanvas && data.labels.length > 0) {
                    new Chart(perfChartCanvas, {
                        type: 'line',
                        data: {
                            labels: data.labels,
                            datasets: [{
                                label: 'Overall Score',
                                data: data.scores_over_time,
                                borderColor: '#6366f1',
                                backgroundColor: 'rgba(99, 102, 241, 0.15)',
                                fill: true,
                                tension: 0.35,
                                pointBackgroundColor: '#06b6d4',
                                pointRadius: 5
                            }]
                        },
                        options: {
                            responsive: true,
                            plugins: {
                                legend: { display: false }
                            },
                            scales: {
                                y: {
                                    min: 0,
                                    max: 100,
                                    grid: { color: 'rgba(255, 255, 255, 0.08)' },
                                    ticks: { color: '#94a3b8' }
                                },
                                x: {
                                    grid: { color: 'rgba(255, 255, 255, 0.08)' },
                                    ticks: { color: '#94a3b8' }
                                }
                            }
                        }
                    });
                }

                // Radar Chart: Skill Breakdown
                if (radarChartCanvas) {
                    new Chart(radarChartCanvas, {
                        type: 'radar',
                        data: {
                            labels: ['Technical Accuracy', 'Communication', 'Problem Solving'],
                            datasets: [{
                                label: 'Skill Rating',
                                data: [data.avg_tech, data.avg_comm, data.avg_ps],
                                backgroundColor: 'rgba(6, 182, 212, 0.25)',
                                borderColor: '#06b6d4',
                                pointBackgroundColor: '#6366f1',
                                pointBorderColor: '#fff',
                                pointHoverBackgroundColor: '#fff',
                                pointHoverBorderColor: '#06b6d4'
                            }]
                        },
                        options: {
                            responsive: true,
                            scales: {
                                r: {
                                    angleLines: { color: 'rgba(255, 255, 255, 0.1)' },
                                    grid: { color: 'rgba(255, 255, 255, 0.1)' },
                                    pointLabels: { color: '#f8fafc', font: { size: 12 } },
                                    ticks: { color: '#94a3b8', backdropColor: 'transparent', min: 0, max: 100 }
                                }
                            },
                            plugins: {
                                legend: { display: false }
                            }
                        }
                    });
                }
            })
            .catch(err => console.error("Error loading analytics:", err));
    }
});
