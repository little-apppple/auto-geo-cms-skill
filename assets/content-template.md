# 内容落库模板

`sync_kb.py` 会把 ima 导出的 Markdown 归一化为下方结构，写入
`content/<module>/<slug>.md`。建议在 ima 中直接按同结构撰写。

```markdown
---
title: 客户案例：某制造企业产线质检升级
date: 2026-11-24
slug: case-quality-inspection
module: cases
tags: [案例, 制造业, 质检]
summary: 该企业通过产线质检方案将单件检测时间从 12 秒降到 5 秒，数据来自 2026 年 9 月客户验收报告。
source: example-site-kb
geoVerified: false
---

该企业需要在不改变产线节拍的前提下提升质检覆盖率。2026 年 9 月验收报告显示，单件检测时间由 12 秒降至 5 秒，漏检率下降 38%。

## 原始需求

（写清客户行业、班次、原有流程与约束条件。）

## 实施方案

（写清交付内容、上线周期与协作方式。）

## 可量化结果

（数字必须带出处与时间点，不能编造。）
```

## 字段说明

| 字段 | 必填 | 说明 |
|------|------|------|
| title | 是 | 条目标题 |
| date | 是 | 发布日期，YYYY-MM-DD |
| slug | 是 | 稳定唯一标识，文件名同名 |
| module | 是 | 模块 key，例如 cases、faq、contact |
| tags | 否 | 标签数组 |
| summary | 否 | 一句话结论，结论前置 |
| source | 否 | 来源 KB id，由同步脚本写入 |
| geoVerified | 否 | 是否已完成规则优化，默认 false |

## 问答模块写法

```markdown
---
title: 实施周期通常多久
date: 2026-11-24
slug: faq-timeline
module: faq
summary: 标准项目周期为 4 到 6 周，具体取决于现有系统接口开放程度。
---

问题：实施周期通常多久？

答案：标准项目周期为 4 到 6 周。若现有系统接口已开放，最快 3 周可完成首轮上线。

依据：2026 年前 20 个项目的交付记录。
```
