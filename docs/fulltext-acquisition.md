# 全文优先：补齐缺失 PDF 的标准流程

“有元数据”不等于“有全文”。分类完成后，必须逐篇检查 PDF 是否存在且真实可读。本文给出团队版和本地 Zotero 都可使用的全文补齐 SOP。

## 1. 覆盖率审计

使用 `library_search` 的 `hasPdf:false` 过滤，按集合统计：

```json
{
  "entity": "items",
  "mode": "list",
  "filters": {
    "hasPdf": false,
    "collectionId": "<COLLECTION_ID>"
  },
  "libraryID": "<TARGET_LIBRARY_ID>",
  "limit": 100
}
```

覆盖率的定义应是：

```text
有可验证 PDF 的条目数 / 目标集合条目总数
```

不要只看附件数量：HTML landing page、摘要页、损坏 PDF 都不算全文。

## 2. 为什么 DOI/元数据导入后没有 PDF

- DOI/arXiv 导入通常只创建题录，不自动下载全文。
- 出版社需要订阅或单独获取。
- 自动导入失败后手工补元数据，并不会补上 PDF。
- 开放获取版本可能只在作者主页、机构库或预印本平台。

## 3. 查找顺序

1. Zotero 右键 **Find Available PDF**
2. 出版社开放获取 PDF
3. Unpaywall
4. OpenAlex `best_oa_location` / `locations[].pdf_url`
5. arXiv（核对标题、作者、年份）
6. Semantic Scholar / Europe PMC（视领域）
7. 作者主页、机构知识库
8. 会议官方 proceedings
9. 学校图书馆订阅、馆际互借

只使用合法渠道；不要使用绕过付费墙或未授权镜像。作者公开版本、作者接受稿和预印本应记录版本来源。

## 4. 按 DOI 查询的接口

```text
Unpaywall:  https://api.unpaywall.org/v2/<DOI>?email=<EMAIL>
OpenAlex:   https://api.openalex.org/works/doi:<DOI>
Semantic:   https://api.semanticscholar.org/graph/v1/paper/DOI:<DOI>?fields=title,openAccessPdf,externalIds
```

`<EMAIL>` 使用项目配置中的联系邮箱，不要写进公开仓库。

## 5. 挂载到原条目

找到合法 PDF 后，用 Zotero 的附件 API 挂到已有父条目：

```js
(async () => {
  const parent = await Zotero.Items.getAsync(<EXISTING_PARENT_ITEM_ID>);
  if (!parent) throw new Error("parent not found");
  const att = await Zotero.Attachments.importFromFile({
    file: "<LOCAL_PDF_PATH>",
    parentItemID: <EXISTING_PARENT_ITEM_ID>
  });
  env.recordCreatedItem(att);
  return "attached";
})()
```

不要用 `library_import(kind=files)` 把文件挂到已有父条目：在当前插件里它会新建独立条目，而不是创建子附件。

关键点：

- 必须用 `Zotero.Items.getAsync()` 加载父条目；
- 必须挂到已有父条目，不重复创建题录；
- 导入前核对标题、作者、年份、DOI；
- 导入后检查 PDF 是正文，不是摘要页或 landing page；
- 用 `library_read` 的 `attachments` section 确认父子关系。

## 6. 验证和标注

- PDF 文件有效、页数合理；
- 标题和 DOI/arXiv ID 匹配；
- 对需要研究排版、配图、实验设计的论文，用 `paper_read` 的 `figures` 或 `visual` 检查图表和版式；
- 给新附件所在条目加 `PDF:有`、`来源:*`、`版本:*` 标签；
- 没找到的保留 `PDF:缺` / `状态:待补全文`，不要静默当作已补齐。

## 7. 找不到时的替代规则

只有确认没有合法全文后，才提出替代论文，并且需要人工确认。替代候选应满足：

- 同一研究问题或方法；
- 同领域、相近档次；
- 有可验证完整 PDF；
- 年份和贡献能支撑当前综述/论文需要。

不要自动替换，不要为了覆盖率把不相关论文塞进集合。

## 8. 建议的覆盖率目标

- 进入正式阅读/写作前：目标集合全文覆盖率至少 80%；
- 核心引用论文：优先达到 100%；
- 只准备读摘要用于背景的条目：可以单独标记，不混入核心证据库。
