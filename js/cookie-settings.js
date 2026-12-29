(function () {
    function openCookieSettings(event) {
        event.preventDefault();
        window.googlefc = window.googlefc || {};
        window.googlefc.callbackQueue = window.googlefc.callbackQueue || [];
        if (typeof window.googlefc.showRevocationMessage === "function") {
            window.googlefc.callbackQueue.push(window.googlefc.showRevocationMessage);
            return;
        }
        window.location.href = "/cookies/";
    }

    document.querySelectorAll(".js-cookie-settings").forEach(function (link) {
        link.addEventListener("click", openCookieSettings);
    });
})();
