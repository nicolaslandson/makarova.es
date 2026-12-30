(function () {
    var GTM_ID = "GTM-KX5QQXWF";
    var KEY = "cookieConsent";
    var VER_KEY = "cookieConsentV";
    var VER = "2";

    window.dataLayer = window.dataLayer || [];
    function gtag() {
        window.dataLayer.push(arguments);
    }
    window.gtag = window.gtag || gtag;

    window.gtag("consent", "default", {
        ad_storage: "denied",
        ad_user_data: "denied",
        ad_personalization: "denied",
        analytics_storage: "denied",
        wait_for_update: 500
    });

    try {
        var choice = localStorage.getItem(KEY) || "";
        if (localStorage.getItem(VER_KEY) === VER && (choice === "all" || choice === "analytics")) {
            window.gtag("consent", "update", {
                analytics_storage: "granted"
            });
        }
    } catch (err) {}

    if (window.__makarovaGTM) {
        return;
    }
    window.__makarovaGTM = true;
    window.dataLayer.push({ "gtm.start": new Date().getTime(), event: "gtm.js" });
    var first = document.getElementsByTagName("script")[0];
    var tag = document.createElement("script");
    tag.async = true;
    tag.src = "https://www.googletagmanager.com/gtm.js?id=" + GTM_ID;
    if (first && first.parentNode) {
        first.parentNode.insertBefore(tag, first);
    } else {
        document.head.appendChild(tag);
    }
})();
