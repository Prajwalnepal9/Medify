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
});
