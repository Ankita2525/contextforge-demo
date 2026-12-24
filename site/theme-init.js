// Applies the saved theme before first paint (an external file so the page CSP can forbid inline scripts).
try {
  var t = localStorage.getItem("cf-theme");
  if (t === "light" || t === "dark") document.documentElement.setAttribute("data-theme", t);
} catch (e) {
  /* storage unavailable: follow the system theme */
}
