/*=================================================
DRIVE PRO
GLOBAL JS
=================================================*/



/*=================================================
SIDEBAR
=================================================*/
function toggleSidebar() {

    const sidebar =
        document.getElementById("sidebar");

    const overlay =
        document.getElementById("overlay");

    if (sidebar) {

        sidebar.classList.toggle("active");

    }

    if (overlay) {

        overlay.classList.toggle("active");

    }

}



/*=================================================
CERRAR SIDEBAR ESC
=================================================*/
document.addEventListener("keydown", function (e) {

    if (e.key === "Escape") {

        const sidebar =
            document.getElementById("sidebar");

        const overlay =
            document.getElementById("overlay");

        if (sidebar) {

            sidebar.classList.remove("active");

        }

        if (overlay) {

            overlay.classList.remove("active");

        }

    }

});



/*=================================================
AUTO CERRAR ALERTAS
=================================================*/
setTimeout(() => {

    const alerts =
        document.querySelectorAll(".alert");

    alerts.forEach(alert => {

        alert.style.opacity = "0";

        alert.style.transition = ".3s";

        setTimeout(() => {

            alert.remove();

        }, 300);

    });

}, 4000);



/*=================================================
PREVIEW IMAGEN
=================================================*/
function previewImage(input, previewId) {

    const preview =
        document.getElementById(previewId);

    if (!preview) return;

    if (!input.files || !input.files[0]) return;

    const reader =
        new FileReader();

    reader.onload = function (e) {

        preview.src = e.target.result;

        preview.style.display = "block";

    };

    reader.readAsDataURL(input.files[0]);

}



/*=================================================
CONFIRM DELETE
=================================================*/
function confirmDelete(message = "¿Seguro que deseas eliminar esto?") {

    return confirm(message);

}



/*=================================================
SCROLL SUAVE
=================================================*/
document.querySelectorAll('a[href^="#"]')
    .forEach(anchor => {

        anchor.addEventListener("click", function (e) {

            const targetId =
                this.getAttribute("href");

            if (targetId.length > 1) {

                const target =
                    document.querySelector(targetId);

                if (target) {

                    e.preventDefault();

                    target.scrollIntoView({

                        behavior: "smooth"

                    });

                }

            }

        });

    });



/*=================================================
ANIMACION SEGURA
=================================================*/
const animatedCards =
    document.querySelectorAll(
        ".about-card"
    );

if (animatedCards.length > 0) {

    const observer =
        new IntersectionObserver(entries => {

            entries.forEach(entry => {

                if (entry.isIntersecting) {

                    entry.target.classList.add("show");

                }

            });

        }, {

            threshold: 0.1

        });

    animatedCards.forEach(el => {

        observer.observe(el);

    });

}



/*=================================================
BOTON SUBIR
=================================================*/
const scrollBtn =
    document.createElement("button");

scrollBtn.innerHTML = "↑";

scrollBtn.className = "scroll-top-btn";

document.body.appendChild(scrollBtn);

window.addEventListener("scroll", () => {

    if (window.scrollY > 400) {

        scrollBtn.classList.add("active");

    } else {

        scrollBtn.classList.remove("active");

    }

});

scrollBtn.addEventListener("click", () => {

    window.scrollTo({

        top: 0,

        behavior: "smooth"

    });

});



/*=================================================
LOADING FORM
=================================================*/
document.querySelectorAll("form")
    .forEach(form => {

        form.addEventListener("submit", () => {

            const btn =
                form.querySelector("button[type='submit']");

            if (btn) {

                btn.disabled = true;

                btn.dataset.original =
                    btn.innerHTML;

                btn.innerHTML =
                    "Procesando...";

            }

        });

    });



/*=================================================
TOGGLE PASSWORD
=================================================*/
function togglePassword(inputId, btn) {

    const input =
        document.getElementById(inputId);

    if (!input) return;

    if (input.type === "password") {

        input.type = "text";

        btn.innerHTML = "🙈";

    } else {

        input.type = "password";

        btn.innerHTML = "👁️";

    }

}



/*=================================================
CONTADOR TEXTAREA
=================================================*/
document.querySelectorAll("textarea")
    .forEach(textarea => {

        const max =
            textarea.getAttribute("maxlength");

        if (max) {

            const counter =
                document.createElement("small");

            counter.style.display = "block";

            counter.style.marginTop = "8px";

            counter.style.color = "#64748b";

            textarea.parentNode.appendChild(counter);

            const updateCounter = () => {

                counter.innerHTML =
                    `${textarea.value.length}/${max}`;

            };

            textarea.addEventListener(
                "input",
                updateCounter
            );

            updateCounter();

        }

    });



/*=================================================
COPY TEXT
=================================================*/
function copyText(text) {

    navigator.clipboard.writeText(text)
        .then(() => {

            alert("Copiado al portapapeles");

        });

}



/*=================================================
PRELOADER
=================================================*/
window.addEventListener("load", () => {

    document.body.classList.add("loaded");

});