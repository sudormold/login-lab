

// Client-side checks are UX only; the server enforces everything.
const form = document.getElementById("login-form");

form.addEventListener("submit", (event) => {
  const username = form.username.value.trim();
  if (!username || !form.password.value) {
    event.preventDefault();
    return;
  }
  form.querySelector("button").disabled = true; // prevent double submit
});