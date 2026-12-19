/* script.js - helper functions shared by every page */

// ---- Talk to the Flask backend ----------------------------------------
async function api(url, method, body) {
    const options = { method: method || "GET", headers: {} };
    if (body) {
        options.headers["Content-Type"] = "application/json";
        options.body = JSON.stringify(body);
    }
    let response;
    try {
        response = await fetch(url, options);
    } catch (err) {
        throw new Error("Cannot reach the server. Is the Flask app running?");
    }
    let data = {};
    try { data = await response.json(); } catch (err) { /* empty body */ }
    if (!response.ok) {
        throw new Error(data.error || "Something went wrong.");
    }
    return data;
}

// Build "?a=1&b=2" from an object, skipping empty values
function buildQuery(params) {
    const q = new URLSearchParams();
    for (const key in params) {
        if (params[key]) q.append(key, params[key]);
    }
    const s = q.toString();
    return s ? "?" + s : "";
}

// ---- Formatting ---------------------------------------------------------
function escapeHtml(value) {
    if (value === null || value === undefined) return "";
    return String(value)
        .replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;")
        .replace(/"/g, "&quot;").replace(/'/g, "&#39;");
}

function formatDate(iso) {
    if (!iso) return "-";
    const d = new Date(iso + "T00:00:00");
    return d.toLocaleDateString("en-GB", { day: "2-digit", month: "short", year: "numeric" });
}

function formatMonth(ym) {
    if (!ym) return "-";
    const d = new Date(ym + "-01T00:00:00");
    return d.toLocaleDateString("en-GB", { month: "short", year: "numeric" });
}

function formatMoney(amount) {
    return "\u20B9" + Number(amount || 0).toLocaleString("en-IN", {
        minimumFractionDigits: 2, maximumFractionDigits: 2
    });
}

function badge(status) {
    const cls = String(status).toLowerCase().replace(/\s+/g, "-");
    return '<span class="badge badge-' + cls + '">' + escapeHtml(status) + "</span>";
}

function debounce(fn, wait) {
    let timer;
    return function () {
        clearTimeout(timer);
        timer = setTimeout(fn, wait);
    };
}

// ---- Messages -----------------------------------------------------------
function toast(message, type) {
    const box = document.createElement("div");
    box.className = "toast " + (type || "success");
    box.textContent = message;
    document.getElementById("toastArea").appendChild(box);
    setTimeout(function () { box.classList.add("hide"); }, 3600);
    setTimeout(function () { box.remove(); }, 4000);
}

// ---- Modals -------------------------------------------------------------
function openModal(id) {
    document.getElementById(id).classList.add("open");
}

function closeModal(id) {
    document.getElementById(id).classList.remove("open");
}

// Shows the confirmation dialog and returns a Promise (true = confirmed)
function confirmDelete(message) {
    return new Promise(function (resolve) {
        document.getElementById("confirmText").textContent = message;
        openModal("confirmModal");
        const yes = document.getElementById("confirmYes");
        const no = document.getElementById("confirmNo");
        function finish(answer) {
            closeModal("confirmModal");
            yes.onclick = null;
            no.onclick = null;
            resolve(answer);
        }
        yes.onclick = function () { finish(true); };
        no.onclick = function () { finish(false); };
    });
}

// Show an error inside a form
function showFormError(id, message) {
    const box = document.getElementById(id);
    box.textContent = message;
    box.hidden = !message;
}

// ---- Page set-up --------------------------------------------------------
document.addEventListener("click", function (e) {
    // any element with data-close="modalId" closes that modal
    const closer = e.target.closest("[data-close]");
    if (closer) closeModal(closer.dataset.close);
    // clicking the dark background closes a modal (except the confirm box)
    if (e.target.classList.contains("modal") && e.target.id !== "confirmModal") {
        e.target.classList.remove("open");
    }
});

document.addEventListener("keydown", function (e) {
    if (e.key === "Escape") {
        document.querySelectorAll(".modal.open").forEach(function (m) { m.classList.remove("open"); });
    }
});

// Sidebar toggle on small screens
document.getElementById("menuBtn").addEventListener("click", function () {
    document.getElementById("sidebar").classList.toggle("show");
    document.getElementById("scrim").classList.toggle("show");
});
document.getElementById("scrim").addEventListener("click", function () {
    document.getElementById("sidebar").classList.remove("show");
    document.getElementById("scrim").classList.remove("show");
});
