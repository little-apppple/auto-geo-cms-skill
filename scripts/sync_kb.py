#!/usr/bin/env python3
"""sync_kb.py - normalize KB exports in inbox and merge into the Astro content dir.

v2 adds module-aware nested inboxes: .geo-cms/inbox/<kbId>/<module>/<slug>.md
It writes content/<module>/<slug>.md and uses that relative path as the index key,
so content_gate.py can keep verifying every file with the same key.
Flat inbox files remain supported and are indexed as <slug>.
"""
import argparse
import hashlib
import json
import os
import re
from datetime import date


def load_config(p):
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def parse_frontmatter(text):
    if text.startswith("---"):
        m = re.match(r"^---\s*\n(.*?)\n---\s*\n?(.*)$", text, re.S)
        if m:
            fm_raw, body = m.group(1), m.group(2)
            fm = {}
            for line in fm_raw.splitlines():
                if ":" in line:
                    k, v = line.split(":", 1)
                    fm[k.strip()] = v.strip().strip('"').strip("'")
            return fm, body
    return {}, text


def ensure_frontmatter(fm, body, filename, module):
    if "title" not in fm:
        m = re.search(r"^#\s+(.+)$", body, re.M)
        fm["title"] = (m.group(1).strip() if m else filename)
    if "slug" not in fm:
        fm["slug"] = re.sub(r"\.md$", "", filename)
    if "date" not in fm:
        fm["date"] = str(date.today())
    if "tags" not in fm:
        fm["tags"] = []
    if module and "module" not in fm:
        fm["module"] = module
    fm.setdefault("summary", "")
    fm.setdefault("geoVerified", False)
    fm.setdefault("source", "kb")
    return fm


def dump_frontmatter(fm, body):
    lines = ["---"]
    for k, v in fm.items():
        if isinstance(v, list):
            if v and all(isinstance(x, dict) for x in v):
                lines.append(f"{k}: {json.dumps(v, ensure_ascii=False)}")
            else:
                lines.append(f'{k}: [{", ".join(str(x) for x in v)}]')
        elif v == "":
            lines.append(f'{k}: ""')
        else:
            lines.append(f"{k}: {v}")
    lines.append("---")
    return "\n".join(lines) + "\n\n" + body


def sha256(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def iter_inbox(inbox):
    for root, dirs, files in os.walk(inbox):
        dirs[:] = [d for d in dirs if not d.startswith(("_", "."))]
        for fn in sorted(files):
            if not fn.endswith(".md") or fn.startswith(("_", ".")):
                continue
            fp = os.path.join(root, fn)
            rel = os.path.relpath(fp, inbox).replace(os.sep, "/")
            parts = rel.split("/")
            module = parts[0] if len(parts) > 1 else ""
            yield fp, module


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default=".geo-cms/config.json")
    ap.add_argument("--no-prune", action="store_true", help="disable orphan pruning")
    args = ap.parse_args()
    cfg = load_config(args.config)
    cfg_dir = os.path.dirname(os.path.abspath(args.config))
    repo_root = os.path.dirname(cfg_dir) if os.path.basename(cfg_dir) == ".geo-cms" else cfg_dir
    content_dir = os.path.join(repo_root, cfg["site"]["contentDir"])
    os.makedirs(content_dir, exist_ok=True)

    index_path = os.path.join(repo_root, ".geo-cms", "content-index.json")
    index = {"entries": {}}
    if os.path.exists(index_path):
        try:
            index = json.load(open(index_path, encoding="utf-8"))
            index.setdefault("entries", {})
        except Exception:
            index = {"entries": {}}

    manifest = {"added": [], "updated": [], "skipped": [], "pruned": [], "conflicts": []}
    seen = set()
    today = str(date.today())

    kbs = list(cfg.get("knowledgeBases", []))
    upload_inbox = os.path.join(repo_root, ".geo-cms", "inbox", "_upload")
    if os.path.isdir(upload_inbox) and not any(
            os.path.basename(str(kb.get("inbox", "")).rstrip("/")) == "_upload" for kb in kbs):
        kbs.append({"id": "_upload", "type": "markdown",
                    "inbox": ".geo-cms/inbox/_upload"})

    for kb in kbs:
        inbox = os.path.join(repo_root, kb.get("inbox", f".geo-cms/inbox/{kb['id']}"))
        if not os.path.isdir(inbox):
            continue
        for fp, module in iter_inbox(inbox):
            text = open(fp, encoding="utf-8").read()
            fm, body = parse_frontmatter(text)
            fm = ensure_frontmatter(fm, body, os.path.basename(fp), module)
            fm["source"] = kb["id"]
            slug = fm["slug"]
            key = f"{module}/{slug}" if module else slug
            seen.add(key)
            content = dump_frontmatter(fm, body)
            digest = sha256(content)
            target = os.path.join(content_dir, *key.split("/")) + ".md"
            os.makedirs(os.path.dirname(target), exist_ok=True)

            prev = index["entries"].get(key)
            if os.path.exists(target):
                old = open(target, encoding="utf-8").read()
                if old == content:
                    manifest["skipped"].append(key)
                else:
                    manifest["updated"].append(key)
                    if prev and prev.get("source") != kb["id"]:
                        manifest["conflicts"].append(key)
            else:
                manifest["added"].append(key)

            with open(target, "w", encoding="utf-8") as f:
                f.write(content)
            index["entries"][key] = {
                "title": fm.get("title", slug),
                "source": kb["id"],
                "module": module or "home",
                "hash": digest,
                "lastSync": today,
                "origin": "kb",
            }

    if not args.no_prune:
        for key in list(index["entries"].keys()):
            meta = index["entries"][key]
            if meta.get("origin") == "kb" and key not in seen:
                target = os.path.join(content_dir, *key.split("/")) + ".md"
                if os.path.exists(target):
                    os.remove(target)
                    manifest["pruned"].append(key)
                del index["entries"][key]

    os.makedirs(os.path.dirname(index_path), exist_ok=True)
    with open(index_path, "w", encoding="utf-8") as f:
        json.dump(index, f, ensure_ascii=False, indent=2)

    out = os.path.join(repo_root, ".geo-cms", "sync-manifest.json")
    with open(out, "w", encoding="utf-8") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=2)
    print(json.dumps(manifest, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    main()
