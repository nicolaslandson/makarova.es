(function () {
    const button = document.querySelector(".blog-channel-float");
    if (!button) return;

    function update() {
        const footer = document.querySelector("footer");
        const nearFooter = footer
            ? footer.getBoundingClientRect().top < window.innerHeight - 40
            : false;
        button.classList.toggle("is-visible", window.scrollY > 180 && !nearFooter);
    }

    window.addEventListener("scroll", update, { passive: true });
    window.addEventListener("resize", update);
    window.addEventListener("load", update);
    update();
})();
