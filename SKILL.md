---
name: geo-cms
slug: geo-cms
agent_created: true
description: |
  开箱即用的 GEO 官网全流程技能，面向 WorkBuddy。固定技术栈：ima 知识库 + Astro 纯静态构建 + EdgeOne 直接部署 + GitHub 代码库 + GEO 规则订阅站点。
  自动检测依赖并逐一引导授权，检索行业官网案例划分通用模块，按官网名称创建 ima 知识库与模块文件夹，
  引导用户逐模块补全信息，同步内容、订阅 GEO 规则、优化、构建、部署、验收、回库，并可引导设定定时更新任务。
  硬约束：所有上站文本必须走知识库落库回环，规则口径来自订阅源，技能不自行设定 GEO 规则。
  模板设计来源固定为 htmlrev 免费 Astro 模板库，UI 设计与审核委托 frontend / design-taste 技能执行；
  依赖检测缺失项自动安装（CLI、站点 npm 依赖），仅连接器授权必须由用户本人完成。
  支持显式调用命令 /geo-cms 及子命令 update / redesign / review / template / status。
  触发词：geo cms、做官网、官网上线、GEO 官网、知识库同步官网、官网更新、定时更新官网、UI 设计、UI 审核、官网改版、redesign
version: 2.3.0
display_name: "GEO 官网全流程"
displayName: "GEO 官网全流程"
metadata:
  version: 2.3.0
  author: geo-cms
  description_zh: "WorkBuddy 开箱即用官网流水线：依赖检测与自动安装（--fix）、连接器逐一授权（用户本人）、行业案例与模块设计、htmlrev 模板选型、frontend/design-taste UI 设计与审核、ima 建库、内容落库回环、GEO 规则订阅、Astro 静态构建、EdgeOne 部署、浏览器验收、GitHub 回库、定时更新；支持 /geo-cms 显式调用命令"
  changelog:
    "2.3.0": "阶段 0 新增依赖自动安装：check_deps.py --fix 自动安装/升级 EdgeOne CLI、自动执行站点 npm install；node/npm/git 缺失给出 winget/包管理器安装指引；连接器授权仍强制用户本人完成。新增 htmlrev 模板选型（阶段 1 步骤 6）与 UI 设计审核工作流（委托 frontend / design-taste 技能，references/ui-design-review.md）。新增显式调用命令 /geo-cms 及子命令 update / redesign / review / template / status"
    "2.0.0": "升级为开箱即用全套流程：固定 WorkBuddy + ima + Astro + EdgeOne + GitHub 技术栈；新增依赖检测与逐一授权（check_deps.py）、内置 Astro starter 与 init_site.py 一键脚手架、行业案例检索与通用模块设计、按官网命名的 ima 知识库和模块文件夹、module_status.py 进度引导、GEO 规则订阅网站 geo-rules-site 与 fetch_geo_specs.py --subscribe、定时更新引导；sync_kb 与 content_gate 支持模块嵌套目录"
    "1.3.0": "新增硬约束文本落库回环与 content_gate.py 五类门禁"
    "1.2.1": "默认推荐清单、模板保护、提示词收集、构建日志与渐进引导"
    "1.1.0": "收紧职责边界，外部能力委托化与阶段零环境检测"
    "1.0.0": "初始版本"
allowed-tools: Read, Grep, Glob, Bash, WebFetch, WebSearch, Write, Edit, Agent, Skill, AskUserQuestion, ToolSearch, DeferExecuteTool, automation_update
---

# geo-cms v2.0：开箱即用的 GEO 官网全流程

面向 WorkBuddy 的一站式官网流水线。用户只需给行业、公司信息、GitHub 仓库和官网名称，技能负责：
检测依赖并逐项授权、检索行业案例定模块、建 Astro 项目、建 ima 知识库、引导填内容、
订阅 GEO 规则、优化并构建、EdgeOne 部署、验收、回库、配置定时更新。

**技术栈固定，不再做多选**：WorkBuddy 为宿主 agent，ima 为知识库，Astro 为前端 SSG，
EdgeOne Makers 为部署平台，GitHub 为代码库，GEO 规则来自随技能提供的订阅站点。

---

## 硬约束（前置判断，违反即停止）

1. **文本落库回环**：任何上站文本（正文、标题、FAQ、meta、llms.txt、alt、页面文案）
   必须先进 `.geo-cms/inbox/<kbId>/<module>/`，经 `sync_kb.py` 归一化并由 `content_gate.py`
   回读校验通过后才能使用。禁止模型直出写进 `content/` 或模板。
2. **规则权威在订阅源**：GEO 口径来自 `specs.feedUrl` 指向的规则站点（随技能提供 `geo-rules-site/`）。
   技能只缓存与应用规则，不自行拍板规则。可用 GEO 技能或 WebSearch 做补充发现，但不能覆盖订阅源口径。
3. **纯静态产物**：仅 Astro `output: static`，产物为纯静态文件。出现服务端运行时依赖即停止上线。
4. **模板保护**：内置 Astro starter 一经初始化即受保护。非用户明确要求，不删页面/组件/布局/设计，
   只按模板槽位填充内容。每次构建日志标注「模板未动/模板变更」。
5. **逐一授权**：连接器启用、ima API Key、GitHub 授权、EdgeOne 登录必须由用户本人完成。
   技能可以自动安装 CLI、安装技能、生成脚手架、写配置，但不能代用户授权。
6. **不虚构资料**：案例检索、资质、数据、联系方式必须有来源。缺资料就引导用户补，不编造。

---

## 依赖契约（v2 固定来源）

| 依赖 | 固定来源 | 检测方式 | 缺失时动作 |
|------|----------|----------|------------|
| `github` | GitHub 连接器 + git 凭据 | `list_installed_plugins` + `verify_git.py` | 引导用户在加号菜单启用并重测，直到 READ_OK + WRITE_OK |
| `ima` | ima 连接器 + ima-skills | 连接器状态 + `~/.config/ima/` 或环境变量 | 引导启用连接器、去 ima.qq.com/agent-interface 取 Client ID/API Key |
| `edgeone` | EdgeOne Makers 连接器 + EdgeOne CLI ≥ 1.2.30 | 连接器状态 + `edgeone -v` + `edgeone whoami` | 引导启用连接器、安装 CLI、选择 China/Global 站点并登录 |
| `astro` | 内置 starter + node/npm | `which node/npm` | 安装 Node 后重试，脚手架由 `init_site.py` 自动生成 |
| `browser-verify` | WorkBuddy 浏览器技能，降级 `verify_deploy.py` | 技能枚举 | 缺失时用最小脚本降级并标注 |
| `rules-feed` | 随技能提供的 `geo-rules-site/feed.json` | 本地路径或 URL 可达 | 未部署时用仓库内本地路径，部署后改为公网 URL |

> 连接器的真实状态无法从 Python 直接读取。用 `ToolSearch` 加载 `list_installed_plugins`，
> `DeferExecuteTool` 调用后，把状态写成 JSON 传给 `check_deps.py --connectors -`。

---

## 总流程（六个阶段）

```
阶段 0 依赖检测与逐一授权（--fix 自动装 CLI/依赖；自动补装 UI 设计技能）
   ↓
阶段 1 行业案例检索 → 通用模块划分 → 生成站点规划 → init_site.py 脚手架
      └─ 步骤 6 UI 设计与审核（初建即执行：htmlrev 模板 + frontend / design-taste-zh / tc-ui-ux-pro-max）
   ↓
阶段 2 ima 建库（名称=官网名称）→ 模块文件夹 → 用户逐模块补全 → module_status.py 进度
   ↓
阶段 3 内容同步落库回环 → 订阅 GEO 规则 → 优化 → 二次门禁
   ↓
阶段 4 Astro 构建 → GEO 门禁 → EdgeOne 部署 → 浏览器验收
   ↓
阶段 5 构建日志 → GitHub 回库 → 引导定时任务 → 汇报
```

详细操作见 `references/overview.md`。

---

## 显式调用命令（Slash Commands）

| 命令 | 作用 | 执行流程 |
|------|------|----------|
| `/geo-cms` | 默认全流程 | 阶段 0 依赖检测与自动安装 → 六阶段主线 |
| `/geo-cms update` | 内容更新 | 阶段 3 → 5（同步 → 门禁 → 优化 → 构建 → 部署 → 验收 → 回库） |
| `/geo-cms redesign [需求]` | UI 改版 | 阶段 1 步骤 6 的 UI 设计与审核循环（评审 → 实现 → 复检 → 构建部署），文本仍走回环 |
| `/geo-cms review` | 仅审查 | `geo_check.py` + design-taste 评审报告，不改代码 |
| `/geo-cms template` | 选/换模板 | 从 htmlrev 选定模板并更新模板保护记录 |
| `/geo-cms status` | 查看状态 | config + 最后一条构建日志汇报 |

命令别名：`/geo-cms 官网改版` 等同 `/geo-cms redesign`；`/geo-cms 审查` 等同 `/geo-cms review`。

---

## 阶段 0：依赖检测与逐一授权

1. 展示简短开场：说明本技能会检测固定技术栈依赖，能自动装的自动装，授权项需要用户本人点确认。
2. 用 `ToolSearch` + `DeferExecuteTool` 调用 `list_installed_plugins`，取 `github`、`ima-mcp`、
   `edgeone-pages` 三项状态。把结果写成 JSON：
   `{"github":{"status":"..."},"ima":{"status":"..."},"edgeone-pages":{"status":"..."}}`
3. 运行本地检测（先自动安装可自动补齐项）：
   ```bash
   python scripts/check_deps.py --config .geo-cms/config.json --connectors - --strict --fix
   ```
   - `--fix` 自动安装/升级 EdgeOne CLI（`npm install -g edgeone@latest`）、
     站点依赖缺失时自动 `npm install`（`autoInstalled` 字段回报结果，失败回落手动指引）。
   - `node`/`npm`/`git` 缺失属系统级安装，报告给出 `winget`（Windows）或包管理器命令，
     agent 可在用户同意后代为执行，执行后重测。
   - 可用 `--check-feed` 同时探测规则订阅地址。输出含 `blockers`、`autoFixable`、
     `autoInstalled` 与 `nextActions`。
4. 按 `nextActions` **逐项**处理，每次只请用户授权一项，用 `AskUserQuestion` 给出清晰选项：
   - GitHub：启用连接器并完成 OAuth，然后提供仓库地址。
   - ima：启用连接器，打开 https://ima.qq.com/agent-interface 获取 Client ID/API Key，
     写入 `~/.config/ima/client_id` 与 `~/.config/ima/api_key`。
   - EdgeOne：启用 EdgeOne Makers 连接器，安装 `npm install -g edgeone@latest`，
     设置 `PAGES_SOURCE=skills`，按 `edgeone-pages-deploy` 技能流程选择 China/Global 并登录。
   - 浏览器验收：优先启用浏览器控制能力，缺失则接受最小脚本降级。
5. 每完成一项立即重跑检测，确认该项从 blocker 消失。全部 ready 后，
   把依赖映射写入 `config.capabilities`，每项含 `resolved`、`mode`、`checkedAt`。
6. 验证 GitHub 读写：
   ```bash
   python scripts/verify_git.py --repo <github-url> --path <local-path> --branch main
   ```
   循环直到 `READ_OK + WRITE_OK`，否则请用户修权限后重试。

> 任一必要依赖（GitHub、ima、EdgeOne）用户拒绝授权，停止并说明无法继续。

话术与判定细节见 `references/dependency-check.md` 与 `references/first-run-faq.md`。

---

## 阶段 1：案例检索、模块设计与脚手架

### 1. 收集输入
向用户收集：官网名称、所属行业、主营产品或服务、目标客户、GitHub 仓库地址、EdgeOne 项目名。
官网名称将同时作为 ima 知识库名称。

### 2. 检索行业官网案例
用 WebSearch 检索 5 到 8 个同行业官网，优先行业头部与直接竞品的**官方网站**。
每条记录：官网名称、URL、可借鉴模块、可借鉴文案结构、证据来源。
禁止把搜索摘要当作事实写进官网，案例只用于模块划分和版式参考。

### 3. 通用案例模块划分
默认模块八项，可按行业裁剪或追加：

| key | 模块 | 内容要点 |
|-----|------|----------|
| `home` | 首页 | 一句话定位、核心卖点、首屏结论、统一口径 |
| `products` | 产品服务 | 名称、适用对象、核心能力、交付方式、价格口径 |
| `cases` | 案例 | 客户行业、需求、方案、可量化结果、授权情况 |
| `credentials` | 资质 | 名称、发证机构、编号、有效期、可公开范围 |
| `faq` | 问答 | 真实问题、结论先行答案、依据、关联产品 |
| `about` | 关于我们 | 定位、成立时间、团队、发展节点、边界 |
| `contact` | 联系我们 | 公司全称、地址、电话、邮箱、服务时间 |
| `insights` | 新闻洞察 | 标题、日期、核心结论、关键论据、作者 |

依据案例证据决定最终模块清单，写入 `.geo-cms/site-plan.md`：案例清单、模块选择理由、
页面树、导航结构、每模块内容槽位。示例与判定标准见 `references/industry-cases.md`。

### 4. 一键脚手架
```bash
python scripts/init_site.py --root <site-repo> \
  --site-name "<官网名称>" --repo <github-url> \
  --project <edgeone-project> --modules home,products,cases,credentials,faq,about,contact,insights \
  --feed-url <rules-feed-url> --site-url <public-url>
```
脚本完成：复制 Astro starter、生成 `src/data/site.json`、创建 `.geo-cms/config.json`、
`text-assets.json`、`build-log.md`、specs 目录、按模块命名的 inbox 目录及每模块填写指南，
并复制 `geo-rules-site/` 到目标仓库（可用 `--skip-rules-site` 跳过）。

### 5. 规则站点上线
规则站点是纯静态目录 `geo-rules-site/`。用 EdgeOne 直接部署该目录得到公网 `feed.json` 地址，
把地址回填 `config.specs.feedUrl`。未上线前可先用仓库内相对路径 `geo-rules-site/feed.json`。
订阅协议见 `references/geo-subscription.md`。

### 6. 模板选型与 UI 设计审核（初建必做，改版复用；委托外部设计能力）
- **模板选型**：从 **`https://htmlrev.com/free-astro-templates.html`** 免费模板库按行业筛选
  2~3 个候选（WebFetch 抓取页面），给出布局特征/依赖栈/改造成本对比，用户拍板。
  选型时可调用 `tc-ui-ux-pro-max` 检索匹配行业的设计风格与配色档案做评审依据。
  选定模板作为 `init_site.py` 之外的视觉参考或替换基准；内置 starter 仍受模板保护规则约束。
- **UI 设计**：委托 `frontend` 技能按七条铁律实现（移动优先、排版有主张、色彩 70-20-10、
  交互反馈、无障碍、性能预算、每页一个记忆点）；配色、字体搭配、图标与风格选型
  可调用 `tc-ui-ux-pro-max`（界面美学参谋，可检索 79 种风格 / 192 套配色 / 74 组字体搭配 / 119 条 UX 准则）做知识检索与规范推荐。
- **UI 审核**：委托 `design-taste-zh` 技能走评审路径（R3 量化：散落 hex/字号档/圆角族/阴影级/字族数；
  R4 打分；R6 P0/P1/P2），改版时先评审再实现，改完复检对比前后指标。
- **执行时机（硬性）**：初建站点时步骤 6 在 `init_site.py` 生成脚手架后、首次构建前必须完整执行，
  UI 技能不通过不得进入首次构建；`/geo-cms redesign` 与后续改版复用同一循环。
  三个 UI 技能（frontend / design-taste-zh / tc-ui-ux-pro-max）缺失时在阶段 0 用
  `search_and_install_skills` 自动补装，不阻塞开发流程。
- **红线落盘**：最终设计红线（色值/字体/圆角）写入 `config.site.uiTokens` 并随仓库提交。
- **降级**：未安装两个技能时按 `references/ui-design-review.md` 自审清单执行并明确告知用户。
- UI 文案新增必须走硬约束一的落库回环（登记 `text-assets.json` 的 `from`）。
- 在线图片素材 URL 逐一验证 200 后才写入代码；人物头像不得代表真实团队成员。

---

## 阶段 2：ima 知识库与逐模块补全

1. 用 ima 技能创建知识库，**名称与官网名称完全一致**，记录到 `config.knowledgeBases[0]`。
2. 在知识库内按阶段 1 选定的模块建同名文件夹（案例、资质、问答、关于我们、联系我们等）。
   若当前 ima 接口不支持原生文件夹，用「模块名/标题」作为条目标题前缀，
   并保证本地 `.geo-cms/inbox/<kbId>/<module>/` 目录同构，不依赖 ima 目录能力。
3. 逐模块引导用户填写，每次只推一个模块。用 `module_status.py` 查看进度：
   ```bash
   python scripts/module_status.py --config .geo-cms/config.json
   ```
   输出 `nextModule` 与缺失清单。引导话术、每模块必填字段和验收标准见 `references/ima-workflow.md`。
4. 用户填写的条目导出到对应 inbox 模块目录，一文一文件，文件名即 slug；
   frontmatter 至少含 `title`、`date`、`slug`、`module`。
5. 所有模块 `status=filled` 后进入阶段 3。若用户坚持带着空模块上线，
   必须在构建日志写明缺项，并去掉对应导航入口，不得展示空板块。

---

## 阶段 3：内容同步、规则订阅与优化

1. **构建前读日志**：读 `.geo-cms/build-log.md` 最后一条，带遗留事项进入本轮。
2. **同步内容**：
   ```bash
   python scripts/sync_kb.py --config .geo-cms/config.json
   ```
   模块目录会映射为 `content/<module>/<slug>.md`，索引 key 同相对路径。
   输出 added/updated/skipped/pruned 到 `.geo-cms/sync-manifest.json`。
3. **回环门禁**：
   ```bash
   python scripts/content_gate.py --config .geo-cms/config.json
   ```
   `DRIFT`、`DIVERGED`、`BAD_SOURCE`、`PHANTOM`、`COPY_NO_SRC` 任一命中即停止。
   起草新文本用 `--stage <draft> --kb <kbId> --module <module> --slug <slug>`。
4. **订阅 GEO 规则**：
   ```bash
   python scripts/fetch_geo_specs.py --config .geo-cms/config.json
   ```
   默认读取 `config.specs.feedUrl`，也可 `--subscribe <url-or-path>` 覆盖。
   订阅结果写入 `.geo-cms/specs/subscription.json`，规则按 TAG 归类到 robots/llms/schema/content/technical。
5. **应用规则优化**：按 `.geo-cms/specs/` 的 P0/P1 规则检查并修正源码。
   可用 GEO 技能或 WebSearch 补充新发现，写进 `specs/_inbox.md` 后 `--merge` 入库，
   但不得覆盖订阅源口径。优化产生的文本同样必须落库。
6. **二次门禁**：再次运行 `content_gate.py`，覆盖优化阶段新增文案。

细节见 `references/content-roundtrip.md`、`references/geo-subscription.md`、`references/geo-optimization.md`。

---

## 阶段 4：构建、部署与验收

1. 构建：`npm run build`，产物目录 `dist`。
2. GEO 产物门禁：
   ```bash
   python scripts/geo_check.py --root . --out dist --report .geo-cms/geo-report.json
   ```
   P0 未清零不得部署。
3. 纯静态校验：产物无服务端运行时依赖，`robots.txt`、`llms.txt`、`sitemap.xml` 在根目录可达。
4. EdgeOne 部署：按 `edgeone-pages-deploy` 技能流程执行，设置 `PAGES_SOURCE=skills`，
   确认 CLI ≥ 1.2.30。取回完整 `EDGEONE_DEPLOY_URL`（含查询参数，不得截断）。
5. 验收：用浏览器技能核对首页、本次更新页面、FAQ、Schema、robots/llms/sitemap。
   缺失浏览器能力时用 `verify_deploy.py` 降级并标注。验收不通过回到阶段 3 修复。

细节见 `references/deployment.md` 与 `references/browser-verification.md`。

---

## 阶段 5：回库、定时更新与汇报

1. 追加构建日志（append-only，模板见 `assets/build-log-template.md`）：
   同步范围、门禁结果、订阅规则版本、构建、部署 URL、验收结果、模板状态、遗留事项。
2. GitHub 回库：
   ```bash
   git add -A && git commit -m "content: 同步 ima + GEO 更新" && git push
   ```
3. 引导定时任务（首次成功后执行一次）：用 `AskUserQuestion` 询问是否设置定时更新，
   用户同意后用 `automation_update` 创建 recurring 任务，默认每周一 09:00：
   ```
   rrule: FREQ=WEEKLY;BYDAY=MO;BYHOUR=9;BYMINUTE=0
   ```
   任务 prompt 必须自包含：写明官网名称、仓库路径、配置文件路径、规则订阅地址、
   完整更新步骤与汇报要求，不写调度信息。创建后把 schedule 与状态写回 `config.automation`。
   参数与话术见 `references/scheduler.md`。
4. 汇报：上线 URL、更新模块、规则版本、验收结果、定时任务状态、下一步建议 1 到 3 条。

---

## 配置约定

运行态在仓库根 `.geo-cms/`。v2 配置样例见 `assets/config-sample.json`。关键字段：

```json
{
  "site": {"name": "官网名称", "ssg": "astro", "outputDir": "dist", "staticExport": true,
           "modules": [{"key": "cases", "label": "案例"}]},
  "git": {"provider": "github", "repo": "...", "branch": "main"},
  "knowledgeBases": [{"id": "site-kb", "type": "ima", "name": "官网名称",
                      "inbox": ".geo-cms/inbox/site-kb", "modules": ["cases"]}],
  "deployment": {"type": "edgeone-pages", "provider": "edgeone-makers", "project": "...", "distDir": "dist"},
  "capabilities": {"github": {"resolved": "github", "mode": "connector", "checkedAt": "2026-11-24"}},
  "specs": {"dir": ".geo-cms/specs", "feedUrl": "https://.../feed.json"},
  "contentGate": {"mode": "strict", "textAssets": ".geo-cms/text-assets.json"},
  "automation": {"enabled": false, "schedule": null, "lastGuidedAt": null}
}
```

---

## 引用资源

| 类型 | 文件 | 用途 | 加载时机 |
|------|------|------|----------|
| references | `references/overview.md` | v2 完整方案、阶段与产物总览 | 首次使用 |
| references | `references/dependency-check.md` | 依赖检测、--fix 自动安装、逐一授权话术与判定 | 阶段 0 |
| references | `references/ui-design-review.md` | htmlrev 模板选型、frontend/design-taste 委托、评审量表、降级自审清单 | 阶段 1 步骤 6、/geo-cms redesign |
| references | `references/industry-cases.md` | 行业案例检索、通用模块划分、site-plan 模板 | 阶段 1 |
| references | `references/ima-workflow.md` | ima 建库、模块文件夹、逐模块收集与验收 | 阶段 2 |
| references | `references/geo-subscription.md` | 规则订阅协议、站点部署、同步与版本回溯 | 阶段 1/3 |
| references | `references/scheduler.md` | 定时任务引导与 automation_update 参数 | 阶段 5 |
| references | `references/astro-starter.md` | 内置 Astro 结构与填充规则 | 阶段 1/4 |
| references | `references/setup.md` | 初始化完成判定与配置落盘 | 阶段 0/1 |
| references | `references/defaults.md` | 固定默认栈与模板保护、提示词、渐进引导 | 全程 |
| references | `references/best-practices.md` | 固定栈下的最佳实践与图文适配 | 阶段 1/4 |
| references | `references/first-run-faq.md` | 首次运行话术与常规问答 | 阶段 0 |
| references | `references/content-roundtrip.md` | 文本落库回环硬约束（含模块目录） | 阶段 3 |
| references | `references/geo-spec-management.md` | 规范缓存、订阅源与并行策略 | 阶段 3 |
| references | `references/geo-optimization.md` | 按订阅规则做优化的操作指南 | 阶段 3 |
| references | `references/deployment.md` | EdgeOne 部署流程与回滚 | 阶段 4 |
| references | `references/browser-verification.md` | 上线验收清单与降级 | 阶段 4 |
| scripts | `scripts/check_deps.py` | 依赖探测 + `--fix` 自动安装（EdgeOne CLI、站点 npm 依赖） | 阶段 0 |
| scripts | `scripts/init_site.py` | 一键脚手架：Astro + .geo-cms + 模块 inbox + 配置 | 阶段 1 |
| scripts | `scripts/module_status.py` | 模块完成度与 nextModule | 阶段 2 |
| scripts | `scripts/verify_git.py` | GitHub 读写权限探测 | 阶段 0/5 |
| scripts | `scripts/sync_kb.py` | 模块感知的内容归一化合并与索引 | 阶段 3 |
| scripts | `scripts/content_gate.py` | 文本回环门禁与 --stage/--adopt | 阶段 3 |
| scripts | `scripts/fetch_geo_specs.py` | 订阅规则同步与规范缓存 | 阶段 3 |
| scripts | `scripts/geo_check.py` | 构建产物 GEO 缺口扫描 | 阶段 4 |
| scripts | `scripts/verify_deploy.py` | 浏览器验收降级核对 | 阶段 4 |
| assets | `assets/astro-starter/` | 内置 Astro 静态站点 starter | 阶段 1 |
| assets | `geo-rules-site/` | GEO 规则订阅网站（index.html/feed.json/llms.txt） | 阶段 1/3 |
| assets | `assets/config-sample.json` | v2 配置样例 | 阶段 1 |
| assets | `assets/build-log-template.md` | 构建日志条目模板 | 阶段 5 |

---

## 错误恢复

| 场景 | 处理 |
|------|------|
| 连接器未启用 | 用 AskUserQuestion 一次只请用户启用一项，重跑 check_deps.py 确认 |
| ima 凭证缺失 | 引导去 ima.qq.com/agent-interface 获取并写入 ~/.config/ima/，禁止把密钥写进仓库 |
| GitHub 只读无写权限 | 循环 verify_git.py，请用户申请写权限，禁止强推 |
| EdgeOne CLI 版本过低 | `npm install -g edgeone@latest`（check_deps --fix 自动执行），确认 ≥ 1.2.30 |
| 站点 node_modules 缺失 | check_deps --fix 自动 npm install；失败回落手动指引 |
| node/npm/git 系统缺失 | 按 nextActions 的 winget/包管理器命令安装（用户确认后 agent 可代执行），重测 |
| EdgeOne 登录串站 | 引导用其他账号登录或退出全部腾讯云控制台后重登 |
| ima 无原生文件夹 | 用「模块名/标题」前缀 + 本地同构 inbox 目录，不阻塞流程 |
| 模块仍为空 | module_status.py 指出 nextModule，逐项引导；上线空模块需在日志写明 |
| 回环门禁 DRIFT/DIVERGED | 改动搬回 inbox 源文件，重跑 sync_kb.py，必要时 --adopt |
| 回环门禁 COPY_NO_SRC | 补 text-assets.json 的 from 指向已登记 slug |
| 规则订阅不可达 | 暂用仓库内 geo-rules-site/feed.json 本地路径，日志标注未拉到最新规则 |
| 构建产物非纯静态 | 回到阶段 3 修 Astro 配置，拒绝上线 |
| GEO P0 未清零 | 回到阶段 3 按订阅规则修复后重新构建 |
| 浏览器验收不通过 | 回到阶段 3/4 修复并重部署复验 |
| 用户要求跳过授权或门禁 | 拒绝并说明原因，不代授权、不绕过落库 |

---

## 质量保障

- 阶段 0 全部必要依赖 ready 前不得进入阶段 1。
- 每次构建前必须通过两次文本回环门禁，`contentGate.mode` 默认 strict。
- 每次部署必须使用 `config.specs.feedUrl` 的订阅规则，并在日志记录规则版本。
- 部署 URL 必须保留完整查询参数，不得截断。
- `build-log.md` append-only，每次回库前必追加。
- 模板保护与模块内容 completeness 都要在日志可审计。
- 定时任务 prompt 必须自包含，且只引导一次，用户同意后才创建。
- 不虚构案例、资质、数据、联系方式；所有上站文本可追溯到知识库文件。
