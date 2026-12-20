# Scripts

- `check_zotero_mcp.py`：检查 Zotero MCP、插件、工具和 PDF contentType；团队库用 `--library-id <TEAM_LIBRARY_ID>`。
- `repair_pdf_content_types.py`：修复 PDF 附件缺失 `contentType` 的问题；先 `--dry-run`。
- `sync_skill.ps1`：把团队 skills 复制到 Zotero 数据目录。

脚本读取本机 Zotero profile，不打印 token。需要 Zotero 正在运行。

```powershell
python .\scripts\check_zotero_mcp.py --library-id <TEAM_LIBRARY_ID>
python .\scripts\repair_pdf_content_types.py --library-id <TEAM_LIBRARY_ID> --dry-run
powershell -ExecutionPolicy Bypass -File .\scripts\sync_skill.ps1
```
