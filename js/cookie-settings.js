(function () {
    var KEY = "cookieConsent";
    var VER_KEY = "cookieConsentV";
    var VER = "2";
    var CMP_PUB = "pub-5100942967593669";
    var ADSENSE_CLIENT = "ca-pub-5100942967593669";
    var CMP_WAIT_MS = 8000;
    var root = null;
    var panel = "main";
    var cmpReady = false;
    var cmpFailed = false;
    var gdprApplies = null;
    var cmpAdsGranted = false;
    var cmpAdStorage = false;
    var cmpAdUserData = false;
    var cmpAdPersonalization = false;
    var cmpConsentModeReady = false;
    var tcfPurpose1 = false;
    var tcfGoogleVendor = false;
    var tcfPurpose3 = false;
    var tcfPurpose4 = false;
    var tcfPurpose7 = false;
    var tcfPurpose7LI = false;

    var copy = {
        text: "Мы используем необходимые cookie, чтобы сайт работал, и аналитические cookie Google. В ЕЭЗ, Великобритании и Швейцарии согласие на рекламные cookie запрашивает сообщение Google. Если это сообщение недоступно, реклама не загружается. За пределами этих регионов можно также принять рекламные cookie Google AdSense.",
        textAds: "Мы используем необходимые cookie, аналитические cookie Google и рекламные cookie Google AdSense. Можно принять все, оставить только необходимые или настроить их отдельно.",
        accept: "Принять все",
        acceptAnalytics: "Принять аналитику",
        necessary: "Только необходимые",
        configure: "Настроить cookie",
        back: "Назад",
        analytics: "Аналитические cookie (Google)",
        analyticsHint: "Помогают понять, как пользуются сайтом. Без них сайт продолжает работать.",
        ads: "Рекламные cookie (Google AdSense)",
        adsHint: "Разрешают загрузку рекламы Google. Без них сайт продолжает работать, реклама не скачивается.",
        adsCmp: "Рекламные cookie (Google AdSense)",
        adsCmpHint: "Это согласие запрашивает сообщение Google. Выбор можно изменить ссылкой «Настройки cookie».",
        necessaryLabel: "Необходимые cookie",
        necessaryHint: "Нужны для работы страниц и сохранения выбора cookie. Всегда включены.",
        save: "Сохранить",
        policy: "Политика cookie"
    };

    function isPrivacyPage() {
        var path = location.pathname.replace(/\/+$/, "") || "/";
        return path === "/privacy" || path === "/privacy.html";
    }

    function isErrorPage() {
        return /\/404(\.html)?$/.test(location.pathname);
    }

    function stored() {
        var choice = "";
        try {
            choice = localStorage.getItem(KEY) || "";
        } catch (err) {
            return "";
        }
        if (choice === "all" || choice === "necessary" || choice === "ads" || choice === "analytics") {
            if (localStorage.getItem(VER_KEY) === VER) {
                return choice;
            }
        }
        return "";
    }

    function analyticsAllowed(choice) {
        return choice === "all" || choice === "analytics";
    }

    function homemadeAdsAllowed(choice) {
        return choice === "all" || choice === "ads";
    }

    function choiceFrom(analytics, ads) {
        if (analytics && ads) {
            return "all";
        }
        if (analytics) {
            return "analytics";
        }
        if (ads) {
            return "ads";
        }
        return "necessary";
    }

    function cmpControlsAds() {
        return cmpReady && gdprApplies === true;
    }

    function homemadeAdsRegion() {
        return cmpReady && gdprApplies === false;
    }

    function adsUiLocked() {
        return !homemadeAdsRegion();
    }

    function adsAllowed(choice) {
        if (isErrorPage() || isPrivacyPage()) {
            return false;
        }
        if (cmpControlsAds()) {
            return cmpAdsGranted;
        }
        if (homemadeAdsRegion()) {
            return homemadeAdsAllowed(choice);
        }
        return false;
    }

    function ensureGtag() {
        window.dataLayer = window.dataLayer || [];
        if (typeof window.gtag !== "function") {
            window.gtag = function () {
                window.dataLayer.push(arguments);
            };
        }
    }

    function consentDefault() {
        ensureGtag();
        window.gtag("consent", "default", {
            ad_storage: "denied",
            ad_user_data: "denied",
            ad_personalization: "denied",
            analytics_storage: "denied",
            wait_for_update: 500
        });
    }

    function consentFlag(on) {
        return on ? "granted" : "denied";
    }

    function consentUpdate(choice) {
        ensureGtag();
        var ads = adsAllowed(choice);
        var storage = false;
        var userData = false;
        var personalization = false;
        if (cmpControlsAds()) {
            storage = ads && cmpAdStorage;
            userData = ads && cmpAdUserData;
            personalization = ads && cmpAdPersonalization;
        } else if (homemadeAdsRegion() && ads) {
            storage = true;
            userData = true;
            personalization = true;
        }
        window.gtag("consent", "update", {
            analytics_storage: analyticsAllowed(choice) ? "granted" : "denied",
            ad_storage: consentFlag(storage),
            ad_user_data: consentFlag(userData),
            ad_personalization: consentFlag(personalization)
        });
        window.__makarovaAnalytics = analyticsAllowed(choice);
    }

    function loadAdSense() {
        if (window.__makarovaAdSense) {
            return;
        }
        if (document.querySelector('script[src*="adsbygoogle.js"][src*="' + ADSENSE_CLIENT + '"]')) {
            window.__makarovaAdSense = true;
            return;
        }
        window.__makarovaAdSense = true;
        var script = document.createElement("script");
        script.async = true;
        script.src = "https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=" + ADSENSE_CLIENT;
        script.crossOrigin = "anonymous";
        document.head.appendChild(script);
    }

    function applyScripts(choice) {
        consentUpdate(choice);
        if (adsAllowed(choice)) {
            loadAdSense();
        }
    }

    function apply(choice) {
        var hadAds = !!window.__makarovaAdSense;
        var hadAnalytics = !!window.__makarovaAnalytics;
        try {
            localStorage.setItem(KEY, choice);
            localStorage.setItem(VER_KEY, VER);
        } catch (err) {}
        hide();
        if ((hadAds && !adsAllowed(choice)) || (hadAnalytics && !analyticsAllowed(choice))) {
            location.reload();
            return;
        }
        applyScripts(choice);
    }

    function hide() {
        if (root) {
            root.remove();
            root = null;
        }
        document.body.classList.remove("has-consent-banner");
    }

    function ensureStyle() {
        if (document.getElementById("consent-style")) {
            return;
        }
        var style = document.createElement("style");
        style.id = "consent-style";
        style.textContent =
            "#consent-banner{position:fixed;left:0;right:0;bottom:0;z-index:10050;background:#1c1b19;color:#f4f1ea;padding:16px 20px calc(20px + env(safe-area-inset-bottom,0px));box-shadow:0 -8px 24px rgba(0,0,0,.18);font:15px/1.45 Inter,Segoe UI,system-ui,sans-serif}" +
            "#consent-banner .consent-inner{max-width:760px;margin:0 auto}" +
            "#consent-banner p{margin:0 0 12px;max-width:42rem}" +
            "#consent-banner .consent-actions{display:flex;flex-wrap:wrap;gap:8px;align-items:center}" +
            "#consent-banner button{font:inherit;cursor:pointer;padding:8px 14px;border:1px solid #8d867a;background:transparent;color:inherit}" +
            "#consent-banner button.primary{background:#f4f1ea;color:#1c1b19;border-color:#f4f1ea;font-weight:650}" +
            "#consent-banner .consent-link,#consent-banner a.consent-link{background:none;border:0;padding:0;color:#cfc8bc;text-decoration:underline;cursor:pointer;font:inherit}" +
            "#consent-banner .consent-opt{margin:12px 0;padding:12px 0;border-top:1px solid #3a3834}" +
            "#consent-banner label{display:flex;gap:10px;align-items:flex-start;cursor:pointer}" +
            "#consent-banner label input{margin-top:3px}" +
            "#consent-banner .consent-hint{display:block;margin:4px 0 0 26px;color:#cfc8bc;font-size:13px}" +
            "#consent-banner .consent-locked{opacity:.85;cursor:default}" +
            "body.has-consent-banner{padding-bottom:220px}" +
            "body.has-consent-banner .floating-cta,body.has-consent-banner .blog-channel-float{bottom:calc(188px + env(safe-area-inset-bottom,0px))}";
        document.head.appendChild(style);
    }

    function paint() {
        if (!root) {
            return;
        }
        var choice = stored();
        var analyticsOn = analyticsAllowed(choice);
        var adsOn = homemadeAdsAllowed(choice);
        var cmpAds = adsUiLocked();
        if (panel === "main") {
            root.innerHTML =
                '<div class="consent-inner">' +
                "<p>" +
                (cmpAds ? copy.text : copy.textAds) +
                ' <a class="consent-link" href="/cookies/">' +
                copy.policy +
                "</a></p>" +
                '<div class="consent-actions">' +
                '<button type="button" class="primary" data-act="accept">' +
                (cmpAds ? copy.acceptAnalytics : copy.accept) +
                "</button>" +
                '<button type="button" data-act="necessary">' + copy.necessary + "</button>" +
                '<button type="button" class="consent-link" data-act="configure">' +
                copy.configure +
                "</button>" +
                "</div></div>";
        } else {
            root.innerHTML =
                '<div class="consent-inner">' +
                '<div class="consent-opt consent-locked"><label><input type="checkbox" checked disabled> <span><strong>' +
                copy.necessaryLabel +
                '</strong><span class="consent-hint">' +
                copy.necessaryHint +
                "</span></span></label></div>" +
                '<div class="consent-opt"><label><input type="checkbox" id="consent-analytics"' +
                (analyticsOn ? " checked" : "") +
                "> <span><strong>" +
                copy.analytics +
                '</strong><span class="consent-hint">' +
                copy.analyticsHint +
                "</span></span></label></div>" +
                (cmpAds
                    ? '<div class="consent-opt consent-locked"><label><input type="checkbox" disabled' +
                      (cmpAdsGranted ? " checked" : "") +
                      "> <span><strong>" +
                      copy.adsCmp +
                      '</strong><span class="consent-hint">' +
                      copy.adsCmpHint +
                      "</span></span></label></div>"
                    : '<div class="consent-opt"><label><input type="checkbox" id="consent-ads"' +
                      (adsOn ? " checked" : "") +
                      "> <span><strong>" +
                      copy.ads +
                      '</strong><span class="consent-hint">' +
                      copy.adsHint +
                      "</span></span></label></div>") +
                '<div class="consent-actions">' +
                '<button type="button" class="primary" data-act="save">' +
                copy.save +
                "</button>" +
                '<button type="button" class="consent-link" data-act="back">' +
                copy.back +
                "</button>" +
                "</div></div>";
        }
    }

    function show(forcePanel) {
        ensureStyle();
        panel = forcePanel || "main";
        if (!root) {
            root = document.createElement("div");
            root.id = "consent-banner";
            root.setAttribute("role", "dialog");
            root.setAttribute("aria-live", "polite");
            root.setAttribute("aria-label", "Согласие на cookie");
            document.body.appendChild(root);
            root.addEventListener("click", onClick);
        }
        document.body.classList.add("has-consent-banner");
        paint();
    }

    function onClick(event) {
        var btn = event.target.closest("[data-act]");
        if (!btn || !root.contains(btn)) {
            return;
        }
        var act = btn.getAttribute("data-act");
        if (act === "accept") {
            apply(adsUiLocked() ? "analytics" : "all");
            return;
        }
        if (act === "necessary") {
            apply("necessary");
            return;
        }
        if (act === "configure") {
            panel = "configure";
            paint();
            return;
        }
        if (act === "back") {
            panel = "main";
            paint();
            return;
        }
        if (act === "save") {
            var analyticsBox = document.getElementById("consent-analytics");
            var adsBox = document.getElementById("consent-ads");
            var analytics = analyticsBox && analyticsBox.checked;
            var ads = adsUiLocked() ? false : adsBox && adsBox.checked;
            apply(choiceFrom(analytics, ads));
        }
    }

    function openCookieSettings(event) {
        if (event) {
            event.preventDefault();
        }
        if (cmpControlsAds() && window.googlefc && typeof window.googlefc.showRevocationMessage === "function") {
            window.googlefc.callbackQueue = window.googlefc.callbackQueue || [];
            window.googlefc.callbackQueue.push(window.googlefc.showRevocationMessage);
        }
        show("configure");
    }

    function purposeStatus(name, fallback) {
        if (window.googlefc && googlefc.ConsentModePurposeStatusEnum && googlefc.ConsentModePurposeStatusEnum[name] != null) {
            return googlefc.ConsentModePurposeStatusEnum[name];
        }
        return fallback;
    }

    function purposeGranted(status) {
        return status === purposeStatus("CONSENT_MODE_PURPOSE_STATUS_GRANTED", 1);
    }

    function purposeDenied(status) {
        return status === purposeStatus("CONSENT_MODE_PURPOSE_STATUS_DENIED", 2);
    }

    function purposeNotApplicable(status) {
        return status === purposeStatus("CONSENT_MODE_PURPOSE_STATUS_NOT_APPLICABLE", 3);
    }

    function purposeNotConfigured(status) {
        return status === purposeStatus("CONSENT_MODE_PURPOSE_STATUS_NOT_CONFIGURED", 4);
    }

    function purposeUnknown(status) {
        return status == null || status === purposeStatus("CONSENT_MODE_PURPOSE_STATUS_UNKNOWN", 0);
    }

    function tcfFlag(map, id) {
        return !!(map && (map[id] === true || map[String(id)] === true));
    }

    function clearCmpAdSignals() {
        cmpAdsGranted = false;
        cmpAdStorage = false;
        cmpAdUserData = false;
        cmpAdPersonalization = false;
        cmpConsentModeReady = false;
        tcfPurpose1 = false;
        tcfGoogleVendor = false;
        tcfPurpose3 = false;
        tcfPurpose4 = false;
        tcfPurpose7 = false;
        tcfPurpose7LI = false;
    }

    function tcfStorageGranted() {
        return tcfPurpose1 && tcfGoogleVendor;
    }

    function tcfUserDataGranted() {
        return tcfPurpose1 && (tcfPurpose7 || tcfPurpose7LI) && tcfGoogleVendor;
    }

    function tcfPersonalizationGranted() {
        return tcfPurpose3 && tcfPurpose4 && tcfGoogleVendor;
    }

    function signalFromCmp(status, tcfValue) {
        if (purposeGranted(status)) {
            return true;
        }
        if (purposeDenied(status) || purposeNotApplicable(status) || purposeUnknown(status)) {
            return false;
        }
        if (purposeNotConfigured(status)) {
            return tcfValue;
        }
        return false;
    }

    function syncCmpAdSignals(values) {
        var tcfStorage = tcfStorageGranted();
        var tcfUserData = tcfUserDataGranted();
        var tcfPersonalization = tcfPersonalizationGranted();
        if (values) {
            cmpAdStorage = signalFromCmp(values.adStoragePurposeConsentStatus, tcfStorage);
            cmpAdUserData = signalFromCmp(values.adUserDataPurposeConsentStatus, tcfUserData);
            cmpAdPersonalization = signalFromCmp(values.adPersonalizationPurposeConsentStatus, tcfPersonalization);
        } else if (!cmpConsentModeReady) {
            cmpAdStorage = tcfStorage;
            cmpAdUserData = tcfUserData;
            cmpAdPersonalization = tcfPersonalization;
        }
        cmpAdsGranted = cmpAdStorage && tcfPurpose1 && tcfGoogleVendor;
    }

    function readTcfAds(data, success) {
        if (!success || !data || data.gdprApplies !== true) {
            if (data && data.gdprApplies === false) {
                clearCmpAdSignals();
            }
            return;
        }
        var consents = data.purpose && data.purpose.consents;
        var legitimate = data.purpose && data.purpose.legitimateInterests;
        var vendors = data.vendor && data.vendor.consents;
        tcfPurpose1 = tcfFlag(consents, 1);
        tcfPurpose3 = tcfFlag(consents, 3);
        tcfPurpose4 = tcfFlag(consents, 4);
        tcfPurpose7 = tcfFlag(consents, 7);
        tcfPurpose7LI = tcfFlag(legitimate, 7);
        tcfGoogleVendor = vendors ? tcfFlag(vendors, 755) : tcfPurpose1;
        syncCmpAdSignals(null);
    }

    function readCmpAds() {
        if (!window.googlefc || typeof googlefc.getGoogleConsentModeValues !== "function") {
            return;
        }
        var values = googlefc.getGoogleConsentModeValues();
        if (!values) {
            return;
        }
        if (
            purposeUnknown(values.adStoragePurposeConsentStatus) &&
            purposeUnknown(values.adUserDataPurposeConsentStatus) &&
            purposeUnknown(values.adPersonalizationPurposeConsentStatus)
        ) {
            return;
        }
        cmpConsentModeReady = true;
        syncCmpAdSignals(values);
    }

    function applyCmpAds() {
        var choice = stored();
        var hadAds = !!window.__makarovaAdSense;
        applyScripts(choice);
        if (hadAds && !adsAllowed(choice)) {
            location.reload();
            return;
        }
        if (root) {
            paint();
        }
    }

    function settleCmp(applies) {
        gdprApplies = applies;
        cmpReady = true;
        cmpFailed = false;
        applyCmpAds();
    }

    function markCmpFailed() {
        if (cmpReady || cmpFailed) {
            return;
        }
        var hadAds = !!window.__makarovaAdSense;
        cmpFailed = true;
        gdprApplies = null;
        clearCmpAdSignals();
        applyScripts(stored());
        if (hadAds) {
            location.reload();
            return;
        }
        if (root) {
            paint();
        }
    }

    function loadCMP() {
        if (isPrivacyPage() || window.__makarovaCMP) {
            return;
        }
        window.__makarovaCMP = true;
        window.googlefc = window.googlefc || {};
        window.googlefc.callbackQueue = window.googlefc.callbackQueue || [];
        googlefc.callbackQueue.push({
            CONSENT_API_READY: function () {
                if (typeof window.__tcfapi !== "function") {
                    markCmpFailed();
                    return;
                }
                window.__tcfapi("addEventListener", 2, function (data, success) {
                    if (!success || !data) {
                        return;
                    }
                    if (data.gdprApplies !== true && data.gdprApplies !== false) {
                        return;
                    }
                    if (data.eventStatus === "tcloaded" || data.eventStatus === "useractioncomplete" || data.gdprApplies === false) {
                        readTcfAds(data, success);
                        settleCmp(data.gdprApplies === true);
                    }
                });
                window.__tcfapi("getTCData", 2, function (data, success) {
                    if (!success || !data) {
                        return;
                    }
                    if (data.gdprApplies !== true && data.gdprApplies !== false) {
                        return;
                    }
                    readTcfAds(data, success);
                    settleCmp(data.gdprApplies === true);
                });
            }
        });
        googlefc.callbackQueue.push({
            CONSENT_MODE_DATA_READY: function () {
                readCmpAds();
                applyCmpAds();
            }
        });
        googlefc.callbackQueue.push({
            CONSENT_DATA_READY: function () {
                if (typeof window.__tcfapi === "function") {
                    window.__tcfapi("getTCData", 2, function (data, success) {
                        readTcfAds(data, success);
                        readCmpAds();
                        applyCmpAds();
                    });
                    return;
                }
                readCmpAds();
                applyCmpAds();
            }
        });
        var script = document.createElement("script");
        script.async = true;
        script.src = "https://fundingchoicesmessages.google.com/i/" + CMP_PUB + "?ers=1";
        script.onerror = markCmpFailed;
        document.head.appendChild(script);
        window.setTimeout(function () {
            if (!cmpReady) {
                markCmpFailed();
            }
        }, CMP_WAIT_MS);
    }

    function startBanner() {
        document.querySelectorAll(".js-cookie-settings").forEach(function (link) {
            link.addEventListener("click", openCookieSettings);
        });
        if (!stored()) {
            show("main");
        }
    }

    if (typeof window.gtag !== "function") {
        consentDefault();
    }
    loadCMP();
    if (stored()) {
        applyScripts(stored());
    }

    if (document.readyState === "loading") {
        document.addEventListener("DOMContentLoaded", startBanner);
    } else {
        startBanner();
    }
})();
