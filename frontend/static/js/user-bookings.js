/**
 * ==========================================
 * USER BOOKINGS PAGE – LOAD MY BOOKINGS
 * + RAZORPAY PAYMENT INTEGRATION
 * ==========================================
 */

document.addEventListener("DOMContentLoaded", () => {
    console.log("Page loaded. Initializing booking load...");
    loadUserBookings();
});

async function loadUserBookings() {
    const userId = localStorage.getItem("userId");
    const grid = document.getElementById("bookingsGrid");

    if (!userId || userId === "null") {
        alert("Please login to view your bookings.");
        window.location.href = "/login/";
        return;
    }

    grid.innerHTML = `<div class="loader-placeholder">Loading your requests...</div>`;

    try {
        const response = await fetch(`/api/bookings/user/${userId}/`);
        const bookings = await response.json();

        grid.innerHTML = "";

        if (!bookings.length) {
            grid.innerHTML = `<h3 style="text-align:center">No bookings found</h3>`;
            return;
        }

        bookings.forEach(b => {
            const card = document.createElement("div");
            card.className = `booking-card ${b.status === "APPROVED" ? "card-approved" : "card-pending"}`;

            card.innerHTML = `
                <img src="${b.equipment_image || 'https://placehold.co/600x400'}">
                <div class="card-content">
                    <span class="status-label">${b.status}</span>
                    <h3>${b.equipment_name}</h3>

                    <p><b>Total:</b> ₹${b.total_amount}</p>

                    ${
                        b.status === "APPROVED"
                            ? `<button class="btn-pay" onclick="payNow(${b.id})">Pay Now</button>`
                            : `<div class="wait-msg">Waiting for vendor approval</div>`
                    }
                </div>
            `;

            grid.appendChild(card);
        });

    } catch (err) {
        console.error(err);
        grid.innerHTML = `<p style="color:red">Failed to load bookings</p>`;
    }
}

/* ================= PAYMENT ================= */

async function payNow(bookingId) {
    console.log("Pay Now clicked for booking:", bookingId);

    try {
        // 1️⃣ Create Razorpay order
        const res = await fetch(`/api/bookings/pay/create/${bookingId}/`, {
            method: "POST"
        });

        if (!res.ok) {
            throw new Error("Failed to create payment order");
        }

        const data = await res.json();

        // 2️⃣ VERY IMPORTANT DEBUG
        console.log("PAYMENT DATA FROM BACKEND:", data);

        if (!data.razorpay_key) {
            alert("❌ Razorpay key missing from backend response");
            return;
        }

        // 3️⃣ Razorpay options
        const options = {
            key: data.razorpay_key,   // ✅ MUST exist
            amount: data.amount,
            currency: data.currency,
            order_id: data.order_id,
            name: "AgriRent Hub",
            description: "Equipment Rental Payment",

            handler: async function (response) {
                // 4️⃣ Verify payment
                const verifyRes = await fetch(
                    `/api/bookings/pay/verify/${bookingId}/`,
                    {
                        method: "POST",
                        headers: { "Content-Type": "application/json" },
                        body: JSON.stringify(response)
                    }
                );

                if (verifyRes.ok) {
                    alert("✅ Payment successful!");
                    location.reload();
                } else {
                    alert("❌ Payment verification failed");
                }
            },

            theme: {
                color: "#2e7d32"
            }
        };

        // 5️⃣ Open Razorpay
        const rzp = new Razorpay(options);
        rzp.open();

    } catch (err) {
        console.error("Payment error:", err);
        alert("❌ Payment failed. Check console.");
    }
}
