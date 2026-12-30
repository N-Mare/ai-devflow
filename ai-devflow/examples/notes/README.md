# 澄笺 · 本地笔记

这个示例把笔记存到当前电脑。标题和正文可以直接编辑，单击标签可用中英文逗号分隔新标签。保存用右上角按钮或 Ctrl+S。手机宽度下从左上角目录切换笔记。

## 启动与停止

在工具包根目录使用 Python 3.9+，只需要标准库和其中的 SQLite。默认仅监听本机环回地址。

```powershell
python -B examples/notes/app.py
```

在浏览器打开终端显示的 [http://127.0.0.1:8765/](http://127.0.0.1:8765/)，按 Ctrl+C 停止服务。请通过这个地址加载页面，直接打开 HTML 无法连接接口。

首次打开会自动创建 `examples/notes/local-data/notes.sqlite3`，并加入六篇合成笔记。端口冲突时可在命令末尾加 `--port 0` 自动选择端口。使用以下命令在新的独立文件中从空白笔记库开始，`--empty` 不会清空已有内容。

```powershell
python -B examples/notes/app.py --empty --db examples/notes/local-data/my-notes.sqlite3 --port 0
```

## 使用范围

- 标题必填，最多 120 字。正文上限 10 万字，每篇最多 12 个标签。侧边栏搜索匹配标题、正文和标签，搜索与标签筛选可叠加。
- 演示面向 **单机、单人、小数据量**。上限为 500 篇，导入、提交和整库备份均限制为 4 MiB。每个请求只在环回地址处理，不加载外站资源。
- 本地数据库和导出文件都是明文。没有账号鉴权，其他本机进程可能读取数据。请使用合成资料，避免录入秘密或上网共享服务。复制整个工具包前移除自己的运行数据。
- 导出得到 UTF-8 JSON。导入按标题、正文和有序标签合并，忽略内容完全相同的记录，不覆盖旧笔记。它用于内容备份，不保留原始编号、版本及编辑时间。格式错误时整批回滚。
- 保存失败不会清空编辑器。浏览器刷新会重新载入已保存的内容。两窗口修改同一篇笔记时，过期提交被拒绝。先复制草稿，再刷新并合并。

## 复验

从工具包根目录执行 `python -B -m unittest discover -s examples/notes -v`。测试启动独立的临时数据库与环回 HTTP 服务，对外网无依赖。

| 编号 | 用户可观察的行为 | 验证入口 |
|---|---|---|
| N1 | 新建后重启服务，内容和标签仍在 | create_persists_across_restart |
| N2 | 旧版本不能覆盖或删除新版本 | edit_conflicts_and_delete |
| N3 | 正常备份可恢复，错误导入不产生部分写入，重复导入不重复创建 | checked_import_is_atomic_and_export_can_restore |
| N4 | 非本地来源、错误主机和简单写请求被拒绝 | reject_foreign_origins_hosts_and_bad_content |
| N5 | 异常标题、正文和标签不会修改已有内容 | validation_leaves_original_intact |
| N6 | 不开放程序文件、数据库或任意路径 | no_filesystem_browsing |
| N7 | 全文与标签按字面子串匹配 | search_content_title_or_tag |
| N8 | 不填写标题时保留正文，Ctrl+S 保存后刷新可见，输入关键词和筛选标签均更新列表 | 浏览器 |
| N9 | 浏览器下载备份，删除一篇、重新导入后只新增一篇 | 浏览器 |
| N10 | 在 390×844 下打开目录、搜索并新建，320×640 下工具栏无横向溢出 | 浏览器视口模拟 |

在已有 Node.js、Playwright 与本地 Edge 的环境可选用 `node examples/notes/smoke.cjs` 复验 N8–N10。脚本默认使用 `python` 和 Windows 标准 Edge 路径，也可用 `PYTHON` 与 `EDGE_PATH` 指定。无需安装这些工具来运行笔记应用或七项 Python 测试。浏览器检查只操作新建的临时库，在系统临时目录留存合成数据与截图供核对。真实手机、异地同步和多人认证不在本次验证范围。
