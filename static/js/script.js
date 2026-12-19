// Shared browser behavior for the Delhi Jal Board management pages.

// Ask for confirmation before submitting destructive forms marked in the templates.
document.querySelectorAll('form[data-confirm]').forEach(function (form) {
  form.addEventListener('submit', function (event) {
    if (!confirm(form.dataset.confirm)) event.preventDefault();
  });
});

// The dashboard embeds chart data as JSON; other pages simply skip this section.
(function renderDashboardCharts() {
  const dataElement = document.getElementById('dashboard-data');
  if (!dataElement || typeof Chart === 'undefined') return;

  const data = JSON.parse(dataElement.textContent);
  const palette = ['#2376C8', '#F2B84B', '#E36B63'];

  // Build a compact legend from the same values used by each doughnut chart.
  function renderLegend(targetId, items, colors) {
    const target = document.getElementById(targetId);
    if (!target) return;
    target.innerHTML = items.map(function (item, index) {
      return '<span class="chart-key"><i style="background:' + colors[index] + '"></i>' +
        item.label + ' <strong>' + item.total + '</strong></span>';
    }).join('');
  }

  // Shared doughnut settings keep the two status charts visually consistent.
  function makeDoughnut(canvasId, items, colors, legendId) {
    const canvas = document.getElementById(canvasId);
    if (!canvas) return;
    new Chart(canvas, {
      type: 'doughnut',
      data: { labels: items.map(item => item.label), datasets: [{
        data: items.map(item => item.total), backgroundColor: colors,
        borderWidth: 0, hoverOffset: 5
      }] },
      options: { responsive: true, maintainAspectRatio: false, cutout: '70%',
        plugins: { legend: { display: false }, tooltip: {
          callbacks: { label: context => ' ' + context.label + ': ' + context.parsed }
        } } }
    });
    renderLegend(legendId, items, colors);
  }

  // Compare billed and collected amounts across the six-month reporting window.
  const monthlyCanvas = document.getElementById('monthlyChart');
  if (monthlyCanvas) {
    new Chart(monthlyCanvas, {
      type: 'bar',
      data: { labels: data.monthLabels, datasets: [
        { label: 'Billed', data: data.monthlyBilled, backgroundColor: '#B7D4F3', borderRadius: 5, maxBarThickness: 25 },
        { label: 'Collected', data: data.monthlyCollected, backgroundColor: '#2376C8', borderRadius: 5, maxBarThickness: 25 }
      ] },
      options: { responsive: true, maintainAspectRatio: false,
        interaction: { mode: 'index', intersect: false },
        plugins: { legend: { position: 'bottom', labels: { usePointStyle: true, boxWidth: 7, padding: 18 } },
          tooltip: { callbacks: { label: context => ' ' + context.dataset.label + ': ₹' + Number(context.parsed.y).toLocaleString('en-IN') } } },
        scales: { x: { grid: { display: false }, border: { display: false } },
          y: { beginAtZero: true, grid: { color: '#EDF1F6' }, border: { display: false },
            ticks: { callback: value => '₹' + Number(value).toLocaleString('en-IN') } } }
      }
    });
  }

  makeDoughnut('billStatusChart', data.billStatus, palette, 'billStatusLegend');
  makeDoughnut('complaintStatusChart', data.complaintStatus, ['#E36B63', '#F2B84B', '#2E9B72'], 'complaintStatusLegend');
})();
