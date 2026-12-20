# Team client configuration

团队推荐每台工作站运行 **Zotero + LLM-for-Zotero 本地 MCP**，通过公司 ZotPrime 同步团队库。

统一本地端点示例：

```text
http://127.0.0.1:52777/llm-for-zotero/mcp
```

实际端口以插件设置和本机 profile 为准。不要把本地 MCP 端口暴露到公网。

## Antigravity

将 `zotero` 条目合并到用户目录的 `mcp_config.json`，不要覆盖已有 MCP。token 用本地占位符替换，不要提交。

## T3 Code

把下面的 `mcpServers` 合并到 `~/.t3/userdata/settings.json`：

```json
{
  "mcpServers": {
    "zotero": {
      "url": "http://127.0.0.1:52777/llm-for-zotero/mcp",
      "headers": {
        "Authorization": "Bearer ${ZOTERO_MCP_TOKEN}"
      }
    }
  }
}
```

T3 Code 使用 `${ZOTERO_MCP_TOKEN}` 环境变量，不要把 token 直接写进 settings.json。保存后新开 thread/session。团队局域网访问用 `t3 up --lan`，但 MCP 仍只在本机 loopback。

## DSH

使用 `@deepseek-ai/dsh-mcp-client` 的 `streamable-http` transport，配置同一个本地 URL 和 token 占位符。

## Codex

使用 LLM-for-Zotero 的 MCP 配置安装/更新功能，然后完成 `codex login`。

## MCP mode

- 默认只读：`core,literature`；
- 需要导入、标记或写笔记：`core,literature,write`；
- 切换后需要新开 agent session。

## 安全

- 每个成员使用自己的 token；
- 不共享个人 token；
- 成员离职时撤销 token；
- 不要把团队库路径、token 和数据库写入公开仓库。
