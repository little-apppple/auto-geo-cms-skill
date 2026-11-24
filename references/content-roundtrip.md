# 文本落库回环（硬约束）

## 一句话

任何上站文本先在知识库里有据可查，再从知识库读回来用。
禁止模型脑内生成后直接写进 `content/`、模板或页面。

## 链路

```
起草（用户 / 外部生成技能 / agent 整理）
  → 落库 inbox：.geo-cms/inbox/<kbId>/<module>/<slug>.md
  → sync_kb.py 归一化：content/<module>/<slug>.md + content-index.json
  → content_gate.py 回读校验：哈希一致、来源可追溯
  → 才允许用于构建、模板填充、meta、llms.txt、FAQ、alt
```

v2 变化：inbox 与 content 都支持模块嵌套目录，索引 key 为相对路径 `<module>/<slug>`。
无模块的旧文件仍按 `<slug>` 处理，保持兼容。

## 适用范围

必须回环：正文、章节标题、FAQ、摘要、首页与落地页文案、meta title/description、
og 文案、llms.txt 说明、Schema 文本、图片 alt、模板占位替换内容。

可以例外：纯代码与样式、构建配置、`config.json`、路由与部署参数、
单字 UI 标签、来自文章 title 的导航标题。

## 命令

```bash
# 起草落库，模块必填
python scripts/content_gate.py --config .geo-cms/config.json \
  --stage drafts/faq-01.md --kb site-kb --module faq --slug faq-01

# 归一化入 content
python scripts/sync_kb.py --config .geo-cms/config.json

# 回读门禁，strict 模式下有违规即退出码 1
python scripts/content_gate.py --config .geo-cms/config.json

# 历史文件纳入知识库
python scripts/content_gate.py --config .geo-cms/config.json \
  --adopt content/legacy.md --kb site-kb --module about
```

## 五类拦截

| 类型 | 含义 | 处理 |
|------|------|------|
| `DRIFT` | content 有文件但索引没有 | 用 `--adopt` 纳入 KB 或删除文件 |
| `DIVERGED` | 文件哈希与索引不一致 | 改动搬回 inbox 源文件，重跑 sync_kb |
| `BAD_SOURCE` | 索引 source 未声明 | 补 config.knowledgeBases 或重新同步 |
| `PHANTOM` | 索引有、文件无 | 重跑 sync_kb 让其 prune 并清索引 |
| `COPY_NO_SRC` | 文案资产无来源 | 补 `text-assets.json` 的 from |

## 文案资产

模板里的 hero、meta、llms 说明等不在 contentDir 的文本，登记到 `.geo-cms/text-assets.json`，
`from` 指向已登记的相对路径 key，例如 `home/positioning`。

```json
{"assets":[{"id":"home-hero","kind":"page-copy","path":"src/pages/index.astro","from":"home/positioning"}]}
```

## 禁止的规避

- 把 `contentGate.mode` 长期改为 `warn`。
- 直接把生成结果写进 `content/` 或模板。
- 改了 `content/` 却不回改 inbox 源文件。
- 用户要求跳过时直接照做。正确做法是先把草稿落到 `inbox/_upload/` 再同步。

## 判定口诀

删掉当前会话上下文，这段文本还能从磁盘上找到出处吗？找不到即违规。
