#!/usr/bin/env python3
"""init_site.py - scaffold an out-of-the-box geo-cms v2 site repository.

Creates the Astro starter, .geo-cms state, module-shaped inbox and config.json.
Existing files are never overwritten unless --force is given.

Usage:
  python scripts/init_site.py --root /path/to/site-repo \
      --site-name "海棠科技官网" --repo https://github.com/org/site.git \
      --project haitang-site --feed-url https://rules.example.com/feed.json
"""
import argparse
import json
import os
import shutil
import sys
from datetime import date
from pathlib import Path

MODULES = {
    "home": ("首页", "一句话定位、核心卖点、首屏结论、全站统一口径"),
    "products": ("产品服务", "产品或服务名称、适用对象、核心能力、交付方式、价格口径"),
    "cases": ("案例", "客户行业、原始需求、实施方案、可量化结果、客户授权情况"),
    "credentials": ("资质", "资质名称、发证机构、编号、有效期、可公开范围"),
    "faq": ("问答", "用户真实问题、结论先行答案、补充依据、关联产品"),
    "about": ("关于我们", "公司定位、成立时间、团队与办公室、发展节点、使命与边界"),
    "contact": ("联系我们", "公司全称、地址、电话、邮箱、服务时间、地图链接"),
    "insights": ("新闻洞察", "文章标题、发布日期、核心结论、关键论据、作者"),
}
SKILL_ROOT = Path(__file__).resolve().parents[1]


def slugify(value):
    cleaned = "".join(ch.lower() if (ch.isascii() and ch.isalnum()) else "-" for ch in value.strip())
    while "--" in cleaned:
        cleaned = cleaned.replace("--", "-")
    return cleaned.strip("-") or "site"


def copy_tree(src, dst, force=False):
    if not src.exists():
        return 0
    count = 0
    for root, dirs, files in os.walk(src):
        dirs[:] = [d for d in dirs if d != "__pycache__"]
        rel = os.path.relpath(root, src)
        target_dir = dst if rel == "." else dst / rel
        target_dir.mkdir(parents=True, exist_ok=True)
        for fn in files:
            target = target_dir / fn
            if target.exists() and not force:
                continue
            shutil.copy2(Path(root) / fn, target)
            count += 1
    return count


def guide(module_key, label, fields, site_name):
    return (
        "---\n"
        f"title: {label}填写指南\n"
        f"date: {date.today()}\n"
        f"slug: {module_key}-guide\n"
        f"module: {module_key}\n"
        "draft: true\n"
        "---\n\n"
        f"# {label}模块填写指南\n\n"
        f"本文件只说明怎么填，不会上站。请在 ima 知识库「{site_name}」的「{label}」文件夹中，"
        "按一文件一主题新建条目，并把内容同步到本目录。\n\n"
        "## 必填信息\n\n"
        + "\n".join("- " + item.strip() for item in fields.split("、")) + "\n\n"
        "## 写作要求\n\n"
        "- 首段直接给结论，避免「了解更多」式空句。\n"
        "- 数字必须有出处和时间点，不能编造。\n"
        "- 问答模块使用「问题：」加「答案：」两段式，答案首句为结论。\n"
        "- 图片放在同级 assets 目录，使用标准 Markdown 语法并写清 alt。\n"
    )


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", required=True, help="target site repository root")
    ap.add_argument("--site-name", required=True, help="official site name, also the ima KB name")
    ap.add_argument("--repo", required=True, help="GitHub repository URL")
    ap.add_argument("--branch", default="main")
    ap.add_argument("--kb-id", default="")
    ap.add_argument("--project", default="", help="EdgeOne project name")
    ap.add_argument("--modules", default=",".join(MODULES.keys()))
    ap.add_argument("--feed-url", default="", help="GEO rules feed URL or local path")
    ap.add_argument("--site-url", default="", help="public site base URL for sitemap")
    ap.add_argument("--skip-rules-site", action="store_true")
    ap.add_argument("--force", action="store_true", help="overwrite existing scaffold files")
    args = ap.parse_args()

    root = Path(args.root).resolve()
    root.mkdir(parents=True, exist_ok=True)
    kb_id = args.kb_id or slugify(args.site_name)
    project = args.project or slugify(args.site_name)
    modules = [m.strip() for m in args.modules.split(",") if m.strip() in MODULES]
    if not modules:
        sys.exit("[init] no valid modules selected")

    copied = copy_tree(SKILL_ROOT / "assets" / "astro-starter", root, args.force)
    rules_copied = 0
    if not args.skip_rules_site:
        rules_copied = copy_tree(SKILL_ROOT / "geo-rules-site", root / "geo-rules-site", args.force)

    site_data = {
        "name": args.site_name,
        "siteUrl": args.site_url,
        "modules": [{"key": m, "label": MODULES[m][0]} for m in modules],
        "hero": {"title": args.site_name, "lead": "在这里填写一句可被直接引用的定位说明，内容需来自知识库首页模块。",
                 "cta": "查看案例"},
        "contact": {"name": args.site_name, "address": "待从知识库联系我们模块同步",
                    "phone": "待从知识库联系我们模块同步", "email": "待从知识库联系我们模块同步"},
    }
    (root / "src" / "data").mkdir(parents=True, exist_ok=True)
    (root / "src" / "data" / "site.json").write_text(
        json.dumps(site_data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    state = root / ".geo-cms"
    for name in ("specs", "prompts", "inbox", kb_id):
        (state / name).mkdir(parents=True, exist_ok=True)
    for m in modules:
        (state / "inbox" / kb_id / m).mkdir(parents=True, exist_ok=True)
        guide_path = state / "inbox" / kb_id / m / "_填写指南.md"
        if not guide_path.exists() or args.force:
            guide_path.write_text(guide(m, MODULES[m][0], MODULES[m][1], args.site_name), encoding="utf-8")

    config = {
        "version": "2.0",
        "site": {
            "name": args.site_name,
            "ssg": "astro",
            "contentDir": "content",
            "buildCmd": "npm run build",
            "outputDir": "dist",
            "staticExport": True,
            "siteUrl": args.site_url,
            "modules": [{"key": m, "label": MODULES[m][0]} for m in modules],
            "template": {"source": "geo-cms-builtin-astro", "name": "geo-cms Astro starter",
                         "url": "local://assets/astro-starter", "selectedAt": str(date.today())},
        },
        "git": {"provider": "github", "repo": args.repo, "localPath": ".", "branch": args.branch},
        "knowledgeBases": [{
            "id": kb_id,
            "type": "ima",
            "name": args.site_name,
            "inbox": f".geo-cms/inbox/{kb_id}",
            "format": "md",
            "modules": modules,
        }],
        "deployment": {"type": "edgeone-pages", "provider": "edgeone-makers",
                       "project": project, "distDir": "dist"},
        "capabilities": {},
        "specs": {"dir": ".geo-cms/specs", "feedUrl": args.feed_url, "lastUpdated": None},
        "contentGate": {"mode": "strict", "textAssets": ".geo-cms/text-assets.json"},
        "automation": {"enabled": False, "schedule": None, "lastGuidedAt": None},
    }
    config_path = state / "config.json"
    if not config_path.exists() or args.force:
        config_path.write_text(json.dumps(config, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    for rel, content in (
        ("text-assets.json", {"assets": []}),
        ("specs/manifest.json", {"entries": {}, "lastRun": None, "subscription": None}),
    ):
        p = state / rel
        if not p.exists() or args.force:
            p.write_text(json.dumps(content, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    log = state / "build-log.md"
    if not log.exists() or args.force:
        log.write_text(
            "# 构建日志（append-only）\n\n"
            "最新条目在文件末尾。每次更新回库前追加一条。\n\n"
            f"## {date.today()} 初始化\n\n"
            f"- 站点：{args.site_name}\n"
            f"- 代码库：GitHub {args.repo}\n"
            f"- 知识库：ima {args.site_name}，模块：{', '.join(MODULES[m][0] for m in modules)}\n"
            "- 阻塞项：依赖授权与内容完善尚未完成\n\n", encoding="utf-8")

    for rel, text in (
        ("build-prompt.md", "# 站点构建提示词\n\n请描述：目标受众、设计风格关键词、必须出现的页面、禁止改动项、品牌措辞边界。\n"),
        ("article-prompt.md", "# 文章写作提示词\n\n请描述：选题范围、固定结构、口吻、目标关键词、证据要求、去 AI 味要求。\n"),
    ):
        p = state / "prompts" / rel
        if not p.exists() or args.force:
            p.write_text(text, encoding="utf-8")

    print(json.dumps({
        "root": str(root),
        "siteName": args.site_name,
        "kbId": kb_id,
        "kbName": args.site_name,
        "modules": modules,
        "starterFilesCopied": copied,
        "rulesSiteFilesCopied": rules_copied,
        "config": str(config_path),
        "next": [
            "python scripts/check_deps.py --config .geo-cms/config.json --connectors <connectors.json> --strict",
            "python scripts/module_status.py --config .geo-cms/config.json",
        ],
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
