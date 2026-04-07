/**
 * ==========================================
 * VENDOR BOOKING MANAGEMENT – DJANGO
 * ==========================================
 */

document.addEventListener("DOMContentLoaded", () => {
    const userId = localStorage.getItem("userId");
    const userRole = localStorage.getItem("userRole");

    // 🔐 SECURITY CHECK
    if (!userId || userRole !== "VENDOR") {
        alert("Unauthorized access. Redirecting to login...");
        window.location.href = "/login/";
        return;
    }

    loadVendorBookings(userId);
});

/**
 * --------------------------------------------------
 * LOAD VENDOR BOOKINGS
 * --------------------------------------------------
 */
function loadVendorBookings(vendorId) {
    const tbody = document.getElementById("vendorBookingBody");
    if (!tbody) return;

    tbody.innerHTML = `
        <tr>
            <td colspan="7" style="text-align:center;">
                Loading booking requests...
            </td>
        </tr>
    `;

    fetch(`/api/bookings/vendor/${vendorId}/`)
        .then(res => {
            if (!res.ok) throw new Error("Failed to fetch bookings");
            return res.json();
        })
        .then(bookings => {
            tbody.innerHTML = "";

            if (!bookings || bookings.length === 0) {
                tbody.innerHTML = `
                    <tr>
                        <td colspan="7" style="text-align:center;">
                            No booking requests found.
                        </td>
                    </tr>
                `;
                return;
            }

            bookings.forEach(b => {
                const isPending = b.status === "PENDING";
                const isApproved = b.status === "APPROVED";
                const isPaid = b.status === "PAID";

                // 🎨 STATUS CLASS
                const statusClass =
                    isPending ? "status-pending" :
                    isApproved ? "status-approved" :
                    "status-paid";

                const amount = parseFloat(b.totalAmount || 0).toFixed(2);

                // 🔘 ACTION BUTTON (STRICT LOGIC)
                let actionButton = "";

                if (isPending) {
                    actionButton = `
                        <button class="btn-confirm"
                                onclick="approveBooking(${b.id})">
                            Confirm & Approve
                        </button>
                    `;
                } else if (isApproved) {
                    actionButton = `
                        <button class="btn-confirm" disabled
                                style="background:#28a745;">
                            Approved
                        </button>
                    `;
                } else if (isPaid) {
                    actionButton = `
                        <button class="btn-confirm" disabled
                                style="background:#007bff;">
                            Paid
                        </button>
                    `;
                }

                const row = document.createElement("tr");
                row.innerHTML = `
                    <td>#${b.id}</td>
                    <td><b>${b.user_name || "Farmer"}</b></td>
                    <td>${b.equipment_name || "Equipment"}</td>
                    <td>${b.bookingType || "-"}</td>
                    <td>₹${amount}</td>
                    <td>
                        <span class="status-badge ${statusClass}">
                            ${b.status}
                        </span>
                    </td>
                    <td>${actionButton}</td>
                `;

                tbody.appendChild(row);
            });
        })
        .catch(err => {
            console.error(err);
            tbody.innerHTML = `
                <tr>
                    <td colspan="7" style="text-align:center;color:red;">
                        Server error. Please refresh.
                    </td>
                </tr>
            `;
        });
}

/**
 * --------------------------------------------------
 * APPROVE BOOKING
 * --------------------------------------------------
 */
function approveBooking(bookingId) {
    if (!confirm("Approve this booking? This will lock the equipment.")) return;

    fetch(`/api/bookings/confirm/${bookingId}/`, {
        method: "PUT",
        headers: {
            "X-CSRFToken": getCookie("csrftoken")
        }
    })
    .then(async res => {
        const data = await res.json();

        if (res.ok) {
            alert("✅ Booking approved successfully!");
            loadVendorBookings(localStorage.getItem("userId")); // 🔄 refresh
        } else {
            alert(`❌ ${data.error || "Approval failed"}`);
        }
    })
    .catch(() => {
        alert("❌ Server error. Please try again.");
    });
}

/**
 * --------------------------------------------------
 * CSRF HELPER
 * --------------------------------------------------
 */
function getCookie(name) {
    let cookieValue = null;
    if (document.cookie && document.cookie !== "") {
        const cookies = document.cookie.split(";");
        for (let cookie of cookies) {
            cookie = cookie.trim();
            if (cookie.startsWith(name + "=")) {
                cookieValue = decodeURIComponent(
                    cookie.substring(name.length + 1)
                );
                break;
            }
        }
    }
    return cookieValue;
}
