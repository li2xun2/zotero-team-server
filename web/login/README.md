# Team login page

![Login page preview](preview.png)

这是 `zotero-team-server` 的品牌化登录页模板，独立于 ZotPrime dataserver：

```text
web/login/
  index.html   # 页面结构
  styles.css   # 响应式视觉样式
  config.js    # 认证端点和品牌文案
  app.js       # 表单提交、SSO 跳转、密码显隐
```

## 当前事实

当前团队部署里的 ZotPrime dataserver 根路径和 `/login` 只返回：

```text
Nothing to see here.
```

它没有 Web 登录界面。Zotero 桌面客户端用的是 Zotero 同步账号/API。因此这个页面是**前端登录模板**，不是已经接上 authentication 的成品。它需要同源认证后端才能真正登录。

## 接入方式

登录页默认发：

```http
POST /api/auth/login
Content-Type: application/json

{"username":"...","password":"...","remember":true}
```

这对应 ZotPrime2 风格的 portal 登录流程。不同版本的 portal 可能需要不同字段、CSRF token 或返回格式；请以你部署的 portal 代码为准。

1. 把 `web/login/` 部署到与认证 API 相同的 origin（例如 `https://<COMPANY_DOMAIN>/login/`）。
2. 修改 `config.js`：
   - `authEndpoint`：实际登录接口；
   - `authFormat`：`json` 或 `form`；
   - `showSSO`、`ssoEndpoint`：使用 OIDC/SSO 时开启；
   - `teamName`、`supportText`：团队品牌文案。
3. 认证成功后页面会跳到 `redirectPath`，或安全的 `?next=/...`。
4. 测试登录、错误提示、session cookie、退出和权限跳转。

如果认证后端是 SSO/OIDC，把 `showSSO` 设为 `true`，把密码表单关闭：

```js
showSSO: true,
showPasswordField: false,
ssoEndpoint: "/oauth2/start?rd=/"
```

## 重要安全约束

- 不要把密码、token 或 session cookie 写进 `localStorage`。
- 不要在页面里写死账号密码。
- 登录页和认证 API 应同源，或明确配置 cookie/CORS。
- 生产环境使用 HTTPS。
- 对登录接口做速率限制、CSRF 防护和审计。
- 不要把 ZotPrime dataserver 的 `8480` 或数据库/存储端口直接暴露到公网。

## 预览

在 `web/login` 目录运行本地静态服务器：

```bash
python -m http.server 8080
```

打开 `http://127.0.0.1:8080/` 只能预览视觉和表单校验；没有认证后端时提交会显示网络/接口错误，这是预期行为。
