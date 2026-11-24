#!/usr/bin/env python3
"""module_status.py - report how complete each ima module folder is.

Guides the user to fill modules one by one. Guide files beginning with _
are ignored. Returns exit code 0 always so it can be used as a status probe.
"""
import argparse
import json
import sys
from pathlib import Path


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default=".geo-cms/config.json")
    args = ap.parse_args()
    cfg_path = Path(args.config)
    cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
    cfg_dir = cfg_path.parent
    repo_root = cfg_dir.parent if cfg_dir.name == ".geo-cms" else cfg_dir
    modules = cfg.get("site", {}).get("modules") or []
    if not modules:
        sys.exit("[status] no modules declared in config.site.modules")

    kbs = cfg.get("knowledgeBases") or []
    results = []
    for mod in modules:
        key = mod.get("key") if isinstance(mod, dict) else mod
        label = mod.get("label", key) if isinstance(mod, dict) else key
        files = []
        for kb in kbs:
            inbox = repo_root / kb.get("inbox", f".geo-cms/inbox/{kb['id']}") / key
            if inbox.is_dir():
                files += [str(p.relative_to(repo_root)).replace("\\", "/")
                          for p in sorted(inbox.glob("*.md")) if not p.name.startswith("_")]
        results.append({
            "key": key,
            "label": label,
            "fileCount": len(files),
            "status": "filled" if files else "empty",
            "files": files,
        })

    empty = [r["label"] for r in results if r["status"] == "empty"]
    report = {
        "modules": results,
        "filled": len(results) - len(empty),
        "total": len(results),
        "nextModule": empty[0] if empty else None,
        "nextAction": ("请先在 ima 知识库对应模块补充一条真实内容，再同步到 inbox"
                       if empty else "所有模块已有内容，可执行内容同步与 GEO 优化"),
    }
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
