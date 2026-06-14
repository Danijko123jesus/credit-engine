// ============================================================
// Configuración
// ============================================================
const API_BASE = "https://credit-engine-ezbt.onrender.com";

// ============================================================
// Wizard (index.html)
// ============================================================
let currentStep = 1;
const totalSteps = 5;

function getStepElements() {
    const steps = document.querySelectorAll("#steps .step");
    const cards = document.querySelectorAll(".card");
    return { steps, cards };
}

function updateSteps() {
    const { steps, cards } = getStepElements();
    steps.forEach((s, i) => {
        const num = i + 1;
        s.classList.toggle("active", num === currentStep);
        s.classList.toggle("completed", num < currentStep);
    });
    cards.forEach((c, i) => {
        c.classList.toggle("active", i + 1 === currentStep);
    });
    window.scrollTo({ top: 0, behavior: "smooth" });
}

function nextStep() {
    if (currentStep < totalSteps) {
        currentStep++;
        updateSteps();
    }
}

function prevStep() {
    if (currentStep > 1) {
        currentStep--;
        updateSteps();
    }
}

function showError(msg) {
    const el = document.getElementById("errorMessage");
    if (el) {
        el.textContent = msg;
        el.classList.add("active");
        setTimeout(() => el.classList.remove("active"), 5000);
    }
}

function getFormData() {
    const val = (id) => {
        const el = document.getElementById(id);
        if (!el) return "";
        const v = el.value;
        if (el.type === "number") return v === "" ? 0 : parseFloat(v);
        return v;
    };

    return {
        company_name: val("company_name") || "",
        rfc: val("rfc") || "",
        industry: val("industry") || "",
        years_in_operation: val("years_in_operation"),
        revenue: val("revenue"),
        cost_of_goods_sold: val("cost_of_goods_sold"),
        operating_expenses: val("operating_expenses"),
        net_profit: val("net_profit"),
        current_assets: val("current_assets"),
        non_current_assets: val("non_current_assets"),
        total_assets: val("total_assets"),
        current_liabilities: val("current_liabilities"),
        non_current_liabilities: val("non_current_liabilities"),
        total_liabilities: val("total_liabilities"),
        equity: val("equity"),
        operating_income: val("operating_income"),
        interest_expenses: val("interest_expenses"),
        credit_history_score: val("credit_history_score"),
        previous_defaults: val("previous_defaults"),
        loan_amount: val("loan_amount"),
        loan_term_months: val("loan_term_months"),
        industry_risk: val("industry_risk"),
        economic_outlook: val("economic_outlook"),
    };
}

async function submitForm() {
    const data = getFormData();

    if (!data.company_name) {
        showError("El nombre de la empresa es obligatorio.");
        return;
    }

    const overlay = document.getElementById("loadingOverlay");
    if (overlay) overlay.classList.add("active");

    try {
        const resp = await fetch(`${API_BASE}/api/evaluate`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(data),
        });

        if (!resp.ok) {
            const err = await resp.text();
            throw new Error(err || "Error del servidor");
        }

        const result = await resp.json();

        // Guardar en sessionStorage y redirigir
        sessionStorage.setItem("creditResult", JSON.stringify(result));
        sessionStorage.setItem("creditFormData", JSON.stringify(data));
        window.location.href = "result.html";
    } catch (err) {
        showError("Error al evaluar la solicitud: " + err.message);
    } finally {
        if (overlay) overlay.classList.remove("active");
    }
}

// ============================================================
// Resultado (result.html)
// ============================================================
function loadResult() {
    const raw = sessionStorage.getItem("creditResult");
    if (!raw) {
        document.getElementById("explanation").textContent =
            "No hay datos de evaluación. Regresa al formulario.";
        return;
    }

    const result = JSON.parse(raw);
    const decisionLower = result.decision.toLowerCase();

    // Header
    const icons = { aprobado: "✅", revisión: "⚠️", rechazado: "❌" };
    document.getElementById("resultIcon").textContent =
        icons[result.decision.toLowerCase()] || "📋";

    document.getElementById("resultDecision").textContent = result.decision;
    document.getElementById("resultScore").textContent =
        `${result.total}/${result.max_score}`;

    const header = document.getElementById("resultHeader");
    header.className = "result-header";
    if (result.decision === "APROBADO") header.classList.add("aprobado");
    else if (result.decision === "REVISIÓN") header.classList.add("revision");
    else header.classList.add("rechazado");

    // Score bar
    const pct = (result.total / result.max_score) * 100;
    const fill = document.getElementById("scoreBarFill");
    setTimeout(() => {
        fill.style.width = pct + "%";
        fill.className = "score-bar-fill";
        if (result.decision === "APROBADO") fill.classList.add("aprobado");
        else if (result.decision === "REVISIÓN") fill.classList.add("revision");
        else fill.classList.add("rechazado");
    }, 200);

    // Explanation
    document.getElementById("explanation").textContent =
        result.explanation || "No disponible.";

    // Ratios
    const ratiosGrid = document.getElementById("ratiosGrid");
    const ratioLabels = {
        liquidity_ratio: "Liquidez",
        debt_ratio: "Endeudamiento",
        profitability_ratio: "Rentabilidad",
        coverage_ratio: "Cobertura",
        leverage_ratio: "Apalancamiento",
    };
    ratiosGrid.innerHTML = "";
    for (const [key, label] of Object.entries(ratioLabels)) {
        const val = result.ratios[key];
        if (val !== null && val !== undefined) {
            const div = document.createElement("div");
            div.className = "detail-item";
            div.innerHTML = `
        <span class="detail-label">${label}</span>
        <span class="detail-value">${key.includes("profitability") ? val.toFixed(2) + "%" : val}</span>
      `;
            ratiosGrid.appendChild(div);
        }
    }

    // Scores
    const scoresGrid = document.getElementById("scoresGrid");
    const scoreLabels = {
        liquidity: "Liquidez",
        debt: "Endeudamiento",
        profitability: "Rentabilidad",
        coverage: "Cobertura",
        leverage: "Apalancamiento",
        credit_history: "Historial",
        stability: "Estabilidad",
        industry: "Industria",
    };
    scoresGrid.innerHTML = "";
    for (const [key, label] of Object.entries(scoreLabels)) {
        const val = result.scores[key];
        if (val !== undefined) {
            const div = document.createElement("div");
            div.className = "detail-item";
            div.innerHTML = `
        <span class="detail-label">${label}</span>
        <span class="detail-value">${val}</span>
      `;
            scoresGrid.appendChild(div);
        }
    }
}

async function downloadReport() {
    const formRaw = sessionStorage.getItem("creditFormData");
    if (!formRaw) return alert("No hay datos para generar el reporte.");

    const data = JSON.parse(formRaw);

    try {
        const resp = await fetch(`${API_BASE}/api/report`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(data),
        });

        if (!resp.ok) throw new Error("Error al generar PDF");

        const blob = await resp.blob();
        const url = URL.createObjectURL(blob);
        const a = document.createElement("a");
        a.href = url;
        a.download = `reporte_credito_${data.company_name.replace(/\s+/g, "_")}.pdf`;
        document.body.appendChild(a);
        a.click();
        document.body.removeChild(a);
        URL.revokeObjectURL(url);
    } catch (err) {
        alert("Error al descargar: " + err.message);
    }
}

function goBack() {
    window.location.href = "index.html";
}

// Inicializar según la página
document.addEventListener("DOMContentLoaded", () => {
    if (document.getElementById("resultHeader")) {
        loadResult();
    }
});