// --------------------------------------------------
// GET EQUIPMENT ID FROM URL
// /edit-equipment/1/
// --------------------------------------------------
console.log("✅ NEW EDIT EQUIPMENT JS LOADED");

const getEquipmentId = () => {
    const pathSegments = window.location.pathname.split("/").filter(Boolean);
    const id = pathSegments[pathSegments.length - 1];
    return isNaN(id) ? null : id;
};

const equipmentId = getEquipmentId();


// --------------------------------------------------
// ON PAGE LOAD
// --------------------------------------------------
document.addEventListener("DOMContentLoaded", () => {
    if (!equipmentId) {
        alert("Invalid equipment selection.");
        window.location.href = "/manage-equipment/";
        return;
    }

    loadEquipment(equipmentId);

    // Local image preview when user selects new image
    const fileInput = document.getElementById("imageFile");
    if (fileInput) {
        fileInput.addEventListener("change", function () {
            if (this.files && this.files[0]) {
                const reader = new FileReader();
                reader.onload = e => {
                    const preview = document.getElementById("imagePreview");
                    preview.src = e.target.result;
                    preview.style.display = "block";

                    const noImageMsg = document.getElementById("noImageMsg");
                    if (noImageMsg) noImageMsg.style.display = "none";
                };
                reader.readAsDataURL(this.files[0]);
            }
        });
    }
});


// --------------------------------------------------
// LOAD EQUIPMENT DATA (VENDOR ONLY)
// --------------------------------------------------
function loadEquipment(id) {
    fetch(`/api/equipment/vendor/${id}/`, {
        method: "GET",
        credentials: "include" // 🔥 MUST SEND SESSION COOKIE
    })
    .then(res => {
        if (!res.ok) throw new Error("Unauthorized or not found");
        return res.json();
    })
    .then(eq => {
        document.getElementById("name").value = eq.name || "";
        document.getElementById("description").value = eq.description || "";
        document.getElementById("pricePerDay").value = eq.pricePerDay || "";
        document.getElementById("quantity").value = eq.quantity || "";

        if (eq.imageUrl) {
            updateImagePreview(eq.imageUrl);
            const noImageMsg = document.getElementById("noImageMsg");
            if (noImageMsg) noImageMsg.style.display = "none";
        }
    })
    .catch(err => {
        console.error("Load Error:", err);
        alert("Failed to load equipment data.");
    });
}


// --------------------------------------------------
// UPDATE EQUIPMENT (PUT)
// --------------------------------------------------
async function updateEquipment() {
    const formData = new FormData();

    formData.append("name", document.getElementById("name").value.trim());
    formData.append("description", document.getElementById("description").value.trim());
    formData.append("pricePerDay", document.getElementById("pricePerDay").value);
    formData.append("quantity", document.getElementById("quantity").value);
    formData.append("available", true); // REQUIRED

    const fileInput = document.getElementById("imageFile");
    if (fileInput && fileInput.files.length > 0) {
        formData.append("image", fileInput.files[0]);
    }

    try {
        const res = await fetch(`/api/equipment/vendor/update/${equipmentId}/`, {
            method: "PUT",
            credentials: "include",
            headers: {
                "X-CSRFToken": getCookie("csrftoken")
            },
            body: formData
        });

        let data;
        try {
            data = await res.json();
        } catch {
            const text = await res.text();
            console.error("HTML Response from server:", text);
            throw new Error("Server returned HTML instead of JSON");
        }

        if (!res.ok) {
            console.error("Backend error:", data);
            alert("Update failed: " + JSON.stringify(data));
            return;
        }

        alert("✅ Equipment updated successfully!");
        window.location.href = "/manage-equipment/";

    } catch (err) {
        console.error("Update Error:", err);
        alert("System error. Check backend connection.");
    }
}



// --------------------------------------------------
// IMAGE PREVIEW HELPER
// --------------------------------------------------
function updateImagePreview(url) {
    const previewImg = document.getElementById("imagePreview");
    if (previewImg && url) {
        previewImg.src = url;
        previewImg.style.display = "block";
    }
}


// --------------------------------------------------
// CSRF TOKEN HELPER
// --------------------------------------------------
function getCookie(name) {
    let cookieValue = null;
    if (document.cookie) {
        document.cookie.split(";").forEach(cookie => {
            cookie = cookie.trim();
            if (cookie.startsWith(name + "=")) {
                cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
            }
        });
    }
    return cookieValue;
}
