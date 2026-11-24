# EdgeOne 部署

v2 固定 EdgeOne Makers 直接部署纯静态产物，不再讨论其他托管方案。

## 前置

1. EdgeOne Makers 连接器已启用，CLI ≥ 1.2.30，`edgeone whoami` 账号正确。
2. 所有 CLI 命令前设置 `PAGES_SOURCE=skills`。
3. `config.deployment.project` 已填，`distDir` 与 `config.site.outputDir` 一致，均为 `dist`。
4. `npm run build` 成功，`geo_check.py` 的 P0 为 0。
5. 产物为纯静态，根目录含 `robots.txt`、`llms.txt`、`sitemap.xml`。

## 流程

委托 `edgeone-pages-deploy` 技能执行，遵循其关键规则：

```bash
export PAGES_SOURCE=skills
edgeone -v
edgeone whoami
# 新项目
edgeone pages deploy -n <project-name>
# 已关联项目（存在 edgeone.json）
edgeone pages deploy
```

登录前先让用户选择 China 或 Global 站点。浏览器登录弹窗前先说明用途。
若出现账号串站，引导用户用其他账号登录或退出全部腾讯云控制台后重登。

## 部署结果

解析 CLI 输出中的 `EDGEONE_DEPLOY_URL`、`EDGEONE_PROJECT_ID` 与控制台链接。
访问 URL 必须保留完整查询参数，不得截断。
把 URL 记入构建日志，并用于浏览器验收。

预览域名在某些条件下可能受限，长期使用应绑定已备案的自定义域名。

## 失败与回滚

| 场景 | 处理 |
|------|------|
| 版本过低 | `npm install -g edgeone@latest`，复测 |
| 未登录 | 按技能流程重新登录，确认账号 |
| 构建失败 | 回到源码修复，禁止部署旧产物冒充新版本 |
| 部署中断 | 用 EdgeOne 平台版本回滚上一版 |
| 线上异常 | 先回滚，再排查，复验通过后才切回 |

## 部署后动作

进入浏览器验收，验收通过后追加构建日志并 GitHub 回库。
