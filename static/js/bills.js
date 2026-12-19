/* bills.js - bills page */

let billInfo = null;   // billing details of the consumer typed in the form

async function loadBills() {
    const query = buildQuery({
        search: document.getElementById("search").value.trim(),
        status: document.getElementById("fStatus").value,
        month: document.getElementById("fMonth").value
    });
    try {
        drawTable(await api("/api/bills" + query));
    } catch (err) {
        toast(err.message, "error");
    }
}

function drawTable(rows) {
    const body = document.getElementById("tableBody");
    document.getElementById("count").textContent = rows.length + (rows.length === 1 ? " bill" : " bills");
    if (rows.length === 0) {
        body.innerHTML = '<tr><td class="empty" colspan="9">No bills found. Try a different search or generate a new bill.</td></tr>';
        return;
    }
    body.innerHTML = rows.map(function (b) {
        const payButton = b.payment_status === "Paid" ? "" :
            '<a class="btn btn-sm btn-primary" href="/payments?pay=' + b.bill_id + '">Pay</a>';
        return '<tr>' +
            '<td>' + b.bill_id + '</td>' +
            '<td>' + escapeHtml(b.full_name) + '<small>ID ' + b.consumer_id + ' &middot; ' + escapeHtml(b.locality) + '</small></td>' +
            '<td>' + formatMonth(b.billing_month) + '</td>' +
            '<td>' + b.previous_reading + ' &rarr; ' + b.current_reading + '<small>' + escapeHtml(b.meter_number) + '</small></td>' +
            '<td class="num">' + b.water_consumption + '</td>' +
            '<td class="num">' + formatMoney(b.amount_due) + '</td>' +
            '<td>' + formatDate(b.due_date) + '</td>' +
            '<td>' + badge(b.payment_status) + '</td>' +
            '<td class="actions">' + payButton +
                '<button class="btn btn-sm btn-ghost-danger" data-delete="' + b.bill_id + '">Delete</button></td>' +
            '</tr>';
    }).join("");
}

// ---------- Generate bill form ----------
function openForm() {
    billInfo = null;
    document.getElementById("bConsumer").value = "";
    document.getElementById("bMonth").value = new Date().toISOString().slice(0, 7);
    document.getElementById("bPrev").value = "0";
    document.getElementById("bPrev").readOnly = false;
    document.getElementById("bCurr").value = "";
    document.getElementById("billInfo").textContent = "Enter a Consumer ID to load the meter details.";
    document.getElementById("billEstimate").textContent = "";
    showFormError("billError", "");
    openModal("billModal");
    document.getElementById("bConsumer").focus();
}

async function loadBillingInfo() {
    const id = document.getElementById("bConsumer").value.trim();
    const box = document.getElementById("billInfo");
    billInfo = null;
    showFormError("billError", "");
    if (!id) return;
    try {
        billInfo = await api("/api/consumers/" + encodeURIComponent(id) + "/billing-info");
        box.innerHTML = '<strong>' + escapeHtml(billInfo.full_name) + '</strong> &middot; ' + escapeHtml(billInfo.connection_type) +
            '<br>Meter ' + escapeHtml(billInfo.meter_number) + ' &middot; Tariff: ' + formatMoney(billInfo.fixed_charge) +
            ' fixed + ' + formatMoney(billInfo.rate_per_kl) + ' per kL';
        document.getElementById("bPrev").value = billInfo.previous_reading;
        // if an older bill exists, the previous reading comes from the database
        document.getElementById("bPrev").readOnly = billInfo.has_previous_bill;
        showEstimate();
    } catch (err) {
        box.textContent = "Enter a Consumer ID to load the meter details.";
        showFormError("billError", err.message);
    }
}

function showEstimate() {
    const box = document.getElementById("billEstimate");
    const prev = parseInt(document.getElementById("bPrev").value, 10);
    const curr = parseInt(document.getElementById("bCurr").value, 10);
    if (!billInfo || isNaN(prev) || isNaN(curr) || curr < prev) { box.textContent = ""; return; }
    const kl = curr - prev;
    box.textContent = "Usage " + kl + " kL, estimated amount " + formatMoney(billInfo.fixed_charge + kl * billInfo.rate_per_kl);
}

async function saveBill() {
    const button = document.getElementById("saveBtn");
    button.disabled = true;
    try {
        const result = await api("/api/bills", "POST", {
            consumer_id: document.getElementById("bConsumer").value,
            billing_month: document.getElementById("bMonth").value,
            previous_reading: document.getElementById("bPrev").value,
            current_reading: document.getElementById("bCurr").value
        });
        closeModal("billModal");
        toast(result.message);
        loadBills();
    } catch (err) {
        showFormError("billError", err.message);
    } finally {
        button.disabled = false;
    }
}

async function deleteBill(id) {
    const ok = await confirmDelete("Delete bill " + id + "? Any payment recorded against it will also be deleted.");
    if (!ok) return;
    try {
        const result = await api("/api/bills/" + id, "DELETE");
        toast(result.message);
        loadBills();
    } catch (err) {
        toast(err.message, "error");
    }
}

// ---------- Events ----------
document.getElementById("tableBody").addEventListener("click", function (e) {
    const del = e.target.closest("[data-delete]");
    if (del) deleteBill(del.dataset.delete);
});
document.getElementById("addBtn").addEventListener("click", openForm);
document.getElementById("saveBtn").addEventListener("click", saveBill);
document.getElementById("bConsumer").addEventListener("change", loadBillingInfo);
document.getElementById("bPrev").addEventListener("input", showEstimate);
document.getElementById("bCurr").addEventListener("input", showEstimate);
document.getElementById("search").addEventListener("input", debounce(loadBills, 250));
["fStatus", "fMonth"].forEach(id => document.getElementById(id).addEventListener("change", loadBills));
document.getElementById("clearBtn").addEventListener("click", function () {
    document.getElementById("search").value = "";
    document.getElementById("fStatus").value = "";
    document.getElementById("fMonth").value = "";
    loadBills();
});

loadBills();
