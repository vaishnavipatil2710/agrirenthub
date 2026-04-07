// 🔹 SET CSRF COOKIE
fetch("/api/users/csrf/", { credentials: "include" });

// 🔹 LOGIN FUNCTION
async function loginUser(event) {
    event.preventDefault();

    const mobile = document.getElementById("mobile").value.trim();
    const aadhaar = document.getElementById("aadhaar").value.trim();
    const role = document.getElementById("role").value;
    const msg = document.getElementById("msg");

    msg.innerText = "";
    msg.style.color = "red";

    if (!role || mobile.length !== 10 || aadhaar.length !== 12) {
        msg.innerText = "Invalid input";
        return;
    }

    try {
        const response = await fetch("/api/users/login/", {
            method: "POST",
            headers: {
                "Content-Type": "application/json",
                "X-CSRFToken": getCookie("csrftoken")
            },
            credentials: "include",
            body: JSON.stringify({ mobile, aadhaar, role })
        });

        const data = await response.json();

        if (!response.ok) throw new Error(data.error);

        msg.style.color = "green";
        msg.innerText = "Login successful";

        localStorage.setItem("userId", data.user.id);
        localStorage.setItem("userRole", data.role);

        setTimeout(() => {
            window.location.href =
                data.role === "VENDOR"
                    ? "/vendor-dashboard/"
                    : "/user-dashboard/";
        }, 800);

    } catch (err) {
        msg.innerText = err.message;
    }
}

// 🔹 CSRF HELPER
function getCookie(name) {
    let value = null;
    document.cookie.split(";").forEach(c => {
        c = c.trim();
        if (c.startsWith(name + "=")) {
            value = decodeURIComponent(c.substring(name.length + 1));
        }
    });
    return value;
}
