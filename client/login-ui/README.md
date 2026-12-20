# Zotero client login UI patch

这套文件用于把团队版 Zotero 客户端中“用户名 + 密码”的两个原生 `Services.prompt.prompt` 弹窗，替换成一个完整的登录窗口。

适用范围：**自定义 Zotero 客户端里已经存在自建服务器登录流程**，并且 `preferences_account.js` 使用了类似下面的代码：

```js
let usernameObj = { value: "" };
Services.prompt.prompt(window, "登录...", "请输入用户名或邮箱", usernameObj, null, {});
...
Services.prompt.prompt(window, "登录...", "请输入密码", passwordObj, null, {});
session = await Zotero.Sync.Runner.startLoginSession({ ... });
```

原生 Zotero 的 zotero.org 登录流程不一定有这段代码；不要直接套用到所有客户端版本。

## 文件

```text
loginDialog.xhtml   # XUL 窗口 + HTML 表单
loginDialog.css     # 窗口样式
loginDialog.js      # 表单校验、密码显隐、返回登录信息
```

客户端内路径：

```text
app/omni_extract/chrome/content/zotero/
```

对应 `chrome://zotero/content/...` 资源：

```text
chrome://zotero/content/loginDialog.xhtml
chrome://zotero/content/loginDialog.css
chrome://zotero/content/loginDialog.js
```

## 替换登录调用

在 `preferences_account.js` 的 `linkAccount` 中，把两个 `Services.prompt.prompt` 和 `startLoginSession` 调用替换为：

```js
let loginIO = { username: "", password: "", accepted: false };
window.openDialog(
  "chrome://zotero/content/loginDialog.xhtml",
  "zotero-login-dialog",
  "chrome,modal,centerscreen,resizable=no",
  loginIO
);
if (!loginIO.accepted) { return; }
let username = (loginIO.username || "").trim();
let password = loginIO.password || "";
loginIO.password = "";
if (!username || !password) { return; }
session = await Zotero.Sync.Runner.startLoginSession({
  username: username,
  password: password
});
```

后续保持原来的逻辑：

- `session.sessionToken`
- `_showLoginPending()`
- `session.loginURL` 为空时的 `checkLoginSession` 自建服务器路径
- 登录结果处理、错误提示和会话清理

这个补丁不修改 NAS/ZotPrime 的认证接口。

## 打包进客户端

1. 备份 `app/omni.ja` 和 `preferences_account.js`。
2. 把三个 `loginDialog.*` 文件复制到 `app/omni_extract/chrome/content/zotero/`。
3. 修改 `app/omni_extract/chrome/content/zotero/preferences/preferences_account.js`。
4. 用与你的客户端构建相同的方式重新生成 `app/omni.ja`，或把改动后的文件写回 zip。
5. 重启 Zotero，点击 Sync 的“登录”测试。

如果直接修改的是打包后的 `omni.ja`，不要覆盖原文件前不备份；至少保留一份可以恢复的 `app/omni.ja` 副本。

## 测试点

- [ ] 点击登录能打开自定义窗口
- [ ] 用户名或密码为空时提示
- [ ] 密码默认掩码，显示/隐藏按钮正常
- [ ] 取消后不会创建登录会话
- [ ] 密码错误时客户端仍显示原来的认证错误
- [ ] 正确账号能完成原来的 `startLoginSession` / `checkLoginSession`
- [ ] 回车提交、Escape 取消
- [ ] 不把密码写入日志、localStorage 或配置文件

## 它不是角色选择器

该窗口只做账号认证。Zotero 群组角色、读写权限和共享集合权限由服务端或群组配置决定；登录窗口不提供“管理员/成员/只读”选择。若需要角色化登录，应使用单独的团队门户或 SSO，由后端映射角色。

## 与 Web 登录页的关系

[`web/login/`](../../web/login/) 是团队门户的网页登录模板；本目录的文件是 **Zotero 客户端内**的登录窗口。两者互不替代：

- 改客户端弹窗：修改本目录的 XUL/HTML；
- 改团队门户登录：修改 `web/login/`；
- 如果客户端改走 SSO/外部登录页面，需要同时调整客户端的登录流程。
