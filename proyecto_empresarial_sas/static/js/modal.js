/*=================================================
MODAL.JS
DRIVE PRO
=================================================*/


/*=================================================
ABRIR MODAL
=================================================*/
function openModal(modalId) {

    const modal =
        document.getElementById(modalId);

    if (!modal) return;

    modal.classList.add("active");

    document.body.style.overflow =
        "hidden";

}



/*=================================================
CERRAR MODAL
=================================================*/
function closeModal(modalId) {

    const modal =
        document.getElementById(modalId);

    if (!modal) return;

    modal.classList.remove("active");

    document.body.style.overflow =
        "auto";

}



/*=================================================
CERRAR AL HACER CLICK AFUERA
=================================================*/
document
    .querySelectorAll(".modal")
    .forEach(modal => {

        modal.addEventListener(
            "click",
            function (e) {

                if (
                    e.target === modal
                ) {

                    modal.classList.remove(
                        "active"
                    );

                    document.body.style.overflow =
                        "auto";

                }

            }
        );

    });



/*=================================================
CERRAR CON ESC
=================================================*/
document.addEventListener(
    "keydown",
    function (e) {

        if (e.key === "Escape") {

            document
                .querySelectorAll(".modal.active")
                .forEach(modal => {

                    modal.classList.remove(
                        "active"
                    );

                });

            document.body.style.overflow =
                "auto";

        }

    }
);



/*=================================================
AUTO OPEN
=================================================*/
document
    .querySelectorAll("[data-modal]")
    .forEach(btn => {

        btn.addEventListener(
            "click",
            function () {

                const modalId =
                    this.getAttribute(
                        "data-modal"
                    );

                openModal(modalId);

            }
        );

    });



/*=================================================
AUTO CLOSE
=================================================*/
document
    .querySelectorAll("[data-close]")
    .forEach(btn => {

        btn.addEventListener(
            "click",
            function () {

                const modalId =
                    this.getAttribute(
                        "data-close"
                    );

                closeModal(modalId);

            }
        );

    });



/*=================================================
LOADING MODAL
=================================================*/
function showLoadingModal(modalId) {

    const modal =
        document.getElementById(modalId);

    if (!modal) return;

    modal.classList.add("active");

    const body =
        modal.querySelector(".modal-body");

    if (body) {

        body.innerHTML = `
            <div class="modal-loading">
                <div class="spinner"></div>
                <p>Cargando...</p>
            </div>
        `;

    }

}



/*=================================================
CONFIRM MODAL
=================================================*/
function confirmModal(
    title,
    message,
    callback
) {

    const confirmBox =
        document.createElement("div");

    confirmBox.className =
        "confirm-modal active";

    confirmBox.innerHTML = `
    
        <div class="confirm-content">

            <h3>${title}</h3>

            <p>${message}</p>

            <div class="confirm-actions">

                <button class="btn-cancel">
                    Cancelar
                </button>

                <button class="btn-confirm">
                    Confirmar
                </button>

            </div>

        </div>

    `;

    document.body.appendChild(
        confirmBox
    );

    document.body.style.overflow =
        "hidden";



    confirmBox
        .querySelector(".btn-cancel")
        .addEventListener(
            "click",
            () => {

                confirmBox.remove();

                document.body.style.overflow =
                    "auto";

            }
        );



    confirmBox
        .querySelector(".btn-confirm")
        .addEventListener(
            "click",
            () => {

                callback();

                confirmBox.remove();

                document.body.style.overflow =
                    "auto";

            }
        );

}



/*=================================================
PREVIEW MODAL IMAGE
=================================================*/
function previewModalImage(src) {

    let modal =
        document.getElementById(
            "imagePreviewModal"
        );



    if (!modal) {

        modal =
            document.createElement("div");

        modal.id =
            "imagePreviewModal";

        modal.className =
            "modal active";

        modal.innerHTML = `

            <div class="image-preview-content">

                <span class="close-preview">
                    ✕
                </span>

                <img src="${src}" alt="Preview">

            </div>

        `;

        document.body.appendChild(
            modal
        );



        modal
            .querySelector(
                ".close-preview"
            )
            .addEventListener(
                "click",
                () => {

                    modal.remove();

                    document.body.style.overflow =
                        "auto";

                }
            );



        modal.addEventListener(
            "click",
            function (e) {

                if (e.target === modal) {

                    modal.remove();

                    document.body.style.overflow =
                        "auto";

                }

            }
        );

    }

    document.body.style.overflow =
        "hidden";

} 