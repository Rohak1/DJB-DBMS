/* consumers.js - consumer management page */

let editingId = null;   // null means "adding a new consumer"

// ---------- Load and show the table ----------
async function loadConsumers() {
    const query = buildQuery({
        search: document.getElementById("search").value.trim(),
        locality: document.getElementById("fLocality").value,
        status: document.getElementById("fStatus").value,
        type: document.getElementById("fType").value
    });
    try {
        const rows = await api("/api/consumers" + query);
        drawTable(rows);
    } catch (err) {
        toast(err.message, "error");
    }
}

function drawTable(rows) {
    const body = document.getElementById("tableBody");
    document.getElementById("count").textContent = rows.length + (rows.length === 1 ? " consumer" : " consumers");
    if (rows.length === 0) {
        body.innerHTML = '<tr><td class="empty" colspan="9">No consumers match your search. Clear the filters or add a new consumer.</td></tr>';
        return;
    }
    body.innerHTML = rows.map(function (c) {
        return '<tr>' +
            '<td>' + c.consumer_id + '</td>' +
            '<td><button class="link-btn" data-view="' + c.consumer_id + '">' + escapeHtml(c.full_name) + '</button><small>' + escapeHtml(c.address) + '</small></td>' +
            '<td>' + escapeHtml(c.locality) + '</td>' +
            '<td>' + escapeHtml(c.contact_number) + '<small>' + escapeHtml(c.email || "") + '</small></td>' +
            '<td>' + escapeHtml(c.connection_type) + '</td>' +
            '<td>' + escapeHtml(c.meter_number || "-") + '</td>' +
            '<td>' + formatDate(c.connection_date) + '</td>' +
            '<td>' + badge(c.connection_status) + '</td>' +
            '<td class="actions">' +
                '<button class="btn btn-sm" data-edit="' + c.consumer_id + '">Edit</button>' +
                '<button class="btn btn-sm btn-ghost-danger" data-delete="' + c.consumer_id + '" data-name="' + escapeHtml(c.full_name) + '">Delete</button>' +
            '</td></tr>';
    }).join("");
}

async function loadLocalities() {
    const list = await api("/api/localities");
    const select = document.getElementById("fLocality");
    const keep = select.value;
    select.innerHTML = '<option value="">All localities</option>' +
        list.map(l => '<option>' + escapeHtml(l) + '</option>').join("");
    select.value = keep;
    document.getElementById("localityList").innerHTML = list.map(l => '<option value="' + escapeHtml(l) + '">').join("");
}

// ---------- Add / edit form ----------
function clearForm() {
    ["fName", "fAddress", "fLoc", "fPhone", "fEmail", "fMeterNo"].forEach(id => document.getElementById(id).value = "");
    document.getElementById("fConnType").selectedIndex = 0;
    document.getElementById("fConnStatus").selectedIndex = 0;
    document.getElementById("fMeterType").selectedIndex = 0;
    document.getElementById("fConnDate").value = new Date().toISOString().slice(0, 10);
    showFormError("consumerError", "");
}

function showMeterFields(show) {
    document.querySelectorAll(".meter-field").forEach(el => el.hidden = !show);
}

function openAddForm() {
    editingId = null;
    clearForm();
    showMeterFields(true);
    document.getElementById("consumerModalTitle").textContent = "Add consumer";
    openModal("consumerModal");
    document.getElementById("fName").focus();
}

async function openEditForm(id) {
    try {
        const c = await api("/api/consumers/" + id);
        editingId = id;
        clearForm();
        showMeterFields(false);
        document.getElementById("fName").value = c.full_name;
        document.getElementById("fAddress").value = c.address;
        document.getElementById("fLoc").value = c.locality;
        document.getElementById("fPhone").value = c.contact_number;
        document.getElementById("fEmail").value = c.email || "";
        document.getElementById("fConnType").value = c.connection_type;
        document.getElementById("fConnDate").value = c.connection_date;
        document.getElementById("fConnStatus").value = c.connection_status;
        document.getElementById("consumerModalTitle").textContent = "Edit consumer " + id;
        openModal("consumerModal");
    } catch (err) {
        toast(err.message, "error");
    }
}

async function saveConsumer() {
    const data = {
        full_name: document.getElementById("fName").value,
        address: document.getElementById("fAddress").value,
        locality: document.getElementById("fLoc").value,
        contact_number: document.getElementById("fPhone").value,
        email: document.getElementById("fEmail").value,
        connection_type: document.getElementById("fConnType").value,
        connection_date: document.getElementById("fConnDate").value,
        connection_status: document.getElementById("fConnStatus").value,
        meter_number: document.getElementById("fMeterNo").value,
        meter_type: document.getElementById("fMeterType").value
    };
    const button = document.getElementById("saveBtn");
    button.disabled = true;
    try {
        let result;
        if (editingId === null) {
            result = await api("/api/consumers", "POST", data);
        } else {
            result = await api("/api/consumers/" + editingId, "PUT", data);
        }
        closeModal("consumerModal");
        toast(result.message);
        loadConsumers();
        loadLocalities();
    } catch (err) {
        showFormError("consumerError", err.message);
    } finally {
        button.disabled = false;
    }
}

// ---------- View details ----------
async function viewConsumer(id) {
    try {
        const c = await api("/api/consumers/" + id);
        document.getElementById("detailTitle").textContent = c.full_name + " (ID " + c.consumer_id + ")";

        let html = '<dl class="detail-grid">' +
            '<div><dt>Address</dt><dd>' + escapeHtml(c.address) + ', ' + escapeHtml(c.locality) + '</dd></div>' +
            '<div><dt>Contact</dt><dd>' + escapeHtml(c.contact_number) + (c.email ? ' &middot; ' + escapeHtml(c.email) : '') + '</dd></div>' +
            '<div><dt>Connection type</dt><dd>' + escapeHtml(c.connection_type) + '</dd></div>' +
            '<div><dt>Connected on</dt><dd>' + formatDate(c.connection_date) + '</dd></div>' +
            '<div><dt>Status</dt><dd>' + badge(c.connection_status) + '</dd></div>' +
            '<div><dt>Meter</dt><dd>' + (c.connections.length ? c.connections.map(w => escapeHtml(w.meter_number) + ' (' + escapeHtml(w.meter_type) + ')').join(", ") : "-") + '</dd></div>' +
            '</dl>';

        html += '<h3 class="detail-title">Bills</h3>';
        if (c.bills.length === 0) {
            html += '<p class="empty">No bills generated yet.</p>';
        } else {
            html += '<div class="mini-table"><table><thead><tr><th>Bill</th><th>Month</th><th>Usage (kL)</th><th class="num">Amount</th><th>Due</th><th>Status</th></tr></thead><tbody>' +
                c.bills.map(b => '<tr><td>' + b.bill_id + '</td><td>' + formatMonth(b.billing_month) + '</td><td>' + b.water_consumption +
                    '</td><td class="num">' + formatMoney(b.amount_due) + '</td><td>' + formatDate(b.due_date) + '</td><td>' + badge(b.payment_status) + '</td></tr>').join("") +
                '</tbody></table></div>';
        }

        html += '<h3 class="detail-title">Complaints</h3>';
        if (c.complaints.length === 0) {
            html += '<p class="empty">No complaints registered.</p>';
        } else {
            html += '<div class="mini-table"><table><thead><tr><th>ID</th><th>Category</th><th>Date</th><th>Status</th></tr></thead><tbody>' +
                c.complaints.map(m => '<tr><td>' + m.complaint_id + '</td><td>' + escapeHtml(m.complaint_category) + '</td><td>' +
                    formatDate(m.complaint_date) + '</td><td>' + badge(m.complaint_status) + '</td></tr>').join("") +
                '</tbody></table></div>';
        }
        document.getElementById("detailBody").innerHTML = html;
        openModal("detailModal");
    } catch (err) {
        toast(err.message, "error");
    }
}

// ---------- Delete ----------
async function deleteConsumer(id, name) {
    const ok = await confirmDelete("Delete " + name + " (ID " + id + ")? Their meter, bills, payments and complaints will also be deleted. This cannot be undone.");
    if (!ok) return;
    try {
        const result = await api("/api/consumers/" + id, "DELETE");
        toast(result.message);
        loadConsumers();
        loadLocalities();
    } catch (err) {
        toast(err.message, "error");
    }
}

// ---------- Events ----------
document.getElementById("tableBody").addEventListener("click", function (e) {
    const view = e.target.closest("[data-view]");
    const edit = e.target.closest("[data-edit]");
    const del = e.target.closest("[data-delete]");
    if (view) viewConsumer(view.dataset.view);
    if (edit) openEditForm(edit.dataset.edit);
    if (del) deleteConsumer(del.dataset.delete, del.dataset.name);
});

document.getElementById("addBtn").addEventListener("click", openAddForm);
document.getElementById("saveBtn").addEventListener("click", saveConsumer);
document.getElementById("search").addEventListener("input", debounce(loadConsumers, 250));
["fLocality", "fStatus", "fType"].forEach(id => document.getElementById(id).addEventListener("change", loadConsumers));
document.getElementById("clearBtn").addEventListener("click", function () {
    document.getElementById("search").value = "";
    ["fLocality", "fStatus", "fType"].forEach(id => document.getElementById(id).value = "");
    loadConsumers();
});

loadLocalities().then(loadConsumers).catch(err => toast(err.message, "error"));
