# GEO 规则订阅站点与同步协议

## 站点位置

`geo-rules-site/` 是随技能提供的纯静态站点：

```
geo-rules-site/
├── index.html   # 人类可读规则清单与订阅说明
├── feed.json    # 机器可读规则源，权威口径
├── llms.txt     # 面向 AI 的站点说明
└── robots.txt   # 允许主流 AI 爬虫
```

`init_site.py` 默认把该目录复制到目标站点仓库。站点可直接用 EdgeOne 部署，
部署后把完整 `https://你的域名/feed.json` 写入 `config.specs.feedUrl`。
未部署时可用仓库内相对路径 `geo-rules-site/feed.json` 先跑通流程，并在构建日志标注。

## feed.json 协议

```json
{
  "schemaVersion": "1.0",
  "feedId": "geo-cms-rules",
  "name": "geo-cms GEO 规则订阅源",
  "version": "2026.11.24",
  "updatedAt": "2026-11-24",
  "source": "/index.html",
  "description": "规则说明",
  "rules": [
    {
      "tag": "GEO-BOT-01",
      "title": "robots.txt 允许主流 AI 爬虫",
      "detail": "Allow GPTBot 等爬虫",
      "priority": "P0",
      "module": "robots",
      "source": "https://...",
      "updated": "2026-11-24"
    }
  ]
}
```

字段约束：
- `tag` 必填且稳定，是去重与增量更新的 key。
- `priority` 取 P0、P1、P2。P0 未清零不得部署。
- `module` 取 robots、llms、schema、content、technical。
- `source` 必须是可追溯的规则出处，不能为空或虚构。
- `version` 与 `updatedAt` 用于构建日志回溯本轮依据。

## 同步命令

```bash
# 读取 config.specs.feedUrl
python scripts/fetch_geo_specs.py --config .geo-cms/config.json

# 临时指定 URL 或本地路径
python scripts/fetch_geo_specs.py --subscribe https://你的域名/feed.json --specs-dir .geo-cms/specs

# 只拉订阅，不合并人工发现
python scripts/fetch_geo_specs.py --subscribe config --no-feed=false
```

脚本行为：
1. 拉取 feed，转成 `[TAG] 标题：说明 (source: ...; updated: ...)` 写入 `_feed_inbox.md`。
2. 合并 `specs/_inbox.md`（agent 从 GEO 技能或 WebSearch 得到的人工发现）与 `_feed_inbox.md`。
3. 按 TAG 前缀归类到 `robots.md`、`llms.md`、`schema.md`、`content.md`、`technical.md`。
4. 更新 `manifest.json` 与 `subscription.json`，记录订阅版本、规则数、同步状态。
5. 默认 merge 模式更新同 TAG 条目，`--append` 模式只加新 TAG。

## 与人工发现的关系

- 订阅源是权威规则口径，人工发现用于补充新趋势和行业特例。
- 人工发现写进 `_inbox.md`，标注 source URL 与日期，不覆盖订阅源同 TAG 条目。
- 若人工发现与订阅源冲突，保留两者并在构建日志写明，等待规则站点维护者裁决。
- 不得由技能自行编造 TAG 或规则内容。

## 失败处理

| 场景 | 处理 |
|------|------|
| feed URL 不可达 | 退回仓库内 `geo-rules-site/feed.json`，日志标注未拉到最新版本 |
| feed JSON 格式错误 | 停止同步，报告具体解析错误，不写 specs |
| 订阅版本落后 | 提示规则站点维护者更新，或临时用人工发现补充并在日志标注 |
| `_inbox.md` 残留 | 脚本合并后会删除该文件，避免重复入库 |

## 在构建日志中记录

每次构建至少写一行：`规则订阅版本 <version>，规则数 <n>，来源 <feedUrl>`。
这样任何一次线上优化都能回答「依据哪一版规则做的」。
