/* payments.js - payment history and registering a payment */

async function loadPayments() {
    const query = buildQuery({
        search: document.getElementById("search").value.trim(),
        mode: document.getElementById("fMode").value
    });
    try {
        drawTable(await api("/api/payments" + query));
    } catch (err) {
        toast(err.message, "error");
    }
}

function drawTable(rows) {
    const body = document.getElementById("tableBody");
    document.getElementById("count").textContent = rows.length + (rows.length === 1 ? " payment" : " payments");
    if (rows.length === 0) {
        body.innerHTML = '<tr><td class="empty" colspan="8">No payments found.</td></tr>';
        return;
    }
    body.innerHTML = rows.map(function (p) {
        return '<tr>' +
            '<td>' + p.payment_id + '</td>' +
            '<td>' + p.bill_id + '</td>' +
            '<td>' + escapeHtml(p.full_name) + '<small>ID ' + p.consumer_id + '</small></td>' +
            '<td>' + formatMonth(p.billing_month) + '</td>' +
            '<td>' + formatDate(p.payment_date) + '</td>' +
            '<td class="num">' + formatMoney(p.amount_paid) + '</td>' +
            '<td>' + escapeHtml(p.payment_mode) + '</td>' +
            '<td>' + escapeHtml(p.transaction_reference) + '</td></tr>';
    }).join("");
}

// ---------- Register payment ----------
function openForm(billId) {
    document.getElementById("pBill").value = billId || "";
    document.getElementById("pAmount").value = "";
    document.getElementById("pMode").selectedIndex = 0;
    document.getElementById("pRef").value = "";
    document.getElementById("payInfo").textContent = "Enter a Bill ID to see the amount due.";
    showFormError("payError", "");
    openModal("payModal");
    if (billId) {
        loadBill();
    } else {
        document.getElementById("pBill").focus();
    }
}

async function loadBill() {
    const id = document.getElementById("pBill").value.trim();
    const box = document.getElementById("payInfo");
    document.getElementById("pAmount").value = "";
    showFormError("payError", "");
    if (!id) return;
    try {
        const b = await api("/api/bills/" + encodeURIComponent(id));
        box.innerHTML = '<strong>' + escapeHtml(b.full_name) + '</strong> (Consumer ' + b.consumer_id + ')<br>' +
            'Bill for ' + formatMonth(b.billing_month) + ' &middot; due ' + formatDate(b.due_date) + ' &middot; ' + badge(b.payment_status);
        if (b.payment_status === "Paid") {
            showFormError("payError", "This bill has already been paid.");
        } else {
            document.getElementById("pAmount").value = b.amount_due.toFixed(2);
        }
    } catch (err) {
        box.textContent = "Enter a Bill ID to see the amount due.";
        showFormError("payError", err.message);
    }
}

async function savePayment() {
    const button = document.getElementById("saveBtn");
    button.disabled = true;
    try {
        const result = await api("/api/payments", "POST", {
            bill_id: document.getElementById("pBill").value,
            amount_paid: document.getElementById("pAmount").value,
            payment_mode: document.getElementById("pMode").value,
            transaction_reference: document.getElementById("pRef").value
        });
        closeModal("payModal");
        toast(result.message);
        loadPayments();
    } catch (err) {
        showFormError("payError", err.message);
    } finally {
        button.disabled = false;
    }
}

document.getElementById("addBtn").addEventListener("click", function () { openForm(""); });
document.getElementById("saveBtn").addEventListener("click", savePayment);
document.getElementById("pBill").addEventListener("change", loadBill);
document.getElementById("search").addEventListener("input", debounce(loadPayments, 250));
document.getElementById("fMode").addEventListener("change", loadPayments);
document.getElementById("clearBtn").addEventListener("click", function () {
    document.getElementById("search").value = "";
    document.getElementById("fMode").value = "";
    loadPayments();
});

loadPayments();

// The "Pay" button on the bills page links here as /payments?pay=<bill id>
const payParam = new URLSearchParams(window.location.search).get("pay");
if (payParam) openForm(payParam);
