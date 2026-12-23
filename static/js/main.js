document.addEventListener("DOMContentLoaded", () => {
    const menuToggle = document.querySelector("[data-menu-toggle]");
    const closeMenu = () => {
        document.body.classList.remove("nav-open");
        menuToggle?.setAttribute("aria-expanded", "false");
    };

    menuToggle?.addEventListener("click", () => {
        const isOpen = document.body.classList.toggle("nav-open");
        menuToggle.setAttribute("aria-expanded", String(isOpen));
    });

    document.querySelector("[data-menu-close]")?.addEventListener("click", closeMenu);
    document.querySelectorAll("#app-sidebar a").forEach((link) => {
        link.addEventListener("click", closeMenu);
    });

    document.addEventListener("keydown", (event) => {
        if (event.key === "Escape") closeMenu();
    });

    document.querySelectorAll("[data-dismiss-message]").forEach((button) => {
        button.addEventListener("click", () => button.closest("[data-message]")?.remove());
    });

    document.querySelectorAll("[data-password-toggle]").forEach((toggle) => {
        const input = document.getElementById(toggle.getAttribute("aria-controls"));
        if (!(input instanceof HTMLInputElement)) return;

        toggle.addEventListener("click", () => {
            const showPassword = input.type === "password";
            input.type = showPassword ? "text" : "password";
            toggle.setAttribute("aria-label", showPassword ? "Hide password" : "Show password");
            toggle.setAttribute("aria-pressed", String(showPassword));
            const showIcon = toggle.querySelector("[data-password-show-icon]");
            const hideIcon = toggle.querySelector("[data-password-hide-icon]");
            showIcon?.toggleAttribute("hidden", !showPassword);
            hideIcon?.toggleAttribute("hidden", showPassword);
            if (showIcon) showIcon.style.display = showPassword ? "block" : "none";
            if (hideIcon) hideIcon.style.display = showPassword ? "none" : "block";
        });
    });
});
