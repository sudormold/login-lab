

// Client-side checks are UX only; the server enforces everything.
const form = document.getElementById("login-form");
const submitBtn = form.querySelector("button");

form.addEventListener("submit", (event) => {
  const username = form.username.value.trim();
  if (!username || !form.password.value) {
    event.preventDefault();
    return;
  }
  submitBtn.disabled = true; // prevent double submit
});

window.addEventListener("pageshow", () => {
  submitBtn.disabled = false;
});