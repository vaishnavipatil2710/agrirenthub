/**
 * ADD EQUIPMENT – SESSION BASED (FINAL & CORRECT)
 */
async function saveEquipment(event) {
    event.preventDefault();

    const msg = document.getElementById("msg");

    // 1. Verify vendor session
    try {
        const authRes = await fetch("/api/users/auth-status/", {
            method: "GET",
            credentials: "include"
        });

        const authData = await authRes.json();

        if (!authData.authenticated || authData.user.role !== "VENDOR") {
            alert("Unauthorized access. Please login as Vendor.");
            window.location.href = "/login/";
            return;
        }
    } catch {
        window.location.href = "/login/";
        return;
    }

    // 2. Capture form data
    const name = document.getElementById("name").value.trim();
    const description = document.getElementById("description").value.trim();
    const price = document.getElementById("price_per_day").value;
    const available = document.getElementById("availability").value;
    const fileInput = document.getElementById("imageFile");

    // 3. Frontend validation
    if (!name || !description || !price || fileInput.files.length === 0) {
        msg.innerText = "All fields, including an image, are required.";
        msg.style.color = "red";
        return;
    }

    // 4. Build multipart form data (✅ MATCH MODEL)
    const formData = new FormData();
    formData.append("name", name);
    formData.append("description", description);
    formData.append("pricePerDay", price);   // ✅ camelCase
    formData.append("available", available); // ✅ camelCase
    formData.append("image", fileInput.files[0]);

    // 5. Submit to backend
    try {
        msg.style.color = "blue";
        msg.innerText = "Uploading equipment...";

        const res = await fetch("/api/equipment/vendor/add/", {
            method: "POST",
            credentials: "include",
            headers: {
                "X-CSRFToken": getCookie("csrftoken")
            },
            body: formData
        });

        const data = await res.json().catch(() => ({}));

        if (!res.ok) {
            msg.style.color = "red";
            msg.innerText = data.error || "Upload failed. Check inputs.";
            return;
        }

        msg.style.color = "green";
        msg.innerText = "Equipment added successfully!";

        setTimeout(() => {
            window.location.href = "/manage-equipment/";
        }, 1200);

    } catch (error) {
        console.error("Upload Error:", error);
        msg.style.color = "red";
        msg.innerText = "Server error. Try again.";
    }
}

/**
 * CSRF helper
 */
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
