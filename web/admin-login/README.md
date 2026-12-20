# ZotPrime Admin login theme

![Admin login preview](preview.png)

这是 ZotPrime Admin 服务端控制台的登录页和 2FA 页主题，替换服务端控制台的原生 Blade 视图。它不是 Zotero 客户端登录窗，也不是 `web/login/` 的团队门户模板。

## 文件

```text
login.blade.php   # /login
2fa.blade.php     # /2fa
admin-login.css   # 共用样式
```

保留的原有逻辑：

- `@csrf`
- `username` / `password` 表单字段
- `website` 蜜罐字段
- Laravel 错误消息
- `route('login')` 和 `route('2fa')`
- 2FA 的 QR、secret 和 6 位 code 字段

## 安装到 ZotPrime Admin 容器

将文件放到服务器上，例如：

```text
./admin-custom/login.blade.php
./admin-custom/2fa.blade.php
./admin-custom/admin-login.css
```

在 ZotPrime 的 `docker-compose.yml` 中为 `zotprime-admin` 增加只读挂载：

```yaml
    volumes:
      - /etc/localtime:/etc/localtime:ro
      - admin-data:/var/lib/admin-data
      - ./admin-custom/login.blade.php:/var/www/html/resources/views/auth/login.blade.php:ro
      - ./admin-custom/2fa.blade.php:/var/www/html/resources/views/auth/2fa.blade.php:ro
      - ./admin-custom/admin-login.css:/var/www/html/public/css/admin-login.css:ro
```

不要覆盖整个 `resources/views` 目录；只挂载这两个视图，避免破坏其他后台页面。

重启并清理编译视图：

```bash
docker compose --profile admin up -d --no-deps --force-recreate zotprime-admin
docker exec zotprime-zotprime-admin-1 php artisan view:clear
```

如果当前 ZotPrime 栈的已有容器不是由这份 compose 管理的，不要执行不带 `--no-deps` 的全量 `up`，以免触发依赖容器名称冲突。

## 验证

1. 打开 `http://<ZOTERO_SERVER_HOST>:<ADMIN_PORT>/login`
2. 应看到新登录页，密码框有显示/隐藏按钮
3. `/css/admin-login.css` 返回 200
4. 输错账号/密码时，原有错误消息应出现
5. 登录后进入 2FA 页面，QR/secret/6 位 code 流程正常
6. 2FA 页面样式应与登录页一致

## 安全说明

- 不要修改或移除 CSRF、蜜罐、限速和 2FA 逻辑。
- 不要把服务端管理员密码、2FA secret、API super token 写进页面。
- 控制台只应在局域网或 VPN 中访问，并限制管理员权限。
- 这些 Blade 文件只改变界面，不改变认证授权行为。
