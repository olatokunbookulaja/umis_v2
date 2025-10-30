// umis/static/js/csrf.js
(function (global) {
  function getCookie(name) {
    if (!document.cookie) return null;
    const cookies = document.cookie.split(";").map(c => c.trim());
    for (const c of cookies) {
      if (c.startsWith(name + "=")) {
        return decodeURIComponent(c.substring(name.length + 1));
      }
    }
    return null;
  }

  const CSRF_COOKIE_NAME = "csrftoken";

  async function csrfFetch(url, options = {}) {
    const opts = { ...options };
    opts.headers = opts.headers || {};
    // Default JSON header if body is a plain object
    if (opts.body && typeof opts.body === "object" && !(opts.body instanceof FormData)) {
      opts.headers["Content-Type"] = opts.headers["Content-Type"] || "application/json";
      opts.body = JSON.stringify(opts.body);
    }
    // Add CSRF for unsafe methods
    const method = (opts.method || "GET").toUpperCase();
    const unsafe = ["POST", "PUT", "PATCH", "DELETE"].includes(method);
    if (unsafe) {
      const token = getCookie(CSRF_COOKIE_NAME);
      if (token) opts.headers["X-CSRFToken"] = token;
    }
    return fetch(url, opts);
  }

  global.csrfFetch = csrfFetch;
})(window);
