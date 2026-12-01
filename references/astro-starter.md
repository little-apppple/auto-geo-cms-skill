# 内置 Astro starter 说明

## 目录

```
assets/astro-starter/
├── package.json                  # astro 依赖，dev/build/preview 脚本
├── astro.config.mjs              # output: static，目录式产物
├── tsconfig.json
├── content/.gitkeep              # 内容集合根目录，sync_kb.py 写入这里
├── src/
│   ├── content.config.ts         # site 内容集合定义与 schema
│   ├── data/site.json            # 站点名称、模块、hero、联系方式
│   ├── layouts/Base.astro        # 公共布局、导航、页脚 NAP、Organization JSON-LD、全站设计系统 CSS
│   ├── pages/index.astro         # 首页：hero、数据条、编号服务、关于、案例、团队、FAQ、CTA、新闻
│   ├── pages/[module].astro      # 模块列表页，导航链接目标，避免 404
│   ├── pages/content/[...slug].astro  # 内容详情页与 Article JSON-LD、相关内容
│   ├── pages/robots.txt.ts       # 允许主流 AI 爬虫并声明 sitemap
│   ├── pages/llms.txt.ts         # 从内容集合生成 llms.txt
│   └── pages/sitemap.xml.ts      # 从内容集合生成 sitemap（含模块页）
└── public/favicon.svg
```

## 生成方式

`init_site.py` 复制整个 starter 到目标仓库，覆盖 `src/data/site.json` 中的站点信息，
并创建 `.geo-cms/` 状态目录与模块 inbox。已存在文件默认不覆盖，除非传 `--force`。

## 内容映射

`sync_kb.py` 写入 `content/<module>/<slug>.md`，frontmatter 含 `title`、`date`、
`slug`、`module`、`summary` 等字段。Astro `glob` loader 从 `./content` 读取全部 Markdown，
详情页路由为 `/content/<module>/<slug>/`。

## 设计规范（v2.2 Odyssey 风格主题系统）

设计语言参考 htmlrev 收录的 Odyssey Theme（主题变量层、组件化 section、衬线大标题、双栏 Hero、克制 hover）与 Legal Staff（律所行业区块），用固定技术栈与设计红线重新表达，不引入外部 UI 依赖、Tailwind 或深色主题。全部 CSS 随 starter 提供，构建后提取为独立样式文件。

### 主题变量层

`Base.astro` 的 `:root` 定义 `--theme-*` 令牌，换肤只改令牌不动组件：

- 颜色：`--theme-primary`、`--theme-primary-hover`、`--theme-on-primary`、`--theme-bg`、`--theme-on-bg`、`--theme-surface-1`、`--theme-on-surface-1`、`--theme-surface-2`、`--theme-on-surface-2`、`--theme-ink-soft`、`--theme-muted`、`--theme-line`。
- 形状与动效：`--theme-shape-radius`（clamp 大圆角）、`--theme-button-radius`、`--theme-transition`、`--theme-shadow`。
- 布局与字体：`--section-margin`、`--container-max-width`、`--theme-font-serif`、`--theme-font-sans`。
- 语义别名（`--bg`、`--card`、`--accent` 等）映射到 `--theme-*`，section 样式与旧模板保持兼容。

换主题示例：把 `--theme-primary` 从深青绿换为另一个品牌色，加深/浅两个衍生值即可，卡片、按钮、Hero 数据卡、CTA、页脚自动同步。

- 暖白底 `#F7F5F2`，交替区 `#EFECE6`，正文深墨 `#23222A`，单一强调色深青绿 `#0F766E`。
- 双栏 Hero：左文案右「品牌数据卡」（用 `site.json` 的 `stats` 真实数据渲染，不引入虚构图片）；窄屏（900px）回落为单栏。
- 标题用衬线字体栈（Georgia / Songti SC），正文用系统无衬线字体栈；标题 `letter-spacing: -0.01em` 提升大字号质感。
- 固定浅色主题，不做暗色自适应；sticky 半透明头部 + 移动端折叠导航。
- 不使用纯黑 `#000000` 与纯白 `#FFFFFF`，卡片用暖白 `#FDFCF9`。
- 正文对比度满足 WCAG AA（实测正文 14.47:1、强调 5.03:1、浅底文字 7.14:1、CTA 文字 5.03:1）。
- 响应式断点 900px / 820px，支持 `prefers-reduced-motion`，`:focus-visible` 键盘焦点样式，卡片 hover 位移。
- 文案避免破折号，使用冒号、顿号或括号。

## 首页区块与数据槽位

首页按模块数据自动渲染，无内容则跳过对应区块。以下槽位在 `site.json` 配置，文本必须来自已落库内容：

- `founded`：成立年份，用于页脚版权与数据条。
- `stats`：数据信任条，数组 `{"num","label"}`。**数字必须可核验**，建议从内容条目数或真实资料自动计算；不填则自动用成立年份、业务领域数、案例数、内容条目数兜底。
- `highlights`：关于区要点，`{"title","text"}`，来自律所简介或公司介绍的工作理念；不填则取资质模块前三条。
- `sections`：各区块 eyebrow / title / lead，以及 CTA 按钮文案。
- `hero.sub`：首屏补充说明；`hero.href`：主按钮目标，默认 `/products/`。

## 模块页

`[module].astro` 为每个非首页模块生成列表页（如 `/products/`、`/cases/`），导航与 hero CTA 链接到这些页面，避免 404。sitemap 同步纳入这些页面。新增模块只需更新 `site.json`、config 与 inbox，模块页自动生成。

## GEO 能力

- `robots.txt.ts` 对 GPTBot、ClaudeBot、PerplexityBot、Baiduspider、Bytespider、Applebot 全部 Allow。
- `llms.txt.ts` 与 `sitemap.xml.ts` 从同一内容集合派生，避免手写索引与线上脱节。
- `Base.astro` 注入 Organization JSON-LD。
- 内容详情页注入 Article JSON-LD。
- 页脚全站渲染 NAP，字段来自 `src/data/site.json`，源头是知识库联系我们模块。

## 填充规则

- 只在既有槽位填内容，不改布局、组件、配色和字体体系。
- `site.json` 的 `hero` 与 `contact` 文本必须来自落库内容，并登记到 `text-assets.json`。
- 新增模块需要同时更新三处：`site.json`、`config.site.modules`、
  `config.knowledgeBases[0].modules` 与 inbox 目录，不能只改一处。
- 图片放 `content/assets/`，使用标准 Markdown 语法并写描述性 alt。

## 构建

```bash
npm install
npm run build
```

产物在 `dist/`。构建后运行 `geo_check.py` 扫描产物，P0 未清零不得部署。
