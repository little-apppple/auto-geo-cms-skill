# 初始化与配置（v2）

本文件细化阶段 0 与阶段 1 的完成判定。完整流程见 `references/overview.md`。

## 阶段 0 完成判定

- [ ] 已读取 `github`、`ima-mcp`、`edgeone-pages` 三个连接器状态。
- [ ] `check_deps.py --strict` 无 blocker，或所有 blocker 均已逐项处理并复测通过。
- [ ] ima 凭证存在且未写入仓库。
- [ ] EdgeOne CLI ≥ 1.2.30，`PAGES_SOURCE=skills` 已设置，`edgeone whoami` 账号正确。
- [ ] `verify_git.py` 输出 `READ_OK + WRITE_OK`。
- [ ] `config.capabilities` 已写入四类能力映射，每项含 `resolved`、`mode`、`checkedAt`。
- [ ] 用户确认依赖映射后进入阶段 1。

## 阶段 1 完成判定

- [ ] 已收集官网名称、行业、产品、目标客户、GitHub 仓库、EdgeOne 项目名。
- [ ] 已检索 5 到 8 个行业官网案例并记录证据。
- [ ] `.geo-cms/site-plan.md` 已生成，模块选择有依据。
- [ ] `init_site.py` 已生成 Astro starter、`.geo-cms/` 配置与模块 inbox。
- [ ] `config.specs.feedUrl` 已填，规则源可达；未部署时用仓库内 `geo-rules-site/feed.json`。
- [ ] `config.site.template` 记录为 `geo-cms-builtin-astro`，模板保护规则已告知用户。
- [ ] `prompts/build-prompt.md` 与 `prompts/article-prompt.md` 已落盘或用户明确暂缓。
- [ ] `.geo-cms/build-log.md`、`text-assets.json`、`specs/manifest.json` 已初始化。
- [ ] 用户已知晓文本落库回环与模块填写规则。
- [ ] 配置已提交到 GitHub。

## 配置落盘顺序

1. 先 `init_site.py` 生成基础配置和目录。
2. 阶段 0 的 dependency 检测结果写入 `config.capabilities`。
3. 阶段 1 的案例与模块结果写入 `config.site.modules` 与 `config.knowledgeBases[0].modules`，
   同时更新 `src/data/site.json`。
4. 规则站部署后回填 `config.specs.feedUrl` 与 `src/data/site.json.siteUrl`。
5. 首次提交：
   ```bash
   git add .geo-cms/ src/data/site.json package.json astro.config.mjs geo-rules-site/
   git commit -m "chore: init geo-cms v2 site"
   git push
   ```

## .gitignore

合并 `assets/geo-cms-gitignore.txt` 到仓库根 `.gitignore`：
忽略 `inbox/` 与报告文件，保留 `config.json`、`specs/`、`prompts/`、`build-log.md`、
`text-assets.json`、`site-plan.json` 相关状态。

## 中断恢复

- 未通过阶段 0：不要生成站点内容，先解决授权。
- 阶段 1 中途退出：已生成的目录和文件不会被覆盖，重跑 `init_site.py` 会补齐缺失文件。
- 配置已有但未完成：先读 `build-log.md` 最后一条，按遗留事项继续。
