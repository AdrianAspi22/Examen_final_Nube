const AUTH_LOGIN_URL = "http://localhost:5000/auth/login";
const PROMOTION_BASE_URL = "http://localhost:5001";

const TOKEN_KEY = "dojo_token";

// ---------------------------
// PROTEGER DASHBOARD
// ---------------------------
if (window.location.pathname.includes("dashboard.html")) {
  if (!localStorage.getItem(TOKEN_KEY)) {
    window.location.href = "index.html";
  }
}

// ---------------------------
// LOGIN
// ---------------------------
const loginForm = document.getElementById("loginForm");

if (loginForm) {
  loginForm.addEventListener("submit", async (e) => {
    e.preventDefault();

    const email = document.getElementById("email").value;
    const password = document.getElementById("password").value;

    try {
      const response = await fetch(AUTH_LOGIN_URL, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ email, password })
      });

      const data = await response.json();

      if (!response.ok) {
        document.getElementById("error").innerText = data.error || "Login incorrecto";
        return;
      }

      localStorage.setItem(TOKEN_KEY, data.token);
      window.location.href = "dashboard.html";

    } catch (err) {
      document.getElementById("error").innerText = "Error de conexion";
    }
  });
}

// ---------------------------
// CREAR ALUMNO
// ---------------------------
const btnCreateStudent = document.getElementById("btnCreateStudent");

if (btnCreateStudent) {
  btnCreateStudent.addEventListener("click", async () => {
    const name = document.getElementById("studentName").value;
    const belt = document.getElementById("studentBelt").value;

    const response = await fetch(`${PROMOTION_BASE_URL}/students`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        "Authorization": "Bearer " + localStorage.getItem(TOKEN_KEY)
      },
      body: JSON.stringify({ name, belt })
    });

    const data = await response.json();
    document.getElementById("message").innerText =
      data.message || "Alumno creado";
  });
}

// ---------------------------
// ASCENDER ALUMNO
// ---------------------------
const btnPromote = document.getElementById("btnPromote");

if (btnPromote) {
  btnPromote.addEventListener("click", async () => {
    const student_id = document.getElementById("studentId").value;
    const new_belt = document.getElementById("newBelt").value;

    const response = await fetch(`${PROMOTION_BASE_URL}/promotions`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        "Authorization": "Bearer " + localStorage.getItem(TOKEN_KEY)
      },
      body: JSON.stringify({ student_id, new_belt })
    });

    const data = await response.json();
    document.getElementById("message").innerText =
      data.message || "Ascenso registrado";
  });
}

// ---------------------------
// LOGOUT
// ---------------------------
const btnLogout = document.getElementById("btnLogout");

if (btnLogout) {
  btnLogout.addEventListener("click", () => {
    localStorage.removeItem(TOKEN_KEY);
    window.location.href = "index.html";
  });
}
