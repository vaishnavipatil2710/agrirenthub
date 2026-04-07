/**
 * ✅ Django-Compatible Logout Function (FINAL)
 */
function logout() {
    if (confirm("Are you sure you want to logout?")) {

        // Clear auth-related localStorage keys
        localStorage.removeItem("userId");
        localStorage.removeItem("userName");
        localStorage.removeItem("userRole");

        // ✅ IMPORTANT: Absolute URL + replace()
        // Prevents going back after logout
        window.location.replace("/login/");
    }
}
