// "See how it works" video modal
(function () {
    const modal = document.getElementById("video-modal");
    const frame = modal.querySelector(".video-modal-frame");
    const template = document.getElementById("video-modal-embed");

    document.getElementById("video-modal-open").addEventListener("click", () => {
        frame.replaceChildren(template.content.cloneNode(true));
        modal.showModal();
    });

    modal.querySelector(".video-modal-close").addEventListener("click", () => modal.close());

    // The dialog's content fills it, so a click on the dialog itself is on the backdrop
    modal.addEventListener("click", (event) => {
        if (event.target === modal) modal.close();
    });

    // Runs however the modal closes (including Esc); removing the iframe stops the video
    modal.addEventListener("close", () => frame.replaceChildren());
})();
