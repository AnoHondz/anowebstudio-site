/* Light is the default. Apply a saved dark choice before first paint to avoid a flash. */
try { if (localStorage.getItem("ah-theme") === "dark") document.documentElement.dataset.theme = "dark"; } catch (e) {}
