/* Zotero client login dialog for the self-hosted team server. */
window.ZoteroLoginDialog = {
  io: null,
  form: null,
  username: null,
  password: null,
  error: null,
  submit: null,
  toggle: null,
  cancel: null,

  init() {
    this.io = (window.arguments && window.arguments[0]) || {};
    this.io.accepted = false;
    this.io.username = this.io.username || "";
    this.io.password = "";

    this.form = document.getElementById("login-form");
    this.username = document.getElementById("username");
    this.password = document.getElementById("password");
    this.error = document.getElementById("error");
    this.submit = document.getElementById("submit");
    this.toggle = document.getElementById("toggle-password");
    this.cancel = document.getElementById("cancel");

    if (!this.form || !this.username || !this.password) {
      window.close();
      return;
    }

    this.username.value = this.io.username || "";
    this.username.focus();

    this.form.addEventListener("submit", (event) => {
      event.preventDefault();
      this.submitForm();
    });

    this.toggle.addEventListener("click", () => {
      const hidden = this.password.type === "password";
      this.password.type = hidden ? "text" : "password";
      this.toggle.textContent = hidden ? "隐藏" : "显示";
      this.password.focus();
    });

    if (this.cancel) {
      this.cancel.addEventListener("click", () => this.cancelLogin());
    }

    window.addEventListener("keydown", (event) => {
      if (event.key === "Escape") {
        event.preventDefault();
        this.cancelLogin();
      }
    });

    this.username.addEventListener("input", () => this.clearError());
    this.password.addEventListener("input", () => this.clearError());
  },

  showError(message) {
    if (!this.error) return;
    this.error.textContent = message;
    this.error.style.display = "block";
  },

  clearError() {
    if (!this.error) return;
    this.error.style.display = "none";
    this.error.textContent = "";
  },

  submitForm() {
    this.clearError();

    const username = this.username.value.trim();
    const password = this.password.value;

    if (!username) {
      this.showError("请输入用户名或邮箱。");
      this.username.focus();
      return;
    }
    if (!password) {
      this.showError("请输入密码。");
      this.password.focus();
      return;
    }

    this.io.username = username;
    this.io.password = password;
    this.io.accepted = true;

    if (this.submit) this.submit.disabled = true;
    window.close();
  },

  cancelLogin() {
    this.io.accepted = false;
    this.io.password = "";
    window.close();
  }
};
