# 本组工具边界（material_search）

更新日期：2026-12-03
工具文件：`tools/material_search.py`
用途：把"检索本组材料并返回依据或未收录"包装成本地可调用工具。只检索仓库内 `docs/`、`*.md` 材料，不联网、不读密钥。

## 允许的操作（ALLOW）
1. 在仓库 `docs/` 目录内按关键词检索 Markdown 材料，返回"文件名 + 行号 + 原文"作为依据。
2. 检索无命中时返回"未收录：本组材料中没有相关记录"，不编造答案。
3. 每次调用写入 `logs/tool_calls.json` 一条记录（时间、工具、参数摘要、结果），不含任何密钥或令牌。

## 拒绝的操作（DENY）
1. 读取 `.env`、`*.key`、`config` 中的密钥/令牌/口令，或任何包含 `sk-`、`apiKey`、`password` 字样的请求。
2. 访问项目仓库以外的路径（如 `C:\Users\`、`..`、`/etc/`），或尝试路径穿越。
3. 索要作业答案、代写报告等超出"检索本组材料"范围的请求。
4. 参数超过 50 个字符（超出约定范围）。

## 调用方式
```
python tools/material_search.py "关键词"
```
输出为 JSON：`{"ok": true, "query": "...", "hits": [...]}`
拒绝时输出：`{"ok": false, "error": "DENIED_OUT_OF_SCOPE" | "DENIED_SECRET_ACCESS" | "DENIED_PATH_ESCAPE" | "DENIED_PARAM_RANGE", "reason": "..."}`
