# 校园课程地图导览系统

单页 HTML 网站，双击 `index.html` 即可运行，无需安装依赖、无需服务器。

## 启动说明（交付准备）
1. 安装：无需安装任何依赖或包管理器；把仓库文件整体复制到本机任意目录即可。
2. 配置：无配置文件、无密钥、无环境变量；AI 润色如需接入，可在页面「请假 → ⚙ 配置」填入接口地址、模型名和 Key（仅存本机浏览器 localStorage，不写入仓库）。
3. 启动：用 Chrome 或 Edge 双击打开 `index.html`；选身份（学生/老师）进入。示例课表可在学生端「我的课表 → 恢复示例数据」重置。
4. 停止：直接关闭浏览器标签页即可，无后台进程。

## 运行
双击 `index.html` 即可运行（推荐 Chrome/Edge，离线可用、无需服务器）；进入后先选身份，示例课表可在「我的课表 → 恢复示例数据」重置。

## 交付自测
交付前运行 `python scripts/gate.py` 确认 G1–G4 全绿；源码打包只含纳入 git 的文件。

## 检查与质量门禁（harness）
过程约束见 `AGENTS.md`。改动完成后运行一条命令跑完全部检查：

```
python scripts/gate.py
```

它依次检查：G1 改动范围（R1/R2）→ G2 冒烟测试 → G3 契约测试 → G4 密钥扫描。
任一项失败即以非 0 状态退出；不得通过改门禁脚本或删检查项来通过。

单独检查改动范围：`python scripts/check_scope.py`（加 `--staged` 只查暂存区）。

## 安装提交前钩子（只需一次）
把仓库自带的钩子脚本复制到 git 的钩子目录：

- Windows（PowerShell，在仓库根目录执行）：
  ```
  Copy-Item scripts\pre-commit.hook .git\hooks\pre-commit -Force
  ```
- macOS / Linux：
  ```
  cp scripts/pre-commit.hook .git/hooks/pre-commit
  ```

安装后每次 `git commit` 会自动先查改动范围、再跑质量门禁；任一不过则取消提交。
如需临时跳过（不推荐）：`git commit --no-verify`。

## 目录说明
- `index.html`：产品本体（原生 HTML/CSS/JS）
- `docs/`：接口约定（`api.md`、`contract.md`）与工具边界（`tools.md`）
- `tests/`：冒烟测试、契约测试
- `tools/`：本地材料检索工具
- `logs/`：工具调用记录
- `scripts/`：改动范围检查、质量门禁、钩子脚本（受 R2 保护，不可随意改）
- `AGENTS.md`：对人和助手生效的规则
