/**
 * SMART SOIL ANALYSIS ENGINE (Django Version)
 * Stable step-by-step flow with proper UI state handling
 */

let isProcessing = false;

/* ================= STEP 1: IMAGE UPLOAD ================= */

async function processSoilImage(input) {
    if (isProcessing) return;

    const file = input.files[0];
    if (!file) {
        alert("No file selected");
        return;
    }

    console.log("STEP 1: Image selected", file.name);

    const placeholder = document.getElementById("uploadPlaceholder");
    const preview = document.getElementById("imagePreview");
    const loader = document.getElementById("scanLoader");

    resetUI();

    const reader = new FileReader();
    reader.onload = (e) => {
        preview.src = e.target.result;
        preview.style.display = "block";
        placeholder.style.display = "none";

        // 🔥 IMPORTANT: start analysis ONLY after preview loads
        runSmartAnalysis(file, loader);
    };
    reader.readAsDataURL(file);
}

/* ================= STEP 2: CALL SOIL ANALYSIS API ================= */

async function runSmartAnalysis(file, loader) {
    console.log("STEP 2: runSmartAnalysis() called");

    isProcessing = true;
    loader.style.display = "block";

    const userId = localStorage.getItem("userId");
    const username = userId || "guest_farmer";

    const formData = new FormData();
    formData.append("soilImage", file);
    formData.append("username", username);

    try {
        console.log("Calling API: /api/soil/analyze/");

        const response = await fetch("/api/soil/analyze/", {
            method: "POST",
            headers: {
                "X-CSRFToken": getCookie("csrftoken")
            },
            body: formData
        });

        const apiResponse = await response.json();
        console.log("API RESPONSE:", apiResponse);

        if (!response.ok) {
            throw new Error(apiResponse.error || "Soil analysis failed");
        }

        // 🔐 Store response for report page
        sessionStorage.setItem(
            "currentSoilReport",
            JSON.stringify(apiResponse)
        );

        unlockStep2(apiResponse);

    } catch (error) {
        console.error("❌ Soil Analysis Error:", error);
        alert("❌ " + error.message);
        resetUI();
    } finally {
        loader.style.display = "none";
        isProcessing = false;
    }
}

/* ================= STEP 3: SHOW DETECTED PARAMETERS ================= */

function unlockStep2(data) {
    console.log("STEP 3: Unlocking detected parameters");

    document.getElementById("ph").value = data.ph ?? "--";
    document.getElementById("moisture").value =
        data.moisture !== undefined ? data.moisture + "%" : "--";

    animateNutrient("n", data.nitrogen ?? 0);
    animateNutrient("p", data.phosphorus ?? 0);
    animateNutrient("k", data.potassium ?? 0);

    const step2 = document.getElementById("step2");
    step2.classList.remove("disabled-step");
    step2.classList.add("active-step");

    document.getElementById("analyzeBtn").disabled = false;

    step2.scrollIntoView({ behavior: "smooth" });
}

/* ================= STEP 4: GENERATE RECOMMENDATION ================= */

function generateReport() {
    console.log("STEP 4: generateReport() called");

    const phValue = document.getElementById("ph").value;
    const nText = document.getElementById("val-n").innerText;
    const nValue = parseInt(nText.match(/\d+/));

    if (!phValue || isNaN(nValue)) {
        alert("Please complete soil scan first.");
        return;
    }

    const ph = parseFloat(phValue);
    let report = { status: "", advice: "", crops: [] };

    if (ph < 6.0) {
        report.status = "Acidic";
        report.advice =
            "High acidity detected. Add agricultural lime to balance pH.";
        report.crops =
            nValue < 40
                ? ["Peanuts", "Soybeans"]
                : ["Potatoes", "Blueberries"];
    } else if (ph > 7.2) {
        report.status = "Alkaline";
        report.advice =
            "High alkalinity detected. Add sulfur or organic mulch.";
        report.crops =
            nValue < 40
                ? ["Alfalfa", "Peas"]
                : ["Barley", "Cabbage"];
    } else {
        report.status = "Healthy";
        report.advice =
            "Soil is balanced. Maintain organic matter.";
        report.crops = ["Wheat", "Tomato", "Corn", "Cotton"];
    }

    document.getElementById("resultsContent").style.display = "block";
    document.getElementById("noDataMsg").style.display = "none";

    document.getElementById("soilStatus").innerText = report.status;
    document.getElementById(
        "soilStatus"
    ).className = `status-badge ${report.status.toLowerCase()}`;

    document.getElementById("adviceText").innerText = report.advice;
    document.getElementById("cropTags").innerHTML =
        report.crops.map(c => `<span class="tag">${c}</span>`).join("");

    const step3 = document.getElementById("step3");
    step3.classList.remove("disabled-step");
    step3.classList.add("active-step");
    step3.scrollIntoView({ behavior: "smooth" });
}

/* ================= STEP 5: VIEW FULL REPORT ================= */

function viewReport() {
    console.log("STEP 5: viewReport() called");

    const reportData = JSON.parse(
        sessionStorage.getItem("currentSoilReport")
    );
    const userId = localStorage.getItem("userId");

    if (!reportData || !reportData.id) {
        alert("Report data missing.");
        return;
    }

    if (!userId) {
        alert("Please login to save this report.");
        sessionStorage.setItem("pendingReportId", reportData.id);
        window.location.href = "/login/";
    } else {
        // ✅ CORRECT URL
        window.location.href = `/report-view/?id=${reportData.id}`;
    }
}

/* ================= HELPERS ================= */

function animateNutrient(type, value) {
    document.getElementById(`val-${type}`).innerText =
        `${type.toUpperCase()}: ${value}%`;

    const styleId = `style-${type}`;
    let styleTag =
        document.getElementById(styleId) ||
        document.createElement("style");

    styleTag.id = styleId;
    styleTag.innerHTML =
        `.${type}-bar::after { width: ${value}%; }`;

    document.head.appendChild(styleTag);
}

function getCookie(name) {
    let cookieValue = null;
    if (document.cookie) {
        document.cookie.split(";").forEach(c => {
            const cookie = c.trim();
            if (cookie.startsWith(name + "=")) {
                cookieValue = decodeURIComponent(
                    cookie.substring(name.length + 1)
                );
            }
        });
    }
    return cookieValue;
}

function resetUI() {
    console.log("UI reset");

    const resultsDiv = document.getElementById("resultsContent");
    const noDataMsg = document.getElementById("noDataMsg");

    if (resultsDiv) resultsDiv.style.display = "none";
    if (noDataMsg) noDataMsg.style.display = "block";

    document.getElementById("step2").className =
        "card step-card disabled-step";
    document.getElementById("step3").className =
        "card step-card disabled-step";

    document.getElementById("ph").value = "";
    document.getElementById("moisture").value = "";

    ["n", "p", "k"].forEach(type => {
        document.getElementById(`val-${type}`).innerText =
            `${type.toUpperCase()}: --`;
        const styleTag = document.getElementById(`style-${type}`);
        if (styleTag) styleTag.remove();
    });
}
