/* global Chart */
(function () {
  const config = window.dashboardConfig || {};

  const monthlyCtx = document.getElementById('monthlyRefundChart');
  if (monthlyCtx) {
    const labels = (config.monthlyRefunds || []).map(item => item.label);
    const dataset = (config.monthlyRefunds || []).map(item => item.value);
    new Chart(monthlyCtx, {
      type: 'bar',
      data: {
        labels,
        datasets: [
          {
            label: 'Refund Cases',
            data: dataset,
            backgroundColor: '#2563eb',
            borderRadius: 8,
            maxBarThickness: 32
          }
        ]
      },
      options: {
        responsive: true,
        plugins: {
          legend: { display: false }
        },
        scales: {
          x: {
            grid: { display: false }
          },
          y: {
            beginAtZero: true,
            grid: {
              color: 'rgba(100,116,139,0.15)'
            }
          }
        }
      }
    });
  }

  const stampCtx = document.getElementById('stampTypeChart');
  if (stampCtx) {
    const labels = (config.stampTypeBreakdown || []).map(item => item.label);
    const dataset = (config.stampTypeBreakdown || []).map(item => item.value);
    new Chart(stampCtx, {
      type: 'pie',
      data: {
        labels,
        datasets: [
          {
            data: dataset,
            backgroundColor: ['#2563eb', '#10b981', '#f97316', '#6366f1']
          }
        ]
      },
      options: {
        plugins: {
          legend: {
            position: 'bottom',
            labels: {
              boxWidth: 14,
              color: '#475569'
            }
          }
        }
      }
    });
  }

  const yearlyCtx = document.getElementById('yearlyTrendChart');
  if (yearlyCtx) {
    const labels = (config.yearlyTrend || []).map(item => item.label);
    const dataset = (config.yearlyTrend || []).map(item => item.value);
    new Chart(yearlyCtx, {
      type: 'line',
      data: {
        labels,
        datasets: [
          {
            label: 'Refund Volume',
            data: dataset,
            borderColor: '#0ea5e9',
            backgroundColor: 'rgba(14,165,233,0.15)',
            fill: true,
            tension: 0.35,
            pointRadius: 4,
            pointBackgroundColor: '#0ea5e9'
          }
        ]
      },
      options: {
        plugins: { legend: { display: false } },
        scales: {
          x: {
            grid: { display: false }
          },
          y: {
            beginAtZero: true,
            grid: {
              color: 'rgba(100,116,139,0.15)'
            }
          }
        }
      }
    });
  }
})();
