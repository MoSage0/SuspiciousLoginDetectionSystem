(function () {
    "use strict";

    function collectFingerprint() {
        var languages = navigator.languages ? navigator.languages.join(",") : "";
        return [
            navigator.userAgent,
            navigator.language,
            languages,
            screen.width + "x" + screen.height,
            screen.colorDepth,
            new Date().getTimezoneOffset(),
            navigator.platform || "",
            navigator.hardwareConcurrency || "",
            navigator.deviceMemory || ""
        ].join("|");
    }

    function hashString(value) {
        var hash = 0;
        var i;
        var chr;

        if (!value.length) {
            return "unknown-device";
        }

        for (i = 0; i < value.length; i += 1) {
            chr = value.charCodeAt(i);
            hash = ((hash << 5) - hash) + chr;
            hash |= 0;
        }

        return Math.abs(hash).toString(16).padStart(8, "0");
    }

    document.addEventListener("DOMContentLoaded", function () {
        var field = document.querySelector("input[name='fingerprint']");
        if (field) {
            field.value = hashString(collectFingerprint());
        }
    });
})();
