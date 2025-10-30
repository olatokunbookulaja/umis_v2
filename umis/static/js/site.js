// Persist dark/light/auto with Bootstrap's data-bs-theme
(function () {
    const key = "umis-theme";
    const root = document.documentElement;
    const saved = localStorage.getItem(key);
    const prefersDark = window.matchMedia("(prefers-color-scheme: dark)").matches;

    function applyTheme(mode) {
        const val = mode === "auto" ? (prefersDark ? "dark" : "light") : mode;
        root.setAttribute("data-bs-theme", val);
        localStorage.setItem(key, mode);
    }

    // Initialize
    applyTheme(saved || "auto");

    // Hook a toggle if present: <button data-theme="dark|light|auto">
    document.addEventListener("click", (e) => {
        const btn = e.target.closest("[data-theme]");
        if (!btn) return;
        applyTheme(btn.getAttribute("data-theme"));
    });

    // Auto-dismiss alerts after 6s
    window.addEventListener("load", () => {
        document.querySelectorAll(".alert").forEach((el) => {
            setTimeout(() => {
                const alert = bootstrap.Alert.getOrCreateInstance(el);
                try { alert.close(); } catch (_) { }
            }, 6000);
        });
    });

    // Minimal Toast API you can trigger from views via messages framework or HTMX swaps
    window.UMISToast = (title, body, options = {}) => {
        const tpl = document.getElementById("umis-toast-template");
        if (!tpl) return;
        const node = tpl.content.firstElementChild.cloneNode(true);
        node.querySelector(".toast-title").textContent = title || "Notice";
        node.querySelector(".toast-body").innerHTML = body || "";
        document.getElementById("umis-toasts").appendChild(node);
        bootstrap.Toast.getOrCreateInstance(node, { autohide: true, delay: options.delay ?? 5000 }).show();
    };

    // Optional: HTMX CSRF wiring if you use HTMX
    // document.body.addEventListener('htmx:configRequest', (event) => {
    //   const csrf = document.querySelector('input[name=csrfmiddlewaretoken]')?.value
    //     || document.querySelector('meta[name=csrf-token]')?.content;
    //   if (csrf) event.detail.headers['X-CSRFToken'] = csrf;
    // });
})();
// Improve dropdown keyboard UX for the mega-menu
document.addEventListener("keydown", (e) => {
    if (e.key !== "Escape") return;
    const open = document.querySelector(".dropdown-menu.show");
    if (open) {
        const toggle = open.parentElement.querySelector("[data-bs-toggle='dropdown']");
        bootstrap.Dropdown.getOrCreateInstance(toggle).hide();
        toggle.focus();
    }
});
