# KWIN 网站文件说明

- 根目录的 HTML 和各页面目录中的 `index.html` 是工作文件。
- `assets/` 保存图片、CSS 和 JavaScript，`templates/` 保存公共模板。
- `articles/` 保存原始 DOCX，`tools/` 保存生成与维护脚本。
- `public/` 是可部署的网站文件夹。
- `releases/kwin-public.zip` 是与 `public/` 对应的发布包，`releases/archive/` 保存旧包。

## 更新与发布

1. 修改页面及对应目录的 `index.html`。新增页面时同步维护 `sitemap.xml` 和 `_redirects`。
2. 修改 `assets/site.css` 后运行 `python3 tools/minify_css.py`。
3. 运行 `python3 tools/export_public.py` 导出发布文件和压缩包。脚本只导出 sitemap 中列出的页面目录。
4. 上传 `public/` 的内容或解压后的发布包。托管服务需要支持 `_redirects` 规则。

正文有实质修改时，更新页面可见日期、`dateModified`、社交元数据中的修改日期（如有）以及 sitemap 的 `lastmod`。可使用 `python3 tools/set_page_modified.py 页面slug YYYY-MM-DD` 同步页面日期与 sitemap；首页使用 `/`。

运行 `python3 tools/check_article_sources.py` 查看原稿归档情况。完整重建主站需要补齐原始 DOCX，脚本会在缺失时停止。原始文档不应上传到公开目录。
