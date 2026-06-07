// =========================================================
// DRIVE PRO - MENU.JS CORREGIDO
// =========================================================

// =========================================================
// ELEMENTOS
// =========================================================

const menuBtn =
    document.getElementById("menu-btn");

const sidebar =
    document.getElementById("sidebar");

const overlay =
    document.getElementById("overlay");

const main =
    document.getElementById("main");

// =========================================================
// VALIDAR ELEMENTOS
// =========================================================

if (
    !menuBtn ||
    !sidebar ||
    !overlay ||
    !main
) {

    console.error(
        "ERROR: faltan IDs en base.html"
    );

}

// =========================================================
// ABRIR / CERRAR SIDEBAR
// =========================================================

function toggleSidebar() {

    // =====================================================
    // MOBILE
    // =====================================================

    if (window.innerWidth <= 1100) {

        sidebar.classList.toggle("active");

        overlay.classList.toggle("active");

        return;

    }

    // =====================================================
    // DESKTOP
    // =====================================================

    if (sidebar.classList.contains("closed")) {

        // ABRIR

        sidebar.classList.remove("closed");


    } else {

        // CERRAR

        sidebar.classList.add("closed");

    }

}

// =========================================================
// CLICK MENU
// =========================================================

if (menuBtn) {

    menuBtn.addEventListener(
        "click",
        function (event) {

            event.stopPropagation();

            toggleSidebar();

        }
    );

}

// =========================================================
// OVERLAY CLICK
// =========================================================

if (overlay) {

    overlay.addEventListener(
        "click",
        function () {

            sidebar.classList.remove("active");

            overlay.classList.remove("active");

        }
    );

}

// =========================================================
// CLICK FUERA SIDEBAR
// =========================================================

document.addEventListener(
    "click",
    function (event) {

        // MOBILE

        if (window.innerWidth <= 1100) {

            if (
                sidebar &&
                !sidebar.contains(event.target) &&
                menuBtn &&
                !menuBtn.contains(event.target)
            ) {

                sidebar.classList.remove("active");

                overlay.classList.remove("active");

            }

        }

    }
);

// =========================================================
// PREVENIR CIERRE INTERNO
// =========================================================

if (sidebar) {

    sidebar.addEventListener(
        "click",
        function (event) {

            event.stopPropagation();

        }
    );

}

// =========================================================
// ESTADO INICIAL
// =========================================================

window.addEventListener(
    "load",
    function () {

        // DESKTOP

        if (window.innerWidth > 1100) {

            sidebar.classList.remove("closed");

        }

        // MOBILE

        else {

            sidebar.classList.remove("active");

            overlay.classList.remove("active");

            main.style.marginLeft = "0";

        }

    }
);

// =========================================================
// RESIZE
// =========================================================

window.addEventListener(
    "resize",
    function () {

        // MOBILE

        if (window.innerWidth <= 1100) {

            sidebar.classList.remove("closed");

            sidebar.classList.remove("active");

            overlay.classList.remove("active");

            main.style.marginLeft = "0";

        }

        // DESKTOP

        else {

            overlay.classList.remove("active");

            if (!sidebar.classList.contains("closed")) {

                main.style.marginLeft = "290px";

            }

        }

    }
);

// =========================================================
// PROFILE DROPDOWN
// =========================================================

function toggleProfileMenu(event) {

    event.stopPropagation();

    const dropdown =
        document.getElementById("profileDropdown");

    const notification =
        document.getElementById("notificationDropdown");

    if (dropdown) {

        dropdown.classList.toggle("show-dropdown");

    }

    if (notification) {

        notification.classList.remove("show-dropdown");

    }

}

// =========================================================
// NOTIFICATION DROPDOWN
// =========================================================

function toggleNotifications(event) {

    event.stopPropagation();

    const dropdown =
        document.getElementById("notificationDropdown");

    const profile =
        document.getElementById("profileDropdown");

    if (dropdown) {

        dropdown.classList.toggle("show-dropdown");

    }

    if (profile) {

        profile.classList.remove("show-dropdown");

    }

}

// =========================================================
// CERRAR DROPDOWNS
// =========================================================

document.addEventListener(
    "click",
    function () {

        const profileDropdown =
            document.getElementById("profileDropdown");

        const notificationDropdown =
            document.getElementById("notificationDropdown");

        if (profileDropdown) {

            profileDropdown.classList.remove("show-dropdown");

        }

        if (notificationDropdown) {

            notificationDropdown.classList.remove("show-dropdown");

        }

    }
);