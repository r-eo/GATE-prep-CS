/**
 * study-redirect.js
 * Cleanly redirects legacy study.html links to notes.html while preserving query params.
 */
"use strict";

(function () {
  var target = "notes.html" + (window.location.search || "") + (window.location.hash || "");
  window.location.replace(target);
})();
