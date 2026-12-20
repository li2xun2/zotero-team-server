(() => {
  "use strict";

  const config = window.ZOTERO_TEAM_LOGIN || {};
  const form = document.getElementById("login-form");
  const username = document.getElementById("username");
  const password = document.getElementById("password");
  const passwordRow = password ? password.closest(".input-wrap") : null;
  const toggle = document.getElementById("toggle-password");
  const submit = document.getElementById("submit");
  const label = submit ? submit.querySelector(".button-label") : null;
  const errorBox = document.getElementById("error");
  const ssoWrap = document.getElementById("sso-wrap");
  const ssoButton = document.getElementById("sso");
  const teamName = document.getElementById("team-name");
  const support = document.getElementById("support");
  const remember = document.getElementById("remember");

  if (teamName && config.teamName) teamName.textContent = config.teamName;
  if (support && config.supportText) support.textContent = config.supportText;
  if (ssoWrap && ssoButton) {
    if (config.showSSO && config.ssoEndpoint) {
      ssoWrap.hidden = false;
      ssoButton.addEventListener("click", () => {
        window.location.assign(config.ssoEndpoint);
      });
    }
  }
  if (passwordRow && config.showPasswordField === false) {
    passwordRow.hidden = true;
    if (submit) submit.hidden = true;
  }

  function showError(message) {
    if (!errorBox) return;
    errorBox.textContent = message;
    errorBox.hidden = false;
  }

  function clearError() {
    if (!errorBox) return;
    errorBox.hidden = true;
    errorBox.textContent = "";
  }

  function setBusy(busy) {
    if (!submit) return;
    submit.disabled = busy;
    if (label) label.textContent = busy ? "Signing in…" : "Sign in";
  }

  function safeNextPath() {
    const next = new URLSearchParams(window.location.search).get("next");
    if (next && next.startsWith("/") && !next.startsWith("//")) return next;
    return config.redirectPath || "/";
  }

  if (toggle && password) {
    toggle.addEventListener("click", () => {
      const hidden = password.type === "password";
      password.type = hidden ? "text" : "password";
      toggle.textContent = hidden ? "Hide" : "Show";
      toggle.setAttribute("aria-label", hidden ? "Hide password" : "Show password");
      password.focus();
    });
  }

  if (form) {
    form.addEventListener("input", clearError);
    form.addEventListener("submit", async (event) => {
      event.preventDefault();
      clearError();

      const usernameValue = username ? username.value.trim() : "";
      const passwordValue = password ? password.value : "";

      if (!usernameValue) {
        showError("Enter your username or email.");
        username?.focus();
        return;
      }
      if (config.showPasswordField !== false && !passwordValue) {
        showError("Enter your password.");
        password?.focus();
        return;
      }
      if (!config.authEndpoint) {
        showError("Login endpoint is not configured.");
        return;
      }

      setBusy(true);
      try {
        const payload = {
          username: usernameValue,
          password: passwordValue,
          remember: Boolean(remember?.checked)
        };
        let body;
        const headers = { "Accept": "application/json" };

        if (config.authFormat === "form") {
          body = new URLSearchParams(payload);
          headers["Content-Type"] = "application/x-www-form-urlencoded";
        } else {
          body = JSON.stringify(payload);
          headers["Content-Type"] = "application/json";
        }

        const response = await fetch(config.authEndpoint, {
          method: "POST",
          headers,
          body,
          credentials: "same-origin"
        });

        const contentType = response.headers.get("content-type") || "";
        let data = null;
        if (contentType.includes("application/json")) {
          data = await response.json().catch(() => null);
        }

        if (!response.ok) {
          const message = data?.error || data?.message || data?.detail || `Sign-in failed (${response.status}).`;
          showError(message);
          return;
        }

        window.location.assign(safeNextPath());
      } catch (error) {
        showError("Could not reach the sign-in service. Check your connection or contact your administrator.");
      } finally {
        setBusy(false);
      }
    });
  }
})();
