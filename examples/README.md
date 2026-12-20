# Examples

本文档只保存通用占位符配置，不包含真实公司地址、token 或个人路径。

## Local MCP for a team workstation

```json
{
  "mcpServers": {
    "zotero": {
      "url": "http://127.0.0.1:52777/llm-for-zotero/mcp",
      "headers": {
        "Authorization": "Bearer <ZOTERO_MCP_TOKEN>"
      }
    }
  }
}
```

团队中央 MCP 不是这个本地配置。它需要服务端实现、OIDC/SSO、API key、TLS 和审计，参见 [`../docs/team-mcp.md`](../docs/team-mcp.md)。

## Zotero server placeholders

```text
<ZOTERO_SERVER_HOST>
<ZOTERO_SERVER_PORT>
<ZOTERO_TEAM_LIBRARY_ID>
<COMPANY_DOMAIN>
```

不要把真实值提交到仓库。
