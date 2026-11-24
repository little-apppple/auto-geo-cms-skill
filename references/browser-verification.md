# 上线后浏览器验收

首选 WorkBuddy 浏览器控制能力打开真实线上页面核对。
缺失时降级用 `verify_deploy.py`，并在构建日志标注「降级验收」。

## 验收范围

从 `.geo-cms/sync-manifest.json` 取本次 added 与 updated 的模块路径，
首页 `/` 必含。避免手填遗漏。

## 检查清单

### 可达性
- 首页 200，无重定向死循环。
- 本次更新页面 200，无 404。
- `robots.txt`、`llms.txt`、`sitemap.xml` 可访问。

### 内容
- 正文静态可见，无 JS 空白。
- 本次同步的模块内容出现且正确。
- FAQ 结论前置，答案首句即结论。
- 空模块已从导航移除。

### GEO
- Organization JSON-LD 全局存在。
- 内容页有 Article JSON-LD，FAQ 页有 FAQPage JSON-LD。
- 页脚 NAP 可见且与知识库联系我们模块一致。
- 图片有 alt，meta description 为答案句。

### 体验
- 关键图片加载正常。
- 移动端正文可读。

## 降级命令

```bash
python scripts/verify_deploy.py \
  --base-url https://你的域名/ \
  --pages /,/cases/,/faq/ \
  --report .geo-cms/verify-report.json
```

## 不通过处理

- 内容错误：回到阶段 3 修 inbox 源并重新同步。
- GEO 元素缺失：按订阅规则修源码，重新构建部署。
- 线上异常：用 EdgeOne 回滚，排查后再部署。

修复后必须重新验收，全通过才进入构建日志与回库。
