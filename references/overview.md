# v2 完整方案总览

本文件是 geo-cms v2 的方案说明，供 agent 首次运行或用户询问「这套流程怎么做」时加载。

## 定位

开箱即用的官网全流程技能，宿主固定为 WorkBuddy。用户负责授权与提供真实资料，
技能负责检测、脚手架、编排、门禁、部署、回库和定时更新引导。

## 六阶段与产物

| 阶段 | 输入 | 关键动作 | 主要产物 |
|------|------|----------|----------|
| 0 依赖检测与授权 | 用户授权操作 | 检测连接器与本地工具，逐项授权，验证 GitHub 读写 | `config.capabilities`、READ_OK + WRITE_OK |
| 1 案例与站点设计 | 行业、公司、仓库 | WebSearch 行业官网，划分通用模块，生成站点规划与脚手架 | `.geo-cms/site-plan.md`、Astro 项目、`geo-rules-site/` |
| 2 ima 建库与填充 | 官网名称、模块清单 | 建同名知识库与模块文件夹，逐模块引导用户补全 | ima 知识库、`.geo-cms/inbox/<kbId>/<module>/` |
| 3 同步与优化 | inbox 内容、规则订阅 | sync_kb、回环门禁、订阅规则、应用规则、二次门禁 | `content/`、`.geo-cms/specs/` |
| 4 构建部署验收 | 优化后源码 | Astro 构建、GEO 门禁、EdgeOne 部署、浏览器验收 | `dist/`、线上 URL、验收报告 |
| 5 回库与定时 | 验收通过 | 构建日志、commit push、引导定时任务 | `build-log.md`、automation |

## 数据流

```
行业案例检索 → site-plan.md（模块选择依据）
                       ↓
ima 知识库（官网名称）→ inbox/<kbId>/<module>/*.md
                       ↓ sync_kb.py
              content/<module>/<slug>.md + content-index.json
                       ↓ content_gate.py 回读校验
           Astro Content Collection → 静态产物 dist/
                       ↑
        geo-rules-site/feed.json → specs/（规则来源）
                       ↓
              EdgeOne 部署 → 浏览器验收
                       ↓
              GitHub 回库 + 定时任务
```

## 关键设计决策

1. **固定技术栈**：不再让用户在多个 SSG、知识库、托管平台间选择，降低首配门槛。
2. **规则订阅化**：GEO 规则从「每次临时检索」改为「订阅站点 + 版本化 feed」，
   口径稳定且可回溯。补充发现可进 `_inbox.md`，但不能覆盖订阅源。
3. **模块即目录**：ima 模块文件夹、inbox 模块目录、Astro 内容模块三段同构，
   用户填哪个模块，站内就更新哪个板块。
4. **一次只推一件事**：授权逐项、模块逐个、下一步建议 1 到 3 条，避免一次倾倒全部要求。
5. **保留落库回环**：v1.3 的硬约束继续生效，模块目录只是扩展了路径结构。

## 完成判定

- 阶段 0：`check_deps.py --strict` 无 blocker，GitHub `READ_OK + WRITE_OK`。
- 阶段 1：`site-plan.md` 存在，Astro 项目可构建，`feedUrl` 可访问。
- 阶段 2：`module_status.py` 全部 filled，或用户明确接受缺项且已记录。
- 阶段 3：sync-manifest 生成，两次 content_gate 通过，specs 有订阅版本。
- 阶段 4：geo-report P0 为 0，部署 URL 完整，浏览器验收通过。
- 阶段 5：build-log 追加，代码 push 成功，定时任务状态写回 config。
