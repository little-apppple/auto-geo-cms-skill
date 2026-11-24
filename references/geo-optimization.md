# 按订阅规则做 GEO 优化

## 规则来源优先级

1. `config.specs.feedUrl` 指向的订阅源，当前随技能提供 `geo-rules-site/feed.json`。
2. `.geo-cms/specs/` 本地缓存，按 TAG 归类到 topics 文件。
3. GEO 技能或 WebSearch 的人工发现，写入 `specs/_inbox.md` 后 merge，用于补充新趋势。

技能不自行设定规则口径。订阅源与人工发现冲突时，保留两者并在构建日志写明。

## 优化范围

| 优先级 | 检查项 | 对应 TAG |
|--------|--------|----------|
| P0 | robots.txt 允许主流 AI 爬虫并声明 sitemap | GEO-BOT-01、GEO-TECH-01 |
| P0 | 正文纯静态可达，无服务端依赖 | GEO-BOT-02 |
| P0 | llms.txt 包含站点定位与页面索引 | GEO-LLMS-01 |
| P0 | Organization、Article、FAQPage 结构化数据 | SCHM-ORG-01、SCHM-ART-01、SCHM-FAQ-01 |
| P1 | 结论前置、FAQ 首屏可见、段落可独立引用 | GEO-FAQ-01、GEO-FAQ-02、GEO-CITE-01 |
| P1 | 跨模块口径统一、NAP 全页可见 | GEO-CITE-02、GEO-LOCAL-01 |
| P1 | Meta 答案句、图片 alt、全站 HTTPS | GEO-META-01、GEO-MULTI-01、GEO-TECH-02 |
| P2 | 核心网页指标 | GEO-TECH-03 |

具体规则文本以 `geo-rules-site/feed.json` 为准，本表只是索引。

## 操作顺序

1. 运行 `fetch_geo_specs.py` 同步订阅源，检查 `subscription.json` 版本。
2. 读 `specs/*.md`，按 P0 到 P2 顺序检查 Astro 源码与构建产物。
3. 需要新增或改写文案时，先落库 inbox 并同步，禁止直接改模板文案。
4. 在公共布局或内容页增量修正 JSON-LD、meta、alt，不改模板结构。
5. 运行 `content_gate.py` 二次门禁，再构建。

## 产物校验

```bash
npm run build
python scripts/geo_check.py --root . --out dist --report .geo-cms/geo-report.json
```

P0 未清零不得部署。产物根目录需有 `robots.txt`、`llms.txt`、`sitemap.xml`。

## 静态边界

- 允许：Astro `output: static`，纯 HTML/CSS/JS，构建期生成的 txt 与 xml。
- 禁止：服务端路由、数据库实时渲染、必须 JS 才能看到的正文、无预渲染 SPA。
- 遇到禁止项，回到源码修正，拒绝带服务端依赖上线。

## 汇报口径

避免绝对承诺。写「提升被 AI 搜索引用的可能性」，不写「保证被 ChatGPT 引用」。
每次汇报写明本轮依据的规则版本。
