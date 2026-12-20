# MCP categories and team profiles

建议按“能力和数据源”分类，客户端只做配置适配。

| 品类 | 覆盖能力 | 团队版位置 |
|---|---|---|
| Zotero MCP | 团队库检索、读 PDF、笔记、导入、引用 | 每台工作站本地 MCP（推荐）或中央 MCP（可选） |
| Literature search | OpenAlex / arXiv / Europe PMC 发现 | Zotero `literature_search` / Agent 科学文献工具 |
| PDF / extraction | PDF 解析、MinerU | 工作站本地；需要共享时由团队存储管 |
| Writing / citation | 证据表、提纲、分节写作、引用核对 | 本仓库 `skills/` |
| Team gateway | SSO、审计、权限、MCP 入口 | 仅中央 MCP 模式需要，需单独实现 |

## Team profiles

| Profile | MCP | 适用范围 |
|---|---|---|
| Team-local | 每台工作站 `127.0.0.1` | 推荐，权限隔离最清楚 |
| Team-central | 服务端 MCP + OIDC/SSO + API key | 需要统一入口、审计或服务器型 Agent 时 |

不要把个人客户端的 `127.0.0.1:52777` 当作团队服务。团队中央 MCP 是独立服务，需要单独的鉴权、范围控制和数据治理。

## 扩展规则

- 新能力优先作为新品类或新 skill 增加；
- 不按每个 AI 客户端复制 server；
- 不把个人 token 或公司数据放入 skill；
- 共享库写入必须保留候选确认和审阅。
