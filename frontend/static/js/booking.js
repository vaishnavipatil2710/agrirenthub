// ================= CSRF TOKEN HELPER =================
function getCSRFToken() {
    let cookieValue = null;
    if (document.cookie && document.cookie !== "") {
        const cookies = document.cookie.split(";");
        for (let cookie of cookies) {
            cookie = cookie.trim();
            if (cookie.startsWith("csrftoken=")) {
                cookieValue = cookie.substring("csrftoken=".length);
                break;
            }
        }
    }
    return cookieValue;
}

const params = new URLSearchParams(window.location.search);
const equipmentId = params.get("id");

let dailyRate = 0;
let hourlyRate = 0;

document.addEventListener("DOMContentLoaded", () => {
    if (!equipmentId) {
        alert("No equipment selected!");
        window.location.replace("/user-dashboard/");
        return;
    }

    loadEquipmentDetails();

    const inputs = ["startDate", "startTime", "endDate", "endTime", "bookingType"];
    inputs.forEach(id => {
        const el = document.getElementById(id);
        if (el) el.addEventListener("change", calculateTotal);
    });
});

function loadEquipmentDetails() {
    fetch(`/api/equipment/${equipmentId}/`)
        .then(res => {
            if (!res.ok) throw new Error("Equipment not found");
            return res.json();
        })
        .then(eq => {
            document.getElementById("eqName").innerText = eq.name;
            document.getElementById("eqDesc").innerText = eq.description;

            const pDay = parseFloat(eq.pricePerDay);
            const pHour = parseFloat(eq.pricePerHour);
            const hRate = pHour > 0 ? pHour : (pDay / 10);

            document.getElementById("priceDay").innerText = pDay.toFixed(2);
            document.getElementById("priceHour").innerText = hRate.toFixed(2);
            document.getElementById("quantity").innerText = eq.quantity;

            const img = document.getElementById("equipmentImage");
            if (img) {
                img.src = eq.imageUrl || "https://placehold.co/400x300?text=No+Image";
            }

            dailyRate = pDay;
            hourlyRate = hRate;
        })
        .catch(err => {
            console.error("Error loading equipment:", err);
            alert("Unable to load equipment details");
        });
}

function calculateTotal() {
    const type = document.getElementById("bookingType").value;
    const sd = document.getElementById("startDate").value;
    const st = document.getElementById("startTime").value;
    const ed = document.getElementById("endDate").value;
    const et = document.getElementById("endTime").value;

    if (!(sd && st && ed && et)) return;

    const start = new Date(`${sd}T${st}`);
    const end = new Date(`${ed}T${et}`);

    if (end <= start) {
        document.getElementById("totalAmount").value = "0.00";
        return;
    }

    const diffHrs = (end - start) / (1000 * 60 * 60);
    let total = 0;

    if (type === "HOURLY") {
        total = diffHrs * hourlyRate;
    } else {
        const days = Math.ceil(diffHrs / 24);
        total = days * dailyRate;
    }

    document.getElementById("totalAmount").value = total.toFixed(2);
}

async function confirmBooking(event) {
    if (event) event.preventDefault();

    const userId = localStorage.getItem("userId");
    const totalAmount = document.getElementById("totalAmount").value;

    if (!userId) {
        alert("Please login to book equipment.");
        window.location.replace("/login/");
        return;
    }

    const bookingData = {
        bookingType: document.getElementById("bookingType").value,
        startDateTime: `${document.getElementById("startDate").value}T${document.getElementById("startTime").value}`,
        endDateTime: `${document.getElementById("endDate").value}T${document.getElementById("endTime").value}`,
        totalAmount: parseFloat(totalAmount)
    };

    try {
        const response = await fetch(
            `/api/bookings/request?userId=${userId}&equipmentId=${equipmentId}`,
            {
                method: "POST",
                headers: {
                    "Content-Type": "application/json",
                    "X-CSRFToken": getCSRFToken()
                },
                body: JSON.stringify(bookingData)
            }
        );

        if (response.ok) {
            alert("✅ Booking request sent successfully!");
            window.location.replace("/user-bookings/");
        } else {
            const result = await response.json();
            alert("Error: " + (result.error || "Booking failed"));
        }
    } catch (error) {
        console.error("Booking Error:", error);
        alert("Server error. Please try again.");
    }
}