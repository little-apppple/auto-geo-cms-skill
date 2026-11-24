# 规范缓存与订阅一致性

v2 的规则来源改为「订阅站点为主，人工发现为辅」。技能仍是缓存与应用者，不创作规则。

## 本地规范库

```
.geo-cms/specs/
├── _inbox.md          # agent 从 GEO 技能或 WebSearch 得到的人工发现
├── _feed_inbox.md     # 订阅源同步结果，由脚本生成
├── robots.md          # robots / AI 爬虫
├── llms.md            # llms.txt
├── schema.md          # JSON-LD
├── content.md         # FAQ / 可引用性 / NAP / meta / alt
├── technical.md       # sitemap / HTTPS / 性能
├── manifest.json      # TAG 索引 + 来源 + 更新时间 + 订阅信息
└── subscription.json  # 订阅地址、版本、规则数、同步状态
```

## 同步策略

- 每次更新先跑 `fetch_geo_specs.py --config .geo-cms/config.json`，默认读 `config.specs.feedUrl`。
- 已存在本地规范时，不必等实时检索结果才开始优化：先用当前 specs 做基线，
  再把本轮新发现用 `--merge` 并入；优化结束后用 `--append` 只加新 TAG。
- 订阅源更新时，`--merge` 会更新同 TAG 条目，`--append` 只加新条目。
- 每条规则带 source URL 与 updated 日期，禁止无来源条目。

## 人工发现

写进 `specs/_inbox.md`，格式：

```
- [GEO-FAQ-04] FAQ 答案首句给结论 (source: https://...; updated: 2026-11-24)
```

来源必须可验证。人工发现与订阅源冲突时保留两者，构建日志写明，等待规则站点裁决。

## 回溯

每次构建日志必须记录：规则订阅版本、规则数、feed URL。
出现优化争议时，用 `.geo-cms/specs/manifest.json` 与 `subscription.json` 还原依据。

## 失败处理

- feed 不可达：退回仓库内 `geo-rules-site/feed.json`，日志标注未拉到最新版。
- WebSearch 不可用：用本地 specs 继续，日志标注未做实时补充。
- 规则站点需要更新：提示维护者更新 feed 的 version 与 rules，不在技能内改规则口径。
