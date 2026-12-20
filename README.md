# Zotero Team Server

面向课题组、科研团队和科研公司的自部署 Zotero 协作与 AI 研究流程参考方案。

本仓库提供**架构、部署清单、团队 skills、MCP 方案和数据治理模板**，不是 Zotero / ZotPrime 的官方发行版，也不打包服务端或客户端二进制。实际部署请按上游项目进行，并把公司域名、凭据、数据库和数据放在私有环境。

个人使用请看 [zotero-mcp-personal](https://github.com/li2xun2/zotero-mcp-personal)。

## 团队版要解决的问题

- 文献题录、PDF 和笔记由公司/课题组统一保存；
- 多个成员共享一个团队文献库，而不是各自维护一份；
- 管理员控制成员、只读/可写权限和共享集合；
- AI 可以通过 MCP 检索、阅读、写笔记和核对引用；
- 有备份、恢复、升级、审计和数据治理方案。

## 参考架构

```text
团队成员工作站
  Zotero 客户端/受管客户端
    ├─ 本地 LLM-for-Zotero MCP（推荐，按人隔离）
    └─ 本地缓存：PDF、笔记、阅读状态

            HTTPS / TLS
                  │
        反向代理 / 网关（SSO、审计）
                  │
        Zotero Team Server（公司内网）
          ├─ ZotPrime dataserver（Zotero API）
          ├─ 数据库（MariaDB/PostgreSQL）
          ├─ MinIO / WebDAV（附件）
          ├─ Elasticsearch / Redis / Memcached
          └─ 备份与对象存储
```

> 官方 Zotero 客户端默认把元数据同步到 zotero.org。若要求团队题录也进入公司服务器，需要 ZotPrime 配套客户端或受管客户端配置；这是团队版区别于个人版的关键。

## 推荐部署顺序

1. 准备公司服务器/私有网络、域名、TLS 和反向代理；
2. 部署上游 ZotPrime 服务端（dataserver、数据库、MinIO/WebDAV、缓存）；
3. 创建团队管理员、成员和共享群组；先建 `AI文献调研` 和 `待审` 集合；
4. 分发团队 Zotero 客户端/配置，成员连接到公司服务器；
5. 每台工作站配置本地 LLM-for-Zotero MCP；
6. 同步团队 skills，使用统一科研论文流程；
7. 验证备份、恢复、权限、离网访问和 AI 数据边界。

详细清单见 [`docs/deploy.md`](docs/deploy.md)，架构见 [`docs/architecture.md`](docs/architecture.md)。

## 服务端控制台

团队版使用 **ZotPrime Admin** 作为服务端控制台：

- 创建 Zotero 账号；
- 禁用/启用/删除账号；
- 创建群组；
- 添加/移除群组成员；
- 分配群组角色 `admin` / `member`；
- 管理存储配额。

普通成员只在 Zotero 客户端登录；账号和团队角色由服务端控制台管理。客户端登录窗只负责认证，不负责选择角色。

控制台登录页和 2FA 页的品牌化主题在 [`web/admin-login/`](web/admin-login/)；启用方式、初始登录、2FA、角色模型和排错见 [`docs/admin-console.md`](docs/admin-console.md)。

## MCP 品类

按能力分类，不按客户端重复造服务器；详见 [`docs/mcp-categories.md`](docs/mcp-categories.md)。

## MCP：两种可选模式

### 推荐：每台工作站本地 MCP

```text
Zotero 客户端
  └─ LLM-for-Zotero 本地 MCP（127.0.0.1）
       └─ 同步到公司 Zotero 服务器
```

- 每个成员使用自己的本地 bearer token；
- 不把 MCP 端点暴露到公司外；
- 不需要给所有成员共享一个高权限 token；
- 数据仍通过 ZotPrime 进入公司服务器。

### 可选：团队中央 MCP

```text
AI 客户端 → 团队 MCP 服务（鉴权） → Zotero Web API → ZotPrime
```

适合需要统一入口、集中审计或服务器型 Agent 的场景。它需要单独的服务端 MCP、API key、OIDC/SSO、读写权限和审计；当前插件内置 MCP 不是团队中央 MCP，不能直接把某个成员的 `127.0.0.1:52777` 当成团队服务。

参见 [`docs/team-mcp.md`](docs/team-mcp.md)。

## Web 登录页

团队仓库提供一个品牌化登录页模板：

```text
web/login/
  index.html
  styles.css
  config.js
  app.js
  README.md
```

它和当前 ZotPrime dataserver 的 API 区分开：dataserver 的 `/login` 目前只返回 `Nothing to see here.`，没有现成 Web 登录界面。该模板需要同源的 ZotPrime2 portal 或自定义认证网关才能真正登录。接入方式和安全约束见 [`web/login/README.md`](web/login/README.md)。

![Zotero Team Server login preview](web/login/preview.png)

## 客户端登录窗

团队版还需要受管 Zotero 客户端配合。自定义客户端里的登录窗补丁在：

```text
client/login-ui/
  loginDialog.xhtml
  loginDialog.css
  loginDialog.js
  README.md
```

它把客户端中原本两个 `Services.prompt.prompt` 原生输入框替换为完整的 XUL/HTML 登录窗口，保留原有 `startLoginSession` / `checkLoginSession` 认证链路。接入方式和打包步骤见 [`client/login-ui/README.md`](client/login-ui/README.md)。

## 全文优先

文献归类完成不等于全文齐全。进入阅读和写作前，必须做一次 `hasPdf:false` 审计：

- 已用 MCP 的 `library_search` / `library_import` 支持审计与挂载；
- 缺失 PDF 按“Zotero Find Available PDF → 出版社 OA → Unpaywall/OpenAlex → arXiv → 作者/机构库 → 会议官网 → 图书馆”的顺序查找；
- 找到后挂到原条目，不重复创建题录；
- 确认无法合法获取时，才提出同方向替代论文，并人工确认。

流程见 [`docs/fulltext-acquisition.md`](docs/fulltext-acquisition.md)，Agent 规则见 [`skills/full-text-acquisition.md`](skills/full-text-acquisition.md)。

## 团队工作流

1. 团队负责人确定研究问题、目标会议和贡献；
2. 成员用 `literature_search` 检索 OpenAlex / arXiv / Europe PMC；
3. 先出候选表，团队去重、讨论、确认；
4. 导入团队库的 `待审` 或指定主题集合；
5. 按主题分类，加 `AI调研`、`状态`、`年份`、`来源`、`相关性` 标签；
6. 用 `paper_read` 阅读、`note_write` 写笔记；
7. 建立证据表，分节写作，`library_cite` 核对引用；
8. 负责人/审阅者做最终审查。

完整流程见 [`docs/research-paper-workflow.md`](docs/research-paper-workflow.md)。

## 团队 skills

- [`skills/team-library-ai-workflow.md`](skills/team-library-ai-workflow.md)：团队库检索、候选确认、导入和分类；
- [`skills/paper-writing-workflow.md`](skills/paper-writing-workflow.md)：证据表、分节写作和引用核对。

复制到 Zotero 数据目录的 `llm-for-zotero/skills/`，或运行：

```powershell
.\scripts\sync_skill.ps1
```

## 插件

测试版本和来源见 [`plugin-versions.json`](plugin-versions.json)。上游插件不随仓库分发。

## 数据治理

团队版必须同时处理：

- Zotero 服务端数据；
- 成员电脑上的缓存；
- 备份和恢复；
- 外部模型 API 的数据流；
- 访问权限、日志和成员离职后的清理。

不能只说“服务器在公司”，就认为所有数据都没有离开公司。详见 [`docs/data-governance.md`](docs/data-governance.md)。

## 安全

- 不提交真实 token、API key、数据库、Zotero profile、公司域名、内网 IP 或成员数据；
- 不把 MCP、WebDAV 或数据库直接暴露到公网；
- 团队中央 MCP 必须有独立鉴权，不能共享个人 token；
- 定期测试恢复，而不是只做备份。

## 已知兼容问题：Zotero 10 `lastRead`

Zotero 10 会在 My Library 的 PDF 附件上传 JSON 中写入 `lastRead`，而 ZotPrime 3.2.0 自带 dataserver 会以 `Invalid property 'lastRead'` 拒绝。该问题表现为反复 400、`Made no progress during upload`。

服务端已回移植上游 `lastRead` 支持：增加 `itemAttachments.lastRead` 列、模型保存/校验/返回，并恢复客户端原始上传逻辑。详见 [`docs/lastread-compat.md`](docs/lastread-compat.md) 和 [`server-patches/lastread/`](server-patches/lastread/)。

## 上游与许可

本仓库内容使用 MIT License。Zotero、ZotPrime 和插件遵循各自上游许可；本仓库不重新分发第三方二进制。详见 [`UPSTREAM.md`](UPSTREAM.md)。
