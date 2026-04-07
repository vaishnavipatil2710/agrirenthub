/**
 * SMART REPORT VIEW ENGINE (Django Version)
 * Syncs with Django SoilReport model & APIs
 */

document.addEventListener('DOMContentLoaded', async () => {
    // 1. Get ID from URL
    const urlParams = new URLSearchParams(window.location.search);
    const reportId = urlParams.get('id');

    // Retrieve temporary scan data or user session
    let reportData = JSON.parse(sessionStorage.getItem('currentSoilReport'));
    const userName = localStorage.getItem('userName');

    // 2. BACKUP: If session is empty but ID exists, fetch from Django API
    if (!reportData && reportId) {
        try {
            // ✅ Matches: path('report/<int:id>/', views.get_report)
            const response = await fetch(`http://127.0.0.1:8000/api/soil/report/${reportId}/`);
            if (response.ok) {
                reportData = await response.json();
            }
        } catch (error) {
            console.error("Fetch Error:", error);
        }
    }

    // 3. Validation
    if (!reportData) {
        alert("Report data not found.");
        window.location.href = "/soil-analysis/";
        return;
    }

    // 4. Populate the UI
    renderReport(reportData, userName);
});

/**
 * Maps SoilReport fields to HTML elements
 * Handles both Java-style (nitrogen) and Django-style (n_value) fields
 */
function renderReport(data, name) {
    document.getElementById('farmerName').innerText = name || "Valued Farmer";

    // Handle Django's snake_case date field
    const dateValue = data.scan_date || data.scanDate || new Date();
    document.getElementById('reportDate').innerText = new Date(dateValue).toLocaleDateString();
    
    document.getElementById('reportID').innerText = "AH-SCAN-" + (data.id || "TMP");

    // ✅ Field Mapping for Django Model consistency
    // We use ?? (nullish coalescing) to handle 0 values correctly
    document.getElementById('res-ph').innerText = data.ph ?? "--";
    document.getElementById('res-moisture').innerText = (data.moisture ?? "--") + "%";
    
    // Support both short names (N,P,K) and full names from the model
    document.getElementById('res-n').innerText = (data.nitrogen ?? data.n_value ?? "--") + "%";
    document.getElementById('res-p').innerText = (data.phosphorus ?? data.p_value ?? "--") + "%";
    document.getElementById('res-k').innerText = (data.potassium ?? data.k_value ?? "--") + "%";

    // 5. Dynamic Recommendation Logic
    let status = "Healthy";
    let advice = "Soil is balanced. Maintain organic matter.";
    let crops = "Wheat, Tomato, Corn";

    const ph = parseFloat(data.ph);
    if (ph < 6.0) {
        status = "Acidic";
        advice = "High acidity detected. Add agricultural lime to balance pH.";
        crops = "Potatoes, Blueberries, Sweet Potatoes";
    } else if (ph > 7.2) {
        status = "Alkaline";
        advice = "High alkalinity detected. Add sulfur or organic mulch.";
        crops = "Barley, Cabbage, Cauliflower";
    }

    document.getElementById('soilStatus').innerText = status;
    document.getElementById('res-advice').innerText = advice;

    // Crop suggestions tags
    const cropsContainer = document.getElementById('res-crops');
    if (cropsContainer) {
        cropsContainer.innerHTML = crops
            .split(', ')
            .map(crop => `<span class="tag">${crop}</span>`)
            .join('');
    }
}

/**
 * PDF Export Logic
 */
function downloadReport() {
    const element = document.getElementById('printableReport');
    if (!element) return;

    const opt = {
        margin: 0.5,
        filename: `Soil_Report_${new Date().getTime()}.pdf`,
        image: { type: 'jpeg', quality: 0.98 },
        html2canvas: { scale: 2, useCORS: true },
        jsPDF: { unit: 'in', format: 'letter', orientation: 'portrait' }
    };

    html2pdf().set(opt).from(element).save();
}