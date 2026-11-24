#!/usr/bin/env python3
"""fetch_geo_specs.py - cache GEO rules from a subscribed feed and local findings.

The skill does not author GEO rules. Rules come from two sources:
  1. a subscribed rules website (JSON feed, see geo-rules-site/feed.json)
  2. agent findings from WebSearch or a GEO skill, written into specs/_inbox.md

Both are merged into topic files and manifest.json, de-duplicated by TAG.

Usage:
  python scripts/fetch_geo_specs.py --init  --config .geo-cms/config.json
  python scripts/fetch_geo_specs.py --merge --config .geo-cms/config.json
  python scripts/fetch_geo_specs.py --append --config .geo-cms/config.json
  python scripts/fetch_geo_specs.py --subscribe https://example.com/feed.json \
      --specs-dir .geo-cms/specs
"""
import argparse
import json
import os
import re
from datetime import date
from pathlib import Path
from urllib.request import Request, urlopen

TOPIC_MAP = {
    "GEO-BOT": "robots.md",
    "GEO-LLMS": "llms.md",
    "SCHM": "schema.md",
    "GEO-FAQ": "content.md",
    "GEO-CITE": "content.md",
    "GEO-LOCAL": "content.md",
    "GEO-META": "content.md",
    "GEO-MULTI": "content.md",
    "GEO-TECH": "technical.md",
}

ENTRY_RE = re.compile(
    r"^\s*-\s*\[([A-Z0-9-]+)\]\s*(.+?)\s*"
    r"(?:\(source:\s*(\S+?)\s*;?\s*updated:\s*(\S+?)\))?\s*$",
    re.S,
)


def parse_inbox(path):
    entries = []
    if not os.path.exists(path):
        return entries
    for line in open(path, encoding="utf-8"):
        m = ENTRY_RE.match(line)
        if m:
            tag, desc, src, upd = m.groups()
            entries.append({
                "tag": tag,
                "desc": desc.strip(),
                "source": (src or "").strip(")"),
                "updated": (upd or str(date.today())).strip(")"),
            })
    return entries


def topic_file(tag):
    for prefix, fn in TOPIC_MAP.items():
        if tag.startswith(prefix):
            return fn
    return "technical.md"


def write_entry(specs, tf, tag, line):
    tpath = os.path.join(specs, tf)
    kept = []
    if os.path.exists(tpath):
        kept = [l for l in open(tpath, encoding="utf-8") if f"[{tag}]" not in l]
    with open(tpath, "w", encoding="utf-8") as f:
        f.writelines(kept)
        f.write(line)


def load_manifest(specs):
    mp = os.path.join(specs, "manifest.json")
    if os.path.exists(mp):
        try:
            return json.load(open(mp, encoding="utf-8"))
        except json.JSONDecodeError:
            pass
    return {"entries": {}}


def load_feed(source):
    if source.startswith(("http://", "https://")):
        with urlopen(Request(source, headers={"User-Agent": "geo-cms/2.0"}), timeout=20) as resp:
            return json.loads(resp.read().decode("utf-8"))
    return json.loads(Path(source).read_text(encoding="utf-8"))


def feed_to_entries(payload):
    entries = []
    for rule in payload.get("rules", []):
        tag = rule.get("tag")
        if not tag:
            continue
        title = rule.get("title", "")
        detail = rule.get("detail", "")
        desc = f"{title}：{detail}" if detail else title
        entries.append({
            "tag": tag,
            "desc": desc,
            "source": rule.get("source") or payload.get("source") or "n/a",
            "updated": rule.get("updated") or payload.get("updatedAt") or str(date.today()),
        })
    return entries


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--specs-dir", default=".geo-cms/specs")
    ap.add_argument("--config", default=".geo-cms/config.json")
    ap.add_argument("--subscribe", help="feed URL, local path, or 'config'")
    ap.add_argument("--no-feed", action="store_true", help="do not refresh the subscribed feed")
    ap.add_argument("--init", action="store_true")
    ap.add_argument("--merge", action="store_true")
    ap.add_argument("--append", action="store_true")
    args = ap.parse_args()

    cfg = {}
    if os.path.exists(args.config):
        try:
            cfg = json.loads(Path(args.config).read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            cfg = {}

    # Default specs dir follows the config location, not the current shell cwd.
    cfg_dir = os.path.dirname(os.path.abspath(args.config))
    repo_root = os.path.dirname(cfg_dir) if os.path.basename(cfg_dir) == ".geo-cms" else cfg_dir
    specs_dir = args.specs_dir
    if specs_dir == ".geo-cms/specs" and cfg:
        configured = (cfg.get("specs") or {}).get("dir", specs_dir)
        specs_dir = configured if os.path.isabs(configured) else os.path.join(repo_root, configured)
    specs = os.path.abspath(specs_dir)
    os.makedirs(specs, exist_ok=True)

    feed_url = args.subscribe
    if feed_url == "config":
        feed_url = (cfg.get("specs") or {}).get("feedUrl") or ""
    elif not feed_url and not args.no_feed:
        feed_url = (cfg.get("specs") or {}).get("feedUrl") or ""

    if feed_url and not re.match(r"^[a-zA-Z]+://", feed_url) and not os.path.isabs(feed_url):
        candidate = os.path.join(repo_root, feed_url)
        if os.path.exists(candidate):
            feed_url = candidate

    subscription = {"lastSync": str(date.today()), "url": feed_url or None}
    if feed_url and not args.no_feed:
        try:
            payload = load_feed(feed_url)
            feed_entries = feed_to_entries(payload)
            feed_path = os.path.join(specs, "_feed_inbox.md")
            with open(feed_path, "w", encoding="utf-8") as f:
                for e in feed_entries:
                    f.write(f'- [{e["tag"]}] {e["desc"]} '
                            f'(source: {e["source"]}; updated: {e["updated"]})\n')
            subscription.update({
                "status": "ok",
                "version": payload.get("version"),
                "updatedAt": payload.get("updatedAt"),
                "ruleCount": len(feed_entries),
            })
        except Exception as exc:
            subscription.update({"status": "error", "error": str(exc)[:300]})
            feed_path = os.path.join(specs, "_feed_inbox.md")
            if not os.path.exists(feed_path):
                open(feed_path, "w", encoding="utf-8").close()

    inbox = os.path.join(specs, "_inbox.md")
    feed_inbox = os.path.join(specs, "_feed_inbox.md")
    manifest = load_manifest(specs)
    manifest.setdefault("entries", {})
    existing = set(manifest["entries"].keys())

    mode = "append" if args.append else ("init" if args.init else "merge")
    entries = parse_inbox(inbox) + parse_inbox(feed_inbox)
    added, updated, skipped = [], [], []

    for e in entries:
        tf = topic_file(e["tag"])
        line = f'- [{e["tag"]}] {e["desc"]} (source: {e["source"] or "n/a"}; updated: {e["updated"]})\n'
        if e["tag"] in existing:
            if mode == "append":
                skipped.append(e["tag"])
                continue
            updated.append(e["tag"])
        else:
            added.append(e["tag"])
        write_entry(specs, tf, e["tag"], line)
        existing.add(e["tag"])
        manifest["entries"][e["tag"]] = {
            "file": tf,
            "updated": e["updated"],
            "source": e["source"],
        }

    manifest["lastRun"] = str(date.today())
    manifest["subscription"] = subscription
    with open(os.path.join(specs, "manifest.json"), "w", encoding="utf-8") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=2)
    with open(os.path.join(specs, "subscription.json"), "w", encoding="utf-8") as f:
        json.dump(subscription, f, ensure_ascii=False, indent=2)

    if os.path.exists(inbox):
        os.remove(inbox)

    print(json.dumps({
        "mode": mode,
        "added": added,
        "updated": updated,
        "skipped": skipped,
        "subscription": subscription,
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    main()
