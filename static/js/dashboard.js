/* dashboard.js - loads the numbers and charts on the dashboard */

async function loadDashboard() {
    try {
        const d = await api("/api/dashboard");

        document.getElementById("statConsumers").textContent = d.total_consumers;
        document.getElementById("statConnections").textContent = d.active_connections;
        document.getElementById("statPending").textContent = d.pending_bills;
        document.getElementById("statOutstanding").textContent = formatMoney(d.outstanding_amount);
        document.getElementById("statComplaints").textContent = d.open_complaints;

        drawLocalityChart(d.by_locality);
        drawMonthChart(d.by_month);
        drawComplaints(d.recent_complaints);
    } catch (err) {
        toast(err.message, "error");
    }
}

function drawLocalityChart(rows) {
    const box = document.getElementById("localityChart");
    if (rows.length === 0) { box.innerHTML = '<p class="empty">No consumers yet.</p>'; return; }
    const max = Math.max(...rows.map(r => r.total));
    box.innerHTML = rows.map(function (r) {
        const width = (r.total / max) * 100;
        return '<div class="bar-row"><span>' + escapeHtml(r.locality) + '</span>' +
               '<div class="bar-track"><div class="bar-fill" style="width:' + width + '%"></div></div>' +
               '<span class="bar-num">' + r.total + '</span></div>';
    }).join("");
}

function drawMonthChart(rows) {
    const box = document.getElementById("monthChart");
    if (rows.length === 0) { box.innerHTML = '<p class="empty" style="width:100%">No bills yet.</p>'; return; }
    const max = Math.max(...rows.map(r => r.billed));
    box.innerHTML = rows.map(function (r) {
        const billedH = (r.billed / max) * 100;
        const collectedH = (r.collected / max) * 100;
        return '<div class="month-col"><div class="month-bars">' +
               '<div class="month-bar billed" style="height:' + billedH + '%" title="Billed ' + formatMoney(r.billed) + '"></div>' +
               '<div class="month-bar collected" style="height:' + collectedH + '%" title="Collected ' + formatMoney(r.collected) + '"></div>' +
               '</div><div class="month-label">' + formatMonth(r.billing_month) + '</div></div>';
    }).join("");
}

function drawComplaints(rows) {
    const box = document.getElementById("recentComplaints");
    if (rows.length === 0) { box.innerHTML = '<p class="empty">All complaints are resolved.</p>'; return; }
    box.innerHTML = rows.map(function (c) {
        return '<div class="list-item"><div><strong>#' + c.complaint_id + ' ' + escapeHtml(c.complaint_category) + '</strong>' +
               '<small>' + escapeHtml(c.full_name) + ', ' + escapeHtml(c.locality) + ' &middot; ' + formatDate(c.complaint_date) + '</small></div>' +
               badge(c.complaint_status) + '</div>';
    }).join("");
}

loadDashboard();
