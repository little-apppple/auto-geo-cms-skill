# 依赖检测与逐一授权

## 检测顺序

1. 读取连接器状态：用 `ToolSearch` 加载 `list_installed_plugins`，再用 `DeferExecuteTool` 调用。
   关注 `github`、`ima-mcp`、`edgeone-pages` 三项的 `enabled`、`status`、`bound`。
2. 组装 JSON 传给脚本：
   ```json
   {"github":{"status":"connected"},"ima":{"status":"disabled"},"edgeone-pages":{"status":"connected"}}
   ```
3. 运行（带 `--fix` 自动安装可自动补齐项）：
   ```bash
   python scripts/check_deps.py --config .geo-cms/config.json --connectors - --check-feed --strict --fix
   ```
   `--fix` 自动执行：EdgeOne CLI 安装/升级（`npm install -g edgeone@latest`）、
   站点依赖缺失时 `npm install`。结果在 `autoInstalled` 回报，失败时 `nextActions` 给手动指引。
4. 按输出 `blockers` 与 `nextActions` 逐项处理，每处理一项立即重跑检测。
   `node`/`npm`/`git` 缺失按报告中的 `winget`（Windows）或包管理器命令安装，
   agent 在用户同意后代为执行后重测。

## 自动安装边界（硬约束 5 的落地）

| 项 | 自动安装 | 说明 |
|----|----------|------|
| EdgeOne CLI | ✅ `--fix` 自动 | npm 全局安装/升级，无需授权 |
| 站点 npm 依赖 | ✅ `--fix` 自动 | package.json 存在且 node_modules 缺失时执行 |
| node/npm/git | ⚠️ 半自动 | 给出 winget/包管理器命令，用户同意后 agent 代执行 |
| GitHub/ima/EdgeOne 连接器 | ❌ 永不自动 | 启用与 OAuth 授权必须由用户本人在加号菜单完成 |
| ima API Key | ❌ 永不自动 | 用户本人去 ima.qq.com/agent-interface 获取并写入 ~/.config/ima/ |
| 外部技能（frontend / design-taste-zh / tc-ui-ux-pro-max 等设计技能） | ✅ agent 自动 | 用 `search_and_install_skills` 查找安装，无需逐项确认；初建与改版前都要确保在位 |

## 脚本检测内容

| 类别 | 检测项 | 说明 |
|------|--------|------|
| 本地工具 | python、node、npm、git | `which` 加版本探测，缺失给出安装动作 |
| 部署 CLI | edgeone | 提示版本需 ≥ 1.2.30，安装命令 `npm install -g edgeone@latest` |
| ima 凭证 | 环境变量或 `~/.config/ima/` | 只判断存在性，绝不打印密钥 |
| 连接器 | github、ima、edgeone-pages | 由 agent 传入状态，脚本不猜 |
| 配置 | `config.capabilities` 四类能力 | 缺项记为 `capabilities-unresolved` |
| 规则源 | `config.specs.feedUrl` | `--check-feed` 时探测可达性并记录版本与规则数 |

## 逐一授权话术

一次只问一项，用户完成后重测。推荐用 `AskUserQuestion` 给两个选项：
「我已完成授权，重新检测」与「先看具体步骤」。

### GitHub

1. 在 WorkBuddy 左下角加号中启用 GitHub 连接器并完成授权。
2. 提供仓库 HTTPS 或 SSH 地址。
3. 技能运行 `verify_git.py`，失败时区分 publickey、token、写权限三类原因。

### ima

1. 在 WorkBuddy 左下角加号中启用 ima 连接器。
2. 打开 https://ima.qq.com/agent-interface 获取 Client ID 与 API Key。
3. 写入 `~/.config/ima/client_id` 与 `~/.config/ima/api_key`。
4. 技能重跑凭证检测。密钥禁止写入仓库或日志。

### EdgeOne

1. 在 WorkBuddy 左下角加号中启用 EdgeOne Makers 连接器。
2. 安装或升级 CLI：`npm install -g edgeone@latest`。
3. 所有 edgeone 命令前设置 `PAGES_SOURCE=skills`。
4. 按 `edgeone-pages-deploy` 技能流程选择 China 或 Global 站点，
   浏览器登录或 token 登录。弹窗前先说明用途。
5. `edgeone whoami` 确认账号正确，避免串站。

## 自动补齐与人工授权的分界

| 可自动 | 必须用户操作 |
|--------|--------------|
| npm 安装 CLI、安装技能、生成脚手架、写配置、创建本地目录 | 连接器启用、OAuth、API Key、EdgeOne 登录 |
| 重跑检测、生成授权步骤说明 | 在浏览器中完成注册或授权 |
| 把检测结果写入 `config.capabilities` | 确认依赖映射后进入下一阶段 |

## 失败即停止的条件

- 用户明确拒绝 GitHub、ima 或 EdgeOne 任一必要授权。
- `verify_git.py` 多次循环仍无写权限。
- EdgeOne 登录账号与预期站点不一致且用户无法修正。

## 写入配置示例

```json
"capabilities": {
  "github": {"resolved": "github", "mode": "connector", "checkedAt": "2026-11-24"},
  "kb-export": {"resolved": "ima", "mode": "connector", "checkedAt": "2026-11-24"},
  "geo-optimize": {"resolved": "geo-rules-feed", "mode": "subscription", "checkedAt": "2026-11-24"},
  "deploy": {"resolved": "edgeone-makers", "mode": "connector", "checkedAt": "2026-11-24"},
  "browser-verify": {"resolved": "workbuddy-browser", "mode": "skill", "checkedAt": "2026-11-24"}
}
```
