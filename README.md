# geo-cms v2.0：GEO 官网全流程技能

面向 WorkBuddy 的开箱即用官网流水线。固定技术栈：

| 层 | 固定选型 | 角色 |
|----|----------|------|
| 宿主 agent | WorkBuddy | 编排全流程，逐项引导授权 |
| 知识库 | ima | 按官网名称建库，按模块建文件夹，用户逐模块补全 |
| 前端 | Astro 静态输出 | 内置 starter，产物 `dist/` 为纯静态文件 |
| 部署 | EdgeOne Makers | 直接部署静态包，含版本回滚 |
| 代码库 | GitHub | 源码与 `.geo-cms/` 状态回库 |
| GEO 规则 | 随技能提供的订阅站点 | `geo-rules-site/feed.json` 为权威规则源，技能只缓存与应用 |

## 工作流

```
依赖检测与逐一授权
  → 行业官网案例检索与通用模块划分
  → 生成 site-plan 与 Astro 脚手架
  → ima 建库（官网名称）与模块文件夹
  → 用户逐模块补全内容
  → 内容落库回环 + 订阅 GEO 规则
  → 优化 + 构建 + GEO 门禁
  → EdgeOne 部署 + 浏览器验收
  → GitHub 回库 + 定时更新引导
```

## 硬约束

1. 所有上站文本必须走 inbox → sync_kb → content_gate 回读校验，禁止模型直出写进页面。
2. GEO 规则口径来自订阅源，技能不自行设定规则。
3. 仅 Astro `output: static`，产物不得依赖服务端运行时。
4. 内置模板选定后受保护，非用户明确要求不改布局与设计。
5. 连接器授权、ima API Key、GitHub OAuth、EdgeOne 登录必须由用户本人完成。
6. 案例、资质、数据、联系方式必须有出处，缺资料就引导用户补，不编造。

## 快速开始

### 阶段 0：检测依赖

技能会读取连接器状态并逐项引导授权。也可手动预检：

```bash
python scripts/check_deps.py --config .geo-cms/config.json --connectors - --strict
```

`--connectors -` 从 stdin 读取连接器状态 JSON。`blockers` 非空时按 `nextActions` 逐项处理。

### 阶段 1：生成站点

```bash
python scripts/init_site.py --root /path/to/site-repo \
  --site-name "示例科技官网" --repo https://github.com/org/site.git \
  --project example-site --modules home,products,cases,credentials,faq,about,contact,insights \
  --feed-url https://你的域名/feed.json --site-url https://你的域名/
```

脚本会复制 Astro starter、规则订阅站点、生成 `.geo-cms/config.json`、
模块 inbox 目录与填写指南。空目录也不报错，可重复运行，已存在文件默认不覆盖。

### 阶段 2：填写 ima 知识库

知识库名称必须与官网名称一致。文件夹按模块命名：首页、产品服务、案例、资质、问答、
关于我们、联系我们、新闻洞察。查看进度：

```bash
python scripts/module_status.py --config .geo-cms/config.json
```

### 阶段 3 至 5：更新循环

```bash
# 同步 ima 导出到模块 inbox 后，归一化进 content/
python scripts/sync_kb.py --config .geo-cms/config.json

# 文本回环门禁
python scripts/content_gate.py --config .geo-cms/config.json

# 订阅 GEO 规则（默认读 config.specs.feedUrl）
python scripts/fetch_geo_specs.py --config .geo-cms/config.json

# 按 specs 规则优化源码后，二次门禁
python scripts/content_gate.py --config .geo-cms/config.json

# 构建与产物门禁
npm run build
python scripts/geo_check.py --root . --out dist --report .geo-cms/geo-report.json

# 浏览器验收降级脚本（首选浏览器技能）
python scripts/verify_deploy.py --base-url https://你的域名/ \
  --pages /,/cases/ --report .geo-cms/verify-report.json

# 回库
git add -A && git commit -m "content: 同步 ima + GEO 更新" && git push
```

首次上线成功后，技能会询问是否设置定时更新。默认每周一 09:00，
用 `automation_update` 创建 recurring 任务，prompt 自包含仓库路径、配置路径与订阅地址。

## 目录结构

```
geo-cms/
├── SKILL.md                        # 入口与六阶段编排
├── README.md
├── assets/
│   ├── astro-starter/              # 内置纯静态 Astro starter
│   │   ├── package.json
│   │   ├── astro.config.mjs
│   │   ├── src/content.config.ts
│   │   ├── src/data/site.json
│   │   ├── src/layouts/Base.astro
│   │   ├── src/pages/index.astro
│   │   ├── src/pages/content/[...slug].astro
│   │   ├── src/pages/robots.txt.ts
│   │   ├── src/pages/llms.txt.ts
│   │   └── src/pages/sitemap.xml.ts
│   ├── config-sample.json
│   ├── build-log-template.md
│   ├── content-template.md
│   └── geo-cms-gitignore.txt
├── geo-rules-site/                 # GEO 规则订阅网站
│   ├── index.html                  # 人类可读规则清单
│   ├── feed.json                   # 机器可读规则源
│   ├── llms.txt
│   └── robots.txt
├── references/                     # 详细过程文档
│   ├── overview.md
│   ├── dependency-check.md
│   ├── industry-cases.md
│   ├── ima-workflow.md
│   ├── geo-subscription.md
│   ├── scheduler.md
│   ├── astro-starter.md
│   └── ...
└── scripts/
    ├── check_deps.py               # 依赖探测
    ├── init_site.py                # 一键脚手架
    ├── module_status.py            # 模块完成度
    ├── verify_git.py               # GitHub 读写探测
    ├── sync_kb.py                  # 模块感知内容合并
    ├── content_gate.py             # 文本回环门禁
    ├── fetch_geo_specs.py          # 规则订阅同步
    ├── geo_check.py                # 产物 GEO 扫描
    └── verify_deploy.py            # 验收降级
```

## GEO 规则订阅站点

`geo-rules-site/` 是纯静态站点，可直接用 EdgeOne 部署。部署后把
`https://你的域名/feed.json` 写入 `config.specs.feedUrl`。
feed 带 `version` 与 `updatedAt`，每次同步落入 `.geo-cms/specs/subscription.json`，
构建日志记录本轮规则版本，便于回溯优化依据。

## 适用边界

- 适合：需要长期维护、内容来自知识库、要求 GEO 可引用性与自动化更新的官网。
- 不做：SSR 动态站、数据库驱动 CMS、无预渲染 SPA、代用户授权、编造内容或规则。
