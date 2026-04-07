/**
 * 1. Input Validation Helpers
 */
function allowOnlyDigits(event, maxLength, input) {
    const key = event.key;
    const controlKeys = ["Backspace", "Delete", "ArrowLeft", "ArrowRight", "Tab"];

    if (controlKeys.includes(key)) return true;
    if (!/^\d$/.test(key)) return false;
    if (input.value.length >= maxLength) return false;

    return true;
}

function sanitizeInput(input, maxLength) {
    input.value = input.value.replace(/\D/g, "").slice(0, maxLength);
}

/**
 * 2. Main Registration Function (Django Integration)
 */
async function registerUser() {
    const name = document.getElementById("name").value.trim();
    const address = document.getElementById("address").value.trim();
    const aadhaar = document.getElementById("aadhaar").value.trim();
    const mobile = document.getElementById("mobile").value.trim();
    const role = document.getElementById("role").value;
    const msg = document.getElementById("msg");

    msg.style.color = "red";
    msg.innerText = "";

    // --- Frontend Validations ---
    if (!name || !address || !role) {
        msg.innerText = "All fields are required.";
        return;
    }

    if (aadhaar.length !== 12) {
        msg.innerText = "Aadhaar must be exactly 12 digits.";
        return;
    }

    if (mobile.length !== 10) {
        msg.innerText = "Mobile number must be exactly 10 digits.";
        return;
    }

    // Matches the arguments in UserService.register(name, address, mobile, aadhaar, role)
    const userData = { name, address, aadhaar, mobile, role };

    try {
        // ✅ Matches: path('register/', views.register) in users/urls.py
        const response = await fetch("/api/users/register/", {
            method: "POST",
            headers: { 
                "Content-Type": "application/json",
                "X-CSRFToken": getCookie('csrftoken') 
            },
            body: JSON.stringify(userData)
        });

        const data = await response.json().catch(() => null);

        if (!response.ok) {
            // Displays: "This Aadhaar is already registered as a [role]" from UserService
            throw new Error(data?.error || "Registration failed. Account might already exist.");
        }

        // --- SUCCESS STATE ---
        msg.style.color = "green";
        msg.innerText = `Registration successful as ${role}! Redirecting to login...`;

        setTimeout(() => {
            // Redirect to login page to ensure the user performs a clean login
            window.location.href = "/login/"; 
        }, 1500);

    } catch (err) {
        console.error("Registration Error:", err);
        msg.style.color = "red";
        msg.innerText = err.message;
    }
}

/**
 * Helper to get CSRF token from Django cookies
 */
function getCookie(name) {
    let cookieValue = null;
    if (document.cookie && document.cookie !== '') {
        const cookies = document.cookie.split(';');
        for (let i = 0; i < cookies.length; i++) {
            const cookie = cookies[i].trim();
            if (cookie.substring(0, name.length + 1) === (name + '=')) {
                cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                break;
            }
        }
    }
    return cookieValue;
}