/**
 * ✅ LOAD AVAILABLE EQUIPMENT
 * Syncs with path('available/', views.get_available_equipment)
 */
function loadEquipment() {
    const tbody = document.getElementById("equipmentBody");

    // Persistent storage from login.js
    const userId = localStorage.getItem("userId");
    const userRole = localStorage.getItem("userRole"); 

    if (!tbody) return;

    // Use absolute URL to prevent 404s
    fetch("http://127.0.0.1:8000/api/equipment/available/")
        .then(res => {
            if (!res.ok) throw new Error("Failed to fetch equipment");
            return res.json();
        })
        .then(equipmentList => {
            tbody.innerHTML = "";

            if (equipmentList.length === 0) {
                tbody.innerHTML = `<tr><td colspan="7" style="text-align:center;">No equipment available at the moment.</td></tr>`;
                return;
            }

            equipmentList.forEach(eq => {
                // ✅ OWNER CHECK: String comparison handles both numeric and string IDs from storage
                const isOwner =
                    userRole === "VENDOR" &&
                    userId &&
                    eq.vendor_id &&
                    String(userId) === String(eq.vendor_id);

                // ✅ ABSOLUTE IMAGE PATH: Serializer context fix provides the full URL
                const imageSrc = eq.imageUrl || "https://placehold.co/80x60?text=No+Image";

                const row = document.createElement("tr");
                row.innerHTML = `
                    <td>
                        <img src="${imageSrc}"
                             onerror="this.src='https://placehold.co/80x60?text=Error'"
                             style="width:80px;height:60px;object-fit:cover;border-radius:4px;border:1px solid #eee;">
                    </td>
                    <td><b>${eq.name}</b></td>
                    <td>${eq.description}</td>
                    <td>₹${parseFloat(eq.pricePerDay).toFixed(2)}</td>
                    <td>${eq.quantity}</td>
                    <td>
                        ${eq.vendor_name || "N/A"}
                        ${isOwner ? '<br><span style="color:#2e7d32;font-size:0.8em;font-weight:bold;">(Your Product)</span>' : ''}
                    </td>
                    <td>
                        ${
                            isOwner
                                ? `<button class="book-btn" disabled 
                                           style="background:#ccc;cursor:not-allowed;color:#666;border:none;">
                                       Your Item
                                   </button>`
                                : `<button class="book-btn"
                                           onclick="bookEquipment(${eq.id}, ${eq.vendor_id})">
                                       Book Now
                                   </button>`
                        }
                    </td>
                `;

                tbody.appendChild(row);
            });
        })
        .catch(err => {
            console.error("Equipment load error:", err);
            tbody.innerHTML = `<tr><td colspan="7" style="text-align:center;color:red;">Error connecting to server.</td></tr>`;
        });
}

/**
 * ✅ BOOKING REDIRECT
 */
function bookEquipment(equipmentId, vendorId) {
    const currentUserId = localStorage.getItem("userId");
    const userRole = localStorage.getItem("userRole");

    // 1. Guest Check
    if (!currentUserId) {
        alert("Please login as a Farmer to book equipment.");
        window.location.href = "/login/";
        return;
    }

    // 2. 🚫 Self-booking protection
    if (userRole === "VENDOR" && String(currentUserId) === String(vendorId)) {
        alert("🚫 Action Denied: You cannot book your own equipment!");
        return;
    }

    // 3. Farmer Role check (optional but recommended)
    if (userRole === "VENDOR") {
        alert("Vendors cannot rent equipment. Please use a Farmer account.");
        return;
    }

    // ✅ Redirect with ID parameter for the booking view engine
    window.location.href = `/booking/?id=${equipmentId}`;
}