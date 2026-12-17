# KWIN 原始文档归档

此目录保存文章原始 DOCX。生成网页时读取原稿，保留原稿内容。

运行 `python3 tools/check_article_sources.py` 可查看原稿是否齐全和已有文件的 SHA-256。命令请在项目根目录运行。

当前已归档 `meo-ban-ca.docx` 和 `khung-gio-vang-san-hu.docx`。其余页面的 HTML 已存在，原始 DOCX 仍需从原始内容来源补齐。HTML 可供恢复网页内容，无法还原原始文档的全部格式、批注与编辑备注。

请将确认属于 KWIN 的原稿按页面 slug 命名后放入此目录，首页命名为 `kwin.docx`。不要使用其他品牌的同名文档替代。补齐后先备份现有发布文件，再运行 `python3 tools/build_site.py` 重新生成主站。该脚本会在缺少原稿时提前停止。
