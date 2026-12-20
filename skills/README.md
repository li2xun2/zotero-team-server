# Team skills

- `team-library-ai-workflow.md`：团队共享库的检索、候选确认、导入、分类和阅读笔记；
- `paper-writing-workflow.md`：基于团队库证据表的写作、引用核对和审稿式修改；
- `full-text-acquisition.md`：全文优先，审计缺失 PDF、查找合法开放获取版本并挂载到原条目。

这些文件可复制到每台工作站 Zotero 数据目录的 `llm-for-zotero/skills/`。运行：

```powershell
.\scripts\sync_skill.ps1 -ZoteroDataDir "<ZOTERO_DATA_DIR>"
```

重启 Zotero 或新开 Agent 会话后生效。

团队写入会同步给其他成员。不要在 skill 中放团队真实库 ID、token 或内部地址；在会话中由用户明确指定。
