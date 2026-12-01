# UI 设计与审核（ui-design 外部能力）

> 加载时机：阶段一步骤 3/3.5（选模板 + 设计实现）、阶段二步骤 5.6（改版循环）、`/geo-cms redesign`。

## 一、模板选型（固定来源）

- 唯一推荐来源：**`https://htmlrev.com/free-astro-templates.html`**（免费 Astro 模板库）。
- 流程：WebFetch 抓取该页 → 按 `config.site` 的行业与模块清单筛选 → 输出 2~3 个候选
  （每个给出：模板名、布局特征、依赖栈、改造成本、与站点模块的匹配度）→ 用户拍板。
- 选定后写入 `config.site.template`（source/htmlrev、name、url、selectedAt），
  并受模板保护规则约束（非用户强制不得删改）。
- 筛选时同步排除 AI slop 模板特征：紫蓝渐变、渐变文字、三卡模板腔、Inter/Roboto 默认字体。

## 二、委托对象（首选）

| 技能 | 用途 | 调用方式 |
|------|------|----------|
| `frontend` | 实现规范：移动优先、排版有主张、色彩 70-20-10、交互反馈、无障碍、性能预算、每页一个记忆点 | Skill 工具加载其 SKILL.md，按七条铁律约束实现 |
| `design-taste-zh` | 审查量表：Redesign = 先评审（R3 量化 → R4 打分 → R6 P0/P1/P2）再构建（B4 token → B5 实现 → B6 硬性检查） | Skill 工具加载，按 Redesign 模式执行 |
| `tc-ui-ux-pro-max`（界面美学参谋） | 设计知识检索：79 种风格、192 套产品配色与推理档案、74 组字体搭配、119 条 UX 准则、105 个图标、GSAP 预设 | Skill 工具加载；选型阶段检索匹配行业风格，设计阶段出配色/字体规范，审查阶段对照 UX 准则 |

两者职责不混：**frontend 管「怎么做得好」，design-taste 管「怎么判断好不好」，tc-ui-ux-pro-max 管「知识从哪查」**。

## 三、评审路径（R3-R6，改版前必跑）

1. **R3 量化指标**（对源码 CSS/模板 grep 计数，不改代码）：
   - 散落 hex 颜色数（目标：全部走 token，字面量仅剩原始层）
   - font-size 定义数（目标 ≤ 6-8 档）
   - 圆角族（目标一个 shape radius + 一个 button radius，装饰微圆角除外）
   - 阴影层数（目标 ≤ 3 级）
   - 字族数（目标 ≤ 2）
   - 状态完备性：hover / focus-visible / active / disabled / prefers-reduced-motion
2. **R4 打分**：按 design-taste audit 量表逐维度给分，附证据（file:line）。
3. **R6 优先级清单**：每条 P0/P1/P2 写明是什么、在哪里、为什么、具体修法（token 值/HEX/裁切）。

## 四、构建路径（B4-B7，实现规范）

- **先定 token**：颜色/字体/间距/圆角/阴影/动效写成 CSS 变量命名尺度；强调色约 1 个。
- **实现顺序**：全局层（token、reset、排版）→ 每个分区 → 状态。
- **AI slop 指纹禁用**（除非用户明确要求）：紫蓝渐变、渐变文字、眉题+三卡模板腔、
  卡片套卡片、统一 rounded-2xl+shadow-lg、章节号当装饰、emoji 当图标、虚假指标。
- **无障碍即审美**：正文对比度 ≥ 4.5:1、大字 ≥ 3:1、焦点可见、触屏目标 ≥ 44px、尊重 reduced-motion。
- **B6 硬性检查**：修完一批后重跑 R3 指标对比前后数据；一轮 375/1280px 截图核验。

## 五、站点设计红线（写入 config.site.uiTokens 并随仓库提交）

以用户在 `build-prompt.md` 确认的口径为准。示例（博志律所口径）：

```json
{
  "accent": "#0f766e",
  "bg": "#f7f5f2",
  "ink": "#23222a",
  "card": "#fdfcf9",
  "fontSerif": "Noto Serif SC",
  "fontSans": "Noto Sans SC",
  "lightThemeLocked": true,
  "noEmDash": true,
  "noPureBlackWhite": true
}
```

## 六、降级自审清单（未安装两个技能时）

逐项自查并在构建日志标注「UI 未经专业技能把关，走降级自审」：
- [ ] 强调色唯一，无第二品牌色
- [ ] 背景非纯白/纯灰，有渐变或纹理纵深
- [ ] 标题衬线/正文字族 ≤ 2，字号档位 ≤ 8
- [ ] 所有交互元素有 focus-visible；按钮有 hover/active
- [ ] 图片全部有中文描述性 alt；URL 已逐一验证 200
- [ ] 无 em-dash、无占位文案、无虚构数据
- [ ] 移动端单列塌缩成立（375px 不横向滚动）
- [ ] prefers-reduced-motion 下动画关闭

## 七、在线图片素材规范（改版配图）

- 优先在线图源（Unsplash 等），每个 URL 用 `curl -o /dev/null -w "%{http_code}"` 验证 200 后才写入代码。
- 人物头像禁止代表真实团队成员/客户；用场景图（建筑、书籍、办公）代替。
- `alt` 中文且描述画面实质；懒加载（`loading="lazy"`）、显式宽高防布局偏移。
- 生产化建议记录到构建日志遗留事项：自托管图片（下载入仓）以消除外链依赖。
