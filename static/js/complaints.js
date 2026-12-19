/* complaints.js - complaint management page */

let complaintList = [];     // the rows currently shown (used by the update form)
let updatingId = null;

async function loadComplaints() {
    const query = buildQuery({
        search: document.getElementById("search").value.trim(),
        status: document.getElementById("fStatus").value,
        category: document.getElementById("fCategory").value
    });
    try {
        complaintList = await api("/api/complaints" + query);
        drawTable(complaintList);
    } catch (err) {
        toast(err.message, "error");
    }
}

function drawTable(rows) {
    const body = document.getElementById("tableBody");
    document.getElementById("count").textContent = rows.length + (rows.length === 1 ? " complaint" : " complaints");
    if (rows.length === 0) {
        body.innerHTML = '<tr><td class="empty" colspan="8">No complaints found.</td></tr>';
        return;
    }
    body.innerHTML = rows.map(function (c) {
        const resolution = c.complaint_status === "Resolved"
            ? escapeHtml(c.resolution_details) + '<small>Resolved on ' + formatDate(c.resolution_date) + '</small>'
            : "-";
        return '<tr>' +
            '<td>' + c.complaint_id + '</td>' +
            '<td>' + escapeHtml(c.full_name) + '<small>ID ' + c.consumer_id + ' &middot; ' + escapeHtml(c.locality) + '</small></td>' +
            '<td>' + escapeHtml(c.complaint_category) + '</td>' +
            '<td style="min-width:220px">' + escapeHtml(c.complaint_description) + '</td>' +
            '<td>' + formatDate(c.complaint_date) + '</td>' +
            '<td>' + badge(c.complaint_status) + '</td>' +
            '<td style="min-width:200px">' + resolution + '</td>' +
            '<td class="actions">' +
                '<button class="btn btn-sm" data-update="' + c.complaint_id + '">Update</button>' +
                '<button class="btn btn-sm btn-ghost-danger" data-delete="' + c.complaint_id + '">Delete</button></td>' +
            '</tr>';
    }).join("");
}

// ---------- Register ----------
function openAddForm() {
    document.getElementById("cConsumer").value = "";
    document.getElementById("cCategory").selectedIndex = 0;
    document.getElementById("cDesc").value = "";
    showFormError("addError", "");
    openModal("addModal");
    document.getElementById("cConsumer").focus();
}

async function saveComplaint() {
    const button = document.getElementById("saveAddBtn");
    button.disabled = true;
    try {
        const result = await api("/api/complaints", "POST", {
            consumer_id: document.getElementById("cConsumer").value,
            complaint_category: document.getElementById("cCategory").value,
            complaint_description: document.getElementById("cDesc").value
        });
        closeModal("addModal");
        toast(result.message);
        loadComplaints();
    } catch (err) {
        showFormError("addError", err.message);
    } finally {
        button.disabled = false;
    }
}

// ---------- Update status ----------
function toggleResolutionField() {
    document.getElementById("resolutionField").hidden = document.getElementById("uStatus").value !== "Resolved";
}

function openUpdateForm(id) {
    const c = complaintList.find(row => String(row.complaint_id) === String(id));
    if (!c) return;
    updatingId = c.complaint_id;
    document.getElementById("updateTitle").textContent = "Update complaint " + c.complaint_id;
    document.getElementById("updateInfo").innerHTML = '<strong>' + escapeHtml(c.complaint_category) + '</strong> &middot; ' +
        escapeHtml(c.full_name) + '<br>' + escapeHtml(c.complaint_description);
    document.getElementById("uStatus").value = c.complaint_status;
    document.getElementById("uDetails").value = c.resolution_details || "";
    toggleResolutionField();
    showFormError("updateError", "");
    openModal("updateModal");
}

async function saveUpdate() {
    const button = document.getElementById("saveUpdateBtn");
    button.disabled = true;
    try {
        const result = await api("/api/complaints/" + updatingId, "PUT", {
            complaint_status: document.getElementById("uStatus").value,
            resolution_details: document.getElementById("uDetails").value
        });
        closeModal("updateModal");
        toast(result.message);
        loadComplaints();
    } catch (err) {
        showFormError("updateError", err.message);
    } finally {
        button.disabled = false;
    }
}

async function deleteComplaint(id) {
    const ok = await confirmDelete("Delete complaint " + id + "? This cannot be undone.");
    if (!ok) return;
    try {
        const result = await api("/api/complaints/" + id, "DELETE");
        toast(result.message);
        loadComplaints();
    } catch (err) {
        toast(err.message, "error");
    }
}

// ---------- Events ----------
document.getElementById("tableBody").addEventListener("click", function (e) {
    const upd = e.target.closest("[data-update]");
    const del = e.target.closest("[data-delete]");
    if (upd) openUpdateForm(upd.dataset.update);
    if (del) deleteComplaint(del.dataset.delete);
});
document.getElementById("addBtn").addEventListener("click", openAddForm);
document.getElementById("saveAddBtn").addEventListener("click", saveComplaint);
document.getElementById("saveUpdateBtn").addEventListener("click", saveUpdate);
document.getElementById("uStatus").addEventListener("change", toggleResolutionField);
document.getElementById("search").addEventListener("input", debounce(loadComplaints, 250));
["fStatus", "fCategory"].forEach(id => document.getElementById(id).addEventListener("change", loadComplaints));
document.getElementById("clearBtn").addEventListener("click", function () {
    document.getElementById("search").value = "";
    ["fStatus", "fCategory"].forEach(id => document.getElementById(id).value = "");
    loadComplaints();
});

loadComplaints();
