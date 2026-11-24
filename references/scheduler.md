# 定时更新任务引导

## 触发时机

仅在首次完整跑通并部署成功后引导一次。用 `AskUserQuestion` 询问：
「要不要设定定时任务，让官网按固定节奏检查 ima 知识库并更新上线？」

选项：`每周一 09:00（推荐）`、`每天 09:00`、`暂不设置`。
用户拒绝时把 `config.automation.enabled` 记为 false，不再重复打扰。

## 创建任务

用户同意后用 `automation_update` 创建 recurring 任务：

```
mode: create
scheduleType: recurring
rrule: FREQ=WEEKLY;BYDAY=MO;BYHOUR=9;BYMINUTE=0
name: <官网名称> 官网自动更新
status: ACTIVE
```

每天方案用 `FREQ=DAILY;BYHOUR=9;BYMINUTE=0`。
多个工作日合并为一条任务，用逗号分隔 `BYDAY`，不要建多条。

## prompt 必须自包含

未来执行时看不到当前对话，因此 prompt 里写死：官网名称、仓库绝对路径、
`.geo-cms/config.json` 路径、规则订阅地址、完整更新步骤、汇报要求。
不要在 prompt 里写调度信息，调度由 rrule 负责。

示例：

```
对「海棠科技官网」执行 geo-cms v2 更新循环。
仓库路径：D:/workspace/sites/haitang-site
配置：.geo-cms/config.json
规则订阅：https://rules.example.com/feed.json
步骤：
1. 读取 .geo-cms/build-log.md 最后一条，确认遗留事项。
2. 检查 github、ima、edgeone-pages 连接器状态；未授权则停止并报告，不代授权。
3. 从 ima 知识库「海棠科技官网」按模块导出更新内容到 .geo-cms/inbox/对应模块目录。
4. 运行 sync_kb.py，再运行 content_gate.py；门禁不通过则停止并报告原因。
5. 运行 fetch_geo_specs.py 同步订阅规则，按 .geo-cms/specs/ 的 P0/P1 规则检查源码。
6. 再次运行 content_gate.py，通过后运行 npm run build 与 geo_check.py；P0 未清零不得部署。
7. 按 edgeone-pages-deploy 流程部署 dist/，保留完整部署 URL。
8. 用浏览器能力验收首页与本次更新页面，未通过则修复后重部署。
9. 追加 build-log.md，git commit 并 push。
10. 汇报更新模块、规则版本、线上 URL、验收结果与遗留事项。
```

## 写回配置

创建成功后：

```json
"automation": {
  "enabled": true,
  "schedule": "FREQ=WEEKLY;BYDAY=MO;BYHOUR=9;BYMINUTE=0",
  "lastGuidedAt": "2026-11-24"
}
```

同时把任务 id 记入 `config.automation.taskId`，方便后续更新或暂停。

## 暂停与修改

用户说「暂停定时更新」时，用 `automation_update` 的 update 模式把 status 改为 PAUSED，
并同步 `config.automation.enabled=false`。用户说「改成每天」时更新 rrule，
不要新建重复任务。删除前先确认用户意图。

## 无人值守边界

定时任务仍遵守全部硬约束：
- 连接器掉授权即停止并报告，不尝试代授权。
- 门禁不通过即停止，不自动降级为 warn。
- 内容缺失或来源不明即停止，不编造文案。
- 每次运行必须追加构建日志，方便回溯。
