#!/usr/bin/env python3
"""check_deps.py - inspect geo-cms v2 local prerequisites and declared authorizations.

Prints a JSON report. Never prints tokens, API keys or other secrets.
Connector state cannot be probed from Python. Pass it in via --connectors <json-file>
or on stdin, for example:
  {"github": {"enabled": true}, "ima": {"status": "connected"},
   "edgeone-pages": {"enabled": false}}

Usage:
  python scripts/check_deps.py --config .geo-cms/config.json
  python scripts/check_deps.py --connectors connectors.json --strict
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
from datetime import date
from pathlib import Path


def which(name):
    if os.name == "nt":
        candidates = [name, name + ".cmd", name + ".bat"]
        for candidate in candidates:
            found = shutil.which(candidate)
            if found:
                return found
    return shutil.which(name)


def resolved_name(name):
    if os.name == "nt":
        for suffix in (".cmd", ".bat"):
            if shutil.which(name + suffix):
                return name + suffix
    return name


def version(cmd):
    try:
        out = subprocess.run(cmd, capture_output=True, text=True, timeout=15)
        return (out.stdout or out.stderr).strip().splitlines()[0][:120]
    except Exception as exc:
        return "error: " + type(exc).__name__


def is_true(value):
    return value is True or (isinstance(value, str) and value.lower() in {"true", "yes", "1", "connected", "enabled"})


def connector_ok(state):
    if not isinstance(state, dict):
        return False
    if is_true(state.get("enabled")) and state.get("enabled") is not False:
        return True
    status = str(state.get("status", "")).lower()
    return status in {"connected", "enabled", "active", "ok"}


def ima_credentials():
    env_id = bool(os.environ.get("IMA_OPENAPI_CLIENTID"))
    env_key = bool(os.environ.get("IMA_OPENAPI_APIKEY"))
    home = Path.home()
    file_id = (home / ".config" / "ima" / "client_id").exists()
    file_key = (home / ".config" / "ima" / "api_key").exists()
    return {
        "configured": (env_id and env_key) or (file_id and file_key),
        "source": "env" if (env_id and env_key) else ("config-file" if (file_id and file_key) else "none"),
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default=".geo-cms/config.json")
    ap.add_argument("--connectors", help="JSON file with connector states; use - for stdin")
    ap.add_argument("--check-feed", action="store_true", help="probe the GEO rules feed URL")
    ap.add_argument("--strict", action="store_true", help="exit 1 when blockers exist")
    ap.add_argument("--fix", action="store_true",
                    help="attempt safe auto-install for fixable items (edgeone CLI, site npm deps); "
                         "connector authorization and system packages always stay user actions")
    args = ap.parse_args()

    connectors = {}
    if args.connectors:
        raw = sys.stdin.read() if args.connectors == "-" else Path(args.connectors).read_text(encoding="utf-8")
        try:
            connectors = json.loads(raw)
        except json.JSONDecodeError as exc:
            sys.exit("[deps] invalid connector JSON: " + str(exc))

    config = {}
    config_path = Path(args.config)
    if config_path.exists():
        try:
            config = json.loads(config_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            config = {}

    node = which("node")
    npm = which("npm")
    git = which("git")
    edgeone = which("edgeone")
    tools = {
        "python": {"ok": True, "version": sys.version.split()[0]},
        "node": {"ok": bool(node), "version": version([resolved_name("node"), "-v"]) if node else "missing"},
        "npm": {"ok": bool(npm), "version": version([resolved_name("npm"), "-v"]) if npm else "missing"},
        "git": {"ok": bool(git), "version": version([resolved_name("git"), "--version"]) if git else "missing"},
        "edgeone-cli": {"ok": bool(edgeone), "version": version([resolved_name("edgeone"), "-v"]) if edgeone else "missing"},
    }

    expected = {"github": "GitHub 仓库读写", "ima": "ima 知识库读写", "edgeone-pages": "EdgeOne 静态部署"}
    conn_report = {}
    for cid, purpose in expected.items():
        st = connectors.get(cid)
        conn_report[cid] = {"ready": connector_ok(st), "purpose": purpose, "state": st or "not supplied"}

    creds = ima_credentials()
    blockers = []
    actions = []
    auto_fixable = []
    if not conn_report["github"]["ready"]:
        blockers.append("github-connector")
        actions.append("在 WorkBuddy 左下角加号中启用 GitHub 连接器并完成授权，随后重新检测")
    if not conn_report["ima"]["ready"]:
        blockers.append("ima-connector")
        actions.append("在 WorkBuddy 左下角加号中启用 ima 连接器并完成授权，随后重新检测")
    if not conn_report["edgeone-pages"]["ready"]:
        blockers.append("edgeone-connector")
        actions.append("在 WorkBuddy 左下角加号中启用 EdgeOne Makers 连接器并完成授权，随后重新检测")
    if not creds["configured"]:
        blockers.append("ima-api-credentials")
        actions.append("在 https://ima.qq.com/agent-interface 获取 Client ID 与 API Key，写入 ~/.config/ima/")
    for name in ("node", "npm", "git"):
        if not tools[name]["ok"]:
            blockers.append(name + "-missing")
            if os.name == "nt":
                actions.append("运行 winget install --id Git.Git / OpenJS.NodeJS.LTS 安装 " + name + "（需用户在终端确认），或手动安装后重新检测")
            else:
                actions.append("用系统包管理器安装 " + name + " 后重新检测")
    if not tools["edgeone-cli"]["ok"]:
        auto_fixable.append("edgeone-cli-install")
        actions.append("自动安装：npm install -g edgeone@latest（可用 --fix 自动执行）")
    else:
        import re as _re
        match = _re.search(r"(\d+)\.(\d+)\.(\d+)", tools["edgeone-cli"]["version"])
        if match and tuple(int(x) for x in match.groups()) < (1, 2, 30):
            auto_fixable.append("edgeone-cli-upgrade")
            actions.append("自动升级：npm install -g edgeone@latest（当前低于 1.2.30，可用 --fix 自动执行）")

    caps = config.get("capabilities") or {}
    missing_caps = [k for k in ("kb-export", "geo-optimize", "deploy", "browser-verify") if not caps.get(k)]
    if config and missing_caps:
        blockers.append("capabilities-unresolved")
        actions.append("补齐 config.capabilities 中的 " + ", ".join(missing_caps))

    # site-local npm dependencies: auto-installable with --fix
    site_root = config_path.parent.parent if config_path.name == "config.json" and config_path.parent.name == ".geo-cms" else Path(".")
    site_pkg = site_root / "package.json"
    site_node_modules = site_root / "node_modules"
    site_deps_ready = not site_pkg.exists() or site_node_modules.exists()
    if not site_deps_ready:
        auto_fixable.append("site-npm-install")
        actions.append("自动安装站点依赖：" + str(site_root / "node_modules") + "（npm install，可用 --fix 自动执行）")

    auto_installed = []
    if args.fix and auto_fixable:
        if "edgeone-cli-install" in auto_fixable or "edgeone-cli-upgrade" in auto_fixable:
            try:
                subprocess.run([resolved_name("npm"), "install", "-g", "edgeone@latest"],
                               capture_output=True, text=True, timeout=600, shell=(os.name == "nt"))
                edgeone = which("edgeone")
                tools["edgeone-cli"] = {"ok": bool(edgeone),
                                        "version": version([resolved_name("edgeone"), "-v"]) if edgeone else "missing"}
                if tools["edgeone-cli"]["ok"]:
                    auto_installed.append("edgeone-cli")
                    blockers = [b for b in blockers if not b.startswith("edgeone-cli")]
                    actions = [a for a in actions if "edgeone@latest" not in a]
                else:
                    actions.append("edgeone CLI 自动安装失败，请手动运行 npm install -g edgeone@latest")
            except Exception as exc:
                actions.append("edgeone CLI 自动安装失败（" + type(exc).__name__ + "），请手动运行 npm install -g edgeone@latest")
        if "site-npm-install" in auto_fixable:
            try:
                subprocess.run([resolved_name("npm"), "install"], cwd=str(site_root),
                               capture_output=True, text=True, timeout=900, shell=(os.name == "nt"))
                if site_node_modules.exists():
                    auto_installed.append("site-npm-install")
                    blockers = [b for b in blockers if b != "site-npm-install"]
                    actions = [a for a in actions if "npm install，可用 --fix" not in a]
                else:
                    actions.append("站点依赖自动安装失败，请手动在 " + str(site_root) + " 运行 npm install")
            except Exception as exc:
                actions.append("站点依赖自动安装失败（" + type(exc).__name__ + "），请手动运行 npm install")

    feed_report = {"configured": False}
    feed_url = (config.get("specs") or {}).get("feedUrl") or ""
    if feed_url:
        feed_report = {"configured": True, "url": feed_url}
        if args.check_feed:
            from urllib.request import Request, urlopen
            try:
                if feed_url.startswith(("http://", "https://")):
                    with urlopen(Request(feed_url, headers={"User-Agent": "geo-cms/2.0"}), timeout=15) as resp:
                        payload = json.loads(resp.read().decode("utf-8"))
                else:
                    cfg_dir = config_path.parent
                    repo_root = cfg_dir.parent if cfg_dir.name == ".geo-cms" else cfg_dir
                    candidate = Path(feed_url)
                    if not candidate.is_absolute() and not candidate.exists():
                        candidate = repo_root / feed_url
                    payload = json.loads(candidate.read_text(encoding="utf-8"))
                feed_report["reachable"] = True
                feed_report["version"] = payload.get("version")
                feed_report["rules"] = len(payload.get("rules", []))
            except Exception as exc:
                feed_report["reachable"] = False
                feed_report["error"] = str(exc)[:200]
                blockers.append("rules-feed-unreachable")
                actions.append("检查 GEO 规则订阅地址，或改用仓库内 geo-rules-site/feed.json 本地路径")

    report = {
        "checkedAt": str(date.today()),
        "configFound": config_path.exists(),
        "tools": tools,
        "connectors": conn_report,
        "ima": creds,
        "rulesFeed": feed_report,
        "configCapabilities": caps,
        "siteDepsReady": site_deps_ready,
        "autoFixable": auto_fixable,
        "autoInstalled": auto_installed,
        "blockers": blockers,
        "nextActions": actions,
        "ready": not blockers,
    }
    print(json.dumps(report, ensure_ascii=False, indent=2))
    if args.strict and blockers:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
