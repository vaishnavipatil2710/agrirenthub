// static/js/vendor-dashboard.js
// SESSION-BASED VERSION (NO vendorId, NO localStorage dependency)

document.addEventListener("DOMContentLoaded", () => {

    // Optional: verify session is alive
    fetch("/api/users/auth-status/", {
        method: "GET",
        credentials: "include"
    })
    .then(res => res.json())
    .then(data => {
        if (!data.authenticated || data.user.role !== "VENDOR") {
            alert("Unauthorized access. Please login as Vendor.");
            window.location.href = "/login/";
            return;
        }

        const welcomeElement = document.getElementById("welcomeText");
        if (welcomeElement) {
            welcomeElement.innerText = `Welcome, ${data.user.name || "Vendor"}!`;
        }

        // 🔥 LOAD EQUIPMENT WITHOUT vendorId
        loadVendorEquipment();
    })
    .catch(() => {
        window.location.href = "/login/";
    });
});


function loadVendorEquipment() {
    const tbody = document.getElementById("equipmentBody");
    const totalCount = document.getElementById("totalCount");

    if (!tbody) return;

    tbody.innerHTML =
        "<tr><td colspan='7' style='text-align:center;'>Loading your inventory...</td></tr>";

    // ✅ SESSION-BASED API (NO ID)
    fetch("/api/equipment/vendor/list/", {
        method: "GET",
        credentials: "include"
    })
    .then(res => {
        if (!res.ok) throw new Error("Could not fetch data");
        return res.json();
    })
    .then(list => {
        tbody.innerHTML = "";
        if (totalCount) totalCount.innerText = list.length;

        if (list.length === 0) {
            tbody.innerHTML =
                "<tr><td colspan='7' style='text-align:center;'>You haven't added any equipment yet.</td></tr>";
            return;
        }

        list.forEach(eq => {
            const statusText = eq.available ? "Available" : "On Rent / Locked";
            const statusClass = eq.available ? "status-available" : "status-unavailable";

            const imagePath =
                eq.imageUrl || "https://placehold.co/80x50?text=No+Image";

            const row = document.createElement("tr");
            row.innerHTML = `
                <td>
                    <img src="${imagePath}"
                         onerror="this.src='https://placehold.co/80x50?text=Error'"
                         alt="${eq.name}"
                         style="width: 80px; height: 50px; border-radius:5px; object-fit:cover;">
                </td>
                <td><b>${eq.name}</b></td>
                <td>${eq.description}</td>
                <td>₹${parseFloat(eq.pricePerDay).toFixed(2)}</td>
                <td>${eq.quantity}</td>
                <td><span class="${statusClass}">${statusText}</span></td>
                <td class="action-btn">
                    <button class="btn blue" onclick="editEquipment(${eq.id})">Edit</button>
                    <button class="btn red" onclick="deleteEquipment(${eq.id})">Delete</button>
                </td>
            `;
            tbody.appendChild(row);
        });
    })
    .catch(err => {
        console.error("Fetch Error:", err);
        tbody.innerHTML =
            "<tr><td colspan='7' style='text-align:center; color:red;'>Server Error. Check Backend.</td></tr>";
    });
}


function editEquipment(id) {
    window.location.href = `/edit-equipment/?id=${id}`;
}


function deleteEquipment(id) {
    if (!confirm("Delete this equipment permanently?")) return;

    fetch(`/api/equipment/vendor/delete/${id}/`, {
        method: "DELETE",
        credentials: "include",
        headers: {
            "X-CSRFToken": getCookie("csrftoken")
        }
    })
    .then(res => {
        if (!res.ok) throw new Error("Delete failed");
        alert("Equipment deleted successfully!");
        loadVendorEquipment(); // 🔥 reload without ID
    })
    .catch(() => {
        alert("Failed to delete. Equipment may be booked.");
    });
}


function getCookie(name) {
    let cookieValue = null;
    if (document.cookie && document.cookie !== "") {
        const cookies = document.cookie.split(";");
        for (let cookie of cookies) {
            cookie = cookie.trim();
            if (cookie.startsWith(name + "=")) {
                cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                break;
            }
        }
    }
    return cookieValue;
}
