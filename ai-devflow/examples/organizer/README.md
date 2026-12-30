# 四份文件的归档与撤销

这是一个 Lite 工作流。运行时只用 Python 3.9+ 标准库，无需联网。它只接受四个子命令，不能指定任意文件夹。

## 从工具包根目录试用

在可信的空白临时目录内生成演示文件。不要在演示过程中并发修改目录。

```powershell
$tool = (Resolve-Path ./examples/organizer/organizer.py).Path
$demo = New-Item -ItemType Directory -Path (Join-Path ([IO.Path]::GetTempPath()) ([guid]::NewGuid().ToString()))
Push-Location $demo.FullName
try {
    python -B $tool seed
    python -B $tool preview
    # 确认预览后，分别执行整理和撤销
    python -B $tool apply --confirm
    python -B $tool undo --confirm
} finally {
    Pop-Location
}
```

`seed` 独占创建当前目录下的 `devflow-demo-files` 与四份合成样本。预览列出相对路径，整理后按文稿、表格、记录分类。撤销保留空分类目录。每次实际完成的移动会输出到终端。目录中已存在的其他文件保持原位。临时目录保留以便检查。

## 验收

从工具包根目录执行 `python -B -m unittest discover -s examples/organizer -v`。测试在临时目录内运行。

| 编号 | 预期 | 测试名称后缀 |
|---|---|---|
| O1 | 预览不写入 | preview_does_not_move_anything |
| O2 | 双向移动都需要确认，撤销后原文一致 | reversible_only_after_confirmation |
| O3 | 最后一项有冲突时，第一项也不动 | conflict_stops_before_first_move |
| O4 | 保护被修改的样本和外来文件 | modified_demo_and_unknown_files_are_untouched |
| O5 | 缺少目录标记时停止 | no_marker_no_changes |
| O6 | 拒绝多硬链接的样本 | reject_replacement_by_hard_link |

退出码 2 表示未完成。若某项数据损坏或两处均存在文件，脚本会停止。先人工检查，不要盲目删除。完整步骤间中断后，可以在确认目录内容的前提下重试或撤销；复制过程中断不会自动覆盖任何冲突文件。
