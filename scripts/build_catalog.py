#!/usr/bin/env python3
"""Build a lightweight searchable macOS icon catalog for WacOS."""

from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys

try:
    from PIL import Image
except ImportError:
    Image = None

KNOWN_NAMES: dict[str, str] = {
    "1password": "1Password",
    "affinity-designer": "Affinity Designer",
    "affinity-photo": "Affinity Photo",
    "affinity-publisher": "Affinity Publisher",
    "alacritty": "Alacritty",
    "android-studio": "Android Studio",
    "anki": "Anki",
    "antigravity": "Antigravity",
    "anydesk": "AnyDesk",
    "appstore": "App Store",
    "arc": "Arc",
    "audacity": "Audacity",
    "authy": "Authy",
    "bitwarden": "Bitwarden",
    "blender": "Blender",
    "brave": "Brave Browser",
    "brave-browser": "Brave Browser",
    "calibre": "Calibre",
    "chatgpt": "ChatGPT",
    "chrome": "Google Chrome",
    "google-chrome": "Google Chrome",
    "chromium": "Chromium",
    "claude": "Claude",
    "clion": "CLion",
    "code": "Visual Studio Code",
    "vscode": "Visual Studio Code",
    "visual-studio-code": "Visual Studio Code",
    "cursor": "Cursor",
    "darktable": "darktable",
    "dbeaver": "DBeaver",
    "discord": "Discord",
    "docker": "Docker",
    "dropbox": "Dropbox",
    "edge": "Microsoft Edge",
    "microsoft-edge": "Microsoft Edge",
    "electron": "Electron",
    "element": "Element",
    "epic-games": "Epic Games",
    "excel": "Microsoft Excel",
    "microsoft-excel": "Microsoft Excel",
    "figma": "Figma",
    "filezilla": "FileZilla",
    "finder": "Finder",
    "firefox": "Firefox",
    "fooyin": "Fooyin",
    "foobar2000": "foobar2000",
    "freecad": "FreeCAD",
    "gemini": "Gemini",
    "ghostty": "Ghostty",
    "gimp": "GIMP",
    "git": "Git",
    "github": "GitHub",
    "github-desktop": "GitHub Desktop",
    "gitlab": "GitLab",
    "godot": "Godot",
    "goland": "GoLand",
    "google-drive": "Google Drive",
    "handbrake": "HandBrake",
    "heroic": "Heroic Games Launcher",
    "hyper": "Hyper",
    "icloud": "iCloud",
    "inkscape": "Inkscape",
    "insomnia": "Insomnia",
    "intellij": "IntelliJ IDEA",
    "idea": "IntelliJ IDEA",
    "iterm2": "iTerm2",
    "itunes": "iTunes",
    "jellyfin": "Jellyfin",
    "jetbrains-toolbox": "JetBrains Toolbox",
    "joplin": "Joplin",
    "kdenlive": "Kdenlive",
    "keepassxc": "KeePassXC",
    "kicad": "KiCad",
    "kitty": "kitty",
    "krita": "Krita",
    "launchpad": "Launchpad",
    "libreoffice": "LibreOffice",
    "libreoffice-calc": "LibreOffice Calc",
    "libreoffice-impress": "LibreOffice Impress",
    "libreoffice-writer": "LibreOffice Writer",
    "linear": "Linear",
    "lm-studio": "LM Studio",
    "localsend": "LocalSend",
    "logseq": "Logseq",
    "lutris": "Lutris",
    "mail": "Mail",
    "messages": "Messages",
    "minecraft": "Minecraft",
    "moonlight": "Moonlight",
    "mpv": "mpv",
    "music": "Music",
    "neovim": "Neovim",
    "nextcloud": "Nextcloud",
    "notes": "Notes",
    "notion": "Notion",
    "obs": "OBS Studio",
    "obs-studio": "OBS Studio",
    "obsidian": "Obsidian",
    "ollama": "Ollama",
    "onedrive": "OneDrive",
    "openai": "OpenAI",
    "opera": "Opera",
    "outlook": "Microsoft Outlook",
    "parsec": "Parsec",
    "photos": "Photos",
    "photoshop": "Adobe Photoshop",
    "plex": "Plex",
    "postman": "Postman",
    "powerpoint": "Microsoft PowerPoint",
    "powershell": "PowerShell",
    "premiere": "Adobe Premiere Pro",
    "prismlauncher": "Prism Launcher",
    "protonvpn": "Proton VPN",
    "proton-vpn": "Proton VPN",
    "pycharm": "PyCharm",
    "qbittorrent": "qBittorrent",
    "raycast": "Raycast",
    "retroarch": "RetroArch",
    "rider": "Rider",
    "roblox": "Roblox",
    "rustrover": "RustRover",
    "safari": "Safari",
    "settings": "System Settings",
    "system-settings": "System Settings",
    "signal": "Signal",
    "slack": "Slack",
    "spotify": "Spotify",
    "steam": "Steam",
    "stremio": "Stremio",
    "sublime-text": "Sublime Text",
    "sunshine": "Sunshine",
    "syncthing": "Syncthing",
    "tailscale": "Tailscale",
    "teams": "Microsoft Teams",
    "telegram": "Telegram",
    "terminal": "Terminal",
    "thunderbird": "Thunderbird",
    "ticktick": "TickTick",
    "todoist": "Todoist",
    "transmission": "Transmission",
    "trello": "Trello",
    "twitch": "Twitch",
    "ubuntu": "Ubuntu",
    "unity": "Unity",
    "vivaldi": "Vivaldi",
    "vlc": "VLC",
    "vmware": "VMware",
    "warp": "Warp",
    "webstorm": "WebStorm",
    "wechat": "WeChat",
    "wezterm": "WezTerm",
    "whatsapp": "WhatsApp",
    "windsurf": "Windsurf",
    "wireguard": "WireGuard",
    "word": "Microsoft Word",
    "microsoft-word": "Microsoft Word",
    "xcode": "Xcode",
    "youtube": "YouTube",
    "youtube-music": "YouTube Music",
    "zed": "Zed",
    "zen-browser": "Zen Browser",
    "zoom": "Zoom",
    "zotero": "Zotero",
}

TOKEN_CASE: dict[str, str] = {
    "ai": "AI",
    "api": "API",
    "cli": "CLI",
    "cpu": "CPU",
    "db": "DB",
    "dns": "DNS",
    "fps": "FPS",
    "ftp": "FTP",
    "git": "Git",
    "github": "GitHub",
    "gitlab": "GitLab",
    "gpu": "GPU",
    "gui": "GUI",
    "hd": "HD",
    "http": "HTTP",
    "https": "HTTPS",
    "icloud": "iCloud",
    "ide": "IDE",
    "im": "IM",
    "io": "IO",
    "ios": "iOS",
    "ip": "IP",
    "macos": "macOS",
    "md": "MD",
    "obs": "OBS",
    "os": "OS",
    "pdf": "PDF",
    "php": "PHP",
    "powershell": "PowerShell",
    "rgb": "RGB",
    "sdk": "SDK",
    "sql": "SQL",
    "ssh": "SSH",
    "svg": "SVG",
    "tv": "TV",
    "ui": "UI",
    "url": "URL",
    "usb": "USB",
    "ux": "UX",
    "vlc": "VLC",
    "vm": "VM",
    "vpn": "VPN",
    "vs": "VS",
    "vscode": "VS Code",
    "wifi": "Wi-Fi",
    "xml": "XML",
    "youtube": "YouTube",
    "chatgpt": "ChatGPT",
    "openai": "OpenAI",
    "whatsapp": "WhatsApp",
    "libreoffice": "LibreOffice",
}

REVERSE_DNS_PREFIXES = (
    "com.",
    "org.",
    "net.",
    "io.",
    "app.",
    "dev.",
    "me.",
    "uk.",
    "de.",
    "fr.",
    "jp.",
    "cn.",
    "xyz.",
)

SKIP_IMAGE_PARTS = {
    "screenshot",
    "screenshots",
    "preview",
    "previews",
    "banner",
    "logo",
    "demo",
    "mockup",
    "wallpaper",
    "readme",
    ".github",
}


def strip_known_suffixes(stem: str) -> str:
    s = stem.strip()
    patterns = (
        r"@2x$",
        r"@3x$",
        r"-symbolic$",
        r"_symbolic$",
        r"-icon$",
        r"_icon$",
        r"-macos$",
        r"_macos$",
        r"-tahoe$",
        r"_tahoe$",
        r"-dark$",
        r"_dark$",
        r"-light$",
        r"_light$",
        r"-\d{2,4}$",
        r"_\d{2,4}$",
    )
    changed = True
    while changed and s:
        changed = False
        for pat in patterns:
            ns = re.sub(pat, "", s, flags=re.IGNORECASE)
            if ns != s and ns:
                s = ns
                changed = True
    return s


def clean_app_name(stem: str) -> str:
    raw = strip_known_suffixes(stem)
    if not raw:
        raw = stem.strip()

    low = raw.lower()
    if low in KNOWN_NAMES:
        return KNOWN_NAMES[low]

    if low.startswith(REVERSE_DNS_PREFIXES) and "." in raw:
        parts = [p for p in raw.split(".") if p]
        if len(parts) >= 3:
            tail = parts[-1]
            if tail.lower() in {"desktop", "app", "client", "gui"} and len(parts) >= 4:
                candidate = parts[-2]
            else:
                candidate = tail
            cand_low = candidate.lower()
            if cand_low in KNOWN_NAMES:
                return KNOWN_NAMES[cand_low]
            raw = candidate

    raw = strip_known_suffixes(raw)
    low = raw.lower()
    if low in KNOWN_NAMES:
        return KNOWN_NAMES[low]

    # Split camelCase / PascalCase and delimiters
    spaced = re.sub(r"([a-z0-9])([A-Z])", r"\1 \2", raw)
    spaced = re.sub(r"([A-Z]+)([A-Z][a-z])", r"\1 \2", spaced)
    spaced = re.sub(r"[-_.]+", " ", spaced)
    tokens = [t for t in spaced.split() if t]
    if not tokens:
        return stem.strip() or "Icon"

    out_tokens: list[str] = []
    for tok in tokens:
        tl = tok.lower()
        if tl in TOKEN_CASE:
            out_tokens.append(TOKEN_CASE[tl])
        elif tok.isupper() and len(tok) <= 4:
            out_tokens.append(tok)
        elif any(c.isupper() for c in tok[1:]) and tok[0].isupper():
            out_tokens.append(tok)
        else:
            out_tokens.append(tok[0].upper() + tok[1:])
    return " ".join(out_tokens)


def normalize_key(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "", text.lower())


def make_slug(source_prefix: str, stem: str, used: set[str]) -> str:
    base = re.sub(r"[^a-z0-9-]+", "-", f"{source_prefix}-{stem.lower()}").strip("-")
    base = re.sub(r"-{2,}", "-", base)[:64] or source_prefix
    if base not in used:
        used.add(base)
        return base
    digest = hashlib.sha1(f"{source_prefix}:{stem}".encode("utf-8")).hexdigest()[:6]
    candidate = f"{base[:57]}-{digest}"
    n = 1
    while candidate in used:
        candidate = f"{base[:54]}-{digest}-{n}"
        n += 1
    used.add(candidate)
    return candidate


def collect_svg_groups(apps_dir: Path) -> list[tuple[Path, list[str]]]:
    if not apps_dir.is_dir():
        return []
    groups: dict[str, tuple[Path, list[str]]] = {}
    for entry in sorted(apps_dir.iterdir(), key=lambda p: p.name.lower()):
        if entry.suffix.lower() != ".svg":
            continue
        try:
            real = entry.resolve(strict=True)
        except OSError:
            continue
        if not real.is_file():
            continue
        key = str(real)
        if key not in groups:
            groups[key] = (real, [])
        groups[key][1].append(entry.stem)

    result: list[tuple[Path, list[str]]] = []
    for real, stems in groups.values():
        real_stem = real.stem
        ordered = [real_stem] + sorted((s for s in stems if s != real_stem), key=str.lower)
        # Deduplicate preserving order
        seen: set[str] = set()
        uniq = []
        for s in ordered:
            if s.lower() not in seen:
                seen.add(s.lower())
                uniq.append(s)
        result.append((real, uniq))
    return result


def build_tags(name: str, stems: list[str]) -> str:
    tokens: list[str] = []
    seen: set[str] = set()

    def add_tok(t: str) -> None:
        tl = t.strip().lower()
        if tl and tl not in seen:
            seen.add(tl)
            tokens.append(tl)

    for part in re.split(r"[^a-zA-Z0-9]+", name):
        add_tok(part)
    for stem in stems:
        add_tok(stem)
        for part in re.split(r"[^a-zA-Z0-9]+", stem):
            add_tok(part)
    return " ".join(tokens)


def render_png_pair_from_png(src: Path, icon_out: Path, thumb_out: Path) -> bool:
    if Image is None:
        shutil.copy2(src, icon_out)
        shutil.copy2(src, thumb_out)
        return True
    try:
        with Image.open(src) as im:
            im = im.convert("RGBA")
            w, h = im.size
            if w < 32 or h < 32:
                return False
            ratio = max(w, h) / max(1, min(w, h))
            if ratio > 1.65:
                return False
            full = im.copy()
            full.thumbnail((256, 256), Image.Resampling.LANCZOS)
            full.save(icon_out, format="PNG", optimize=True)
            thumb = im.copy()
            thumb.thumbnail((64, 64), Image.Resampling.LANCZOS)
            thumb.save(thumb_out, format="PNG", optimize=True)
        return True
    except Exception:
        return False


def render_png_pair_from_svg(src: Path, icon_out: Path, thumb_out: Path) -> bool:
    rsvg = shutil.which("rsvg-convert")
    if not rsvg:
        return False
    res = subprocess.run(
        [rsvg, "-w", "256", "-h", "256", "-o", str(icon_out), str(src)],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        check=False,
    )
    if res.returncode != 0 or not icon_out.is_file():
        return False
    if Image is not None:
        try:
            with Image.open(icon_out) as im:
                im = im.convert("RGBA")
                im.thumbnail((64, 64), Image.Resampling.LANCZOS)
                im.save(thumb_out, format="PNG", optimize=True)
            return True
        except Exception:
            pass
    res2 = subprocess.run(
        [rsvg, "-w", "64", "-h", "64", "-o", str(thumb_out), str(src)],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        check=False,
    )
    return res2.returncode == 0 and thumb_out.is_file()


def collect_png_files(root: Path) -> list[Path]:
    if not root.is_dir():
        return []
    out: list[Path] = []
    for path in sorted(root.rglob("*.png"), key=lambda p: str(p).lower()):
        parts_low = {p.lower() for p in path.parts}
        if parts_low & SKIP_IMAGE_PARTS:
            continue
        stem_low = path.stem.lower()
        if any(w in stem_low for w in ("screenshot", "banner", "preview", "showcase")):
            continue
        out.append(path)
    return out


def build_catalog(sources_dir: Path, custom_dir: Path, out_dir: Path, base_url: str, limit: int = 0) -> dict:
    icons_dir = out_dir / "icons"
    thumbs_dir = out_dir / "thumbs"
    if out_dir.exists():
        shutil.rmtree(out_dir)
    icons_dir.mkdir(parents=True, exist_ok=True)
    thumbs_dir.mkdir(parents=True, exist_ok=True)

    used_slugs: set[str] = set()
    entries: list[dict] = []
    covered_keys: dict[str, int] = {}
    tasks: list[tuple[str, Path, Path, Path, dict]] = []

    def queue_png(src: Path, prefix: str, source_name: str, license_name: str, stems: list[str], extra_dir: Path | None = None) -> None:
        if limit and len(tasks) >= limit:
            return
        name = clean_app_name(stems[0])
        slug = make_slug(prefix, stems[0], used_slugs)
        icon_rel = f"icons/{slug}.png"
        thumb_rel = f"thumbs/{slug}.png"
        meta = {
            "id": slug,
            "name": name,
            "source": source_name,
            "license": license_name,
            "tags": build_tags(name, stems),
            "thumb": thumb_rel,
            "url": icon_rel,
            "_norm": normalize_key(name),
        }
        tasks.append(("png", src, out_dir / icon_rel, out_dir / thumb_rel, meta))

    def queue_svg(src: Path, prefix: str, source_name: str, license_name: str, stems: list[str], merge_existing: bool = False) -> bool:
        name = clean_app_name(stems[0])
        norm = normalize_key(name)
        if merge_existing and norm in covered_keys:
            idx = covered_keys[norm]
            existing = entries[idx]
            merged = build_tags(existing["name"], existing["tags"].split() + stems)
            existing["tags"] = merged
            return False
        if limit and len(tasks) >= limit:
            return False
        slug = make_slug(prefix, stems[0], used_slugs)
        icon_rel = f"icons/{slug}.png"
        thumb_rel = f"thumbs/{slug}.png"
        meta = {
            "id": slug,
            "name": name,
            "source": source_name,
            "license": license_name,
            "tags": build_tags(name, stems),
            "thumb": thumb_rel,
            "url": icon_rel,
            "_norm": norm,
        }
        tasks.append(("svg", src, out_dir / icon_rel, out_dir / thumb_rel, meta))
        return True

    # 1. Custom user icons
    if custom_dir.is_dir():
        for p in collect_png_files(custom_dir):
            queue_png(p, "custom", "Custom", "User", [p.stem])

    # 2. Tahoe Liquid Glass PNGs (MIT)
    tahoe_dir = sources_dir / "IconSet-Tahoe-Style-Linux-Mac"
    for p in collect_png_files(tahoe_dir):
        queue_png(p, "tg", "Tahoe Glass", "MIT", [p.stem])

    # Run PNG tasks first so entries exist before SVG dedupe
    def run_task(t: tuple[str, Path, Path, Path, dict]) -> dict | None:
        kind, src, icon_out, thumb_out, meta = t
        ok = render_png_pair_from_png(src, icon_out, thumb_out) if kind == "png" else render_png_pair_from_svg(src, icon_out, thumb_out)
        return meta if ok else None

    with ThreadPoolExecutor(max_workers=min(8, (os.cpu_count() or 4))) as pool:
        futs = [pool.submit(run_task, t) for t in tasks]
        for fut in futs:
            meta = fut.result()
            if meta:
                norm = meta.pop("_norm")
                covered_keys.setdefault(norm, len(entries))
                entries.append(meta)

    tasks.clear()

    # 3. MacTahoe SVG icons (GPL-3.0)
    mactahoe_apps = sources_dir / "MacTahoe-icon-theme" / "src" / "apps" / "scalable"
    for real, stems in collect_svg_groups(mactahoe_apps):
        queue_svg(real, "mt", "MacTahoe", "GPL-3.0", stems, merge_existing=False)

    with ThreadPoolExecutor(max_workers=min(8, (os.cpu_count() or 4))) as pool:
        futs = [pool.submit(run_task, t) for t in tasks]
        for fut in futs:
            meta = fut.result()
            if meta:
                norm = meta.pop("_norm")
                covered_keys.setdefault(norm, len(entries))
                entries.append(meta)

    tasks.clear()

    # 4. WhiteSur SVG icons (GPL-3.0): merge aliases if already in MacTahoe, otherwise render unique WhiteSur icons
    whitesur_apps = sources_dir / "WhiteSur-icon-theme" / "src" / "apps" / "scalable"
    for real, stems in collect_svg_groups(whitesur_apps):
        queue_svg(real, "ws", "WhiteSur", "GPL-3.0", stems, merge_existing=True)

    with ThreadPoolExecutor(max_workers=min(8, (os.cpu_count() or 4))) as pool:
        futs = [pool.submit(run_task, t) for t in tasks]
        for fut in futs:
            meta = fut.result()
            if meta:
                norm = meta.pop("_norm")
                covered_keys.setdefault(norm, len(entries))
                entries.append(meta)

    source_rank = {"Custom": 0, "Tahoe Glass": 1, "MacTahoe": 2, "WhiteSur": 3}
    entries.sort(key=lambda e: (source_rank.get(e["source"], 9), e["name"].lower(), e["id"]))

    generated = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    base_url = base_url.rstrip("/")

    # Emit one compact JSON object per line inside "icons": [...] for fast streaming & zero-dep Rust parsing
    lines = [
        "{",
        f'  "version": 1,',
        f'  "generated": {json.dumps(generated)},',
        f'  "base_url": {json.dumps(base_url)},',
        f'  "count": {len(entries)},',
        '  "icons": [',
    ]
    for i, e in enumerate(entries):
        comma = "," if i + 1 < len(entries) else ""
        lines.append("    " + json.dumps(e, ensure_ascii=False, separators=(",", ":")) + comma)
    lines.append("  ]")
    lines.append("}")

    (out_dir / "index.json").write_text("\n".join(lines) + "\n", encoding="utf-8")
    (out_dir / ".nojekyll").write_text("", encoding="utf-8")

    repo_root = Path(__file__).resolve().parent.parent
    lic = repo_root / "LICENSE"
    if lic.is_file():
        shutil.copy2(lic, out_dir / "LICENSE")

    counts: dict[str, int] = {}
    for e in entries:
        counts[e["source"]] = counts.get(e["source"], 0) + 1

    attr = [
        "# Attributions & Licenses",
        "",
        f"Generated: `{generated}` — Total icons: **{len(entries)}**",
        "",
        "- **MacTahoe-icon-theme** (`vinceliuice/MacTahoe-icon-theme`) — GPL-3.0",
        "- **WhiteSur-icon-theme** (`vinceliuice/WhiteSur-icon-theme`) — GPL-3.0",
        "- **IconSet-Tahoe-Style-Linux-Mac** (`chris1111/IconSet-Tahoe-Style-Linux-Mac`) — MIT",
        "- **Custom** (`custom/`) — User-provided icons",
        "",
        "## Counts by Source",
        "",
    ]
    for k, v in sorted(counts.items()):
        attr.append(f"- **{k}**: {v}")
    (out_dir / "ATTRIBUTIONS.md").write_text("\n".join(attr) + "\n", encoding="utf-8")

    html = (
        "<!doctype html><meta charset='utf-8'><title>WacOS macOS Icons Catalog</title>"
        "<style>body{font-family:-apple-system,Segoe UI,sans-serif;max-width:680px;margin:48px auto;padding:0 20px;line-height:1.5}</style>"
        f"<h1>WacOS macOS Icons Catalog</h1><p>Icons indexed: <strong>{len(entries)}</strong><br>"
        f"Generated: <code>{generated}</code></p>"
        "<p><a href='index.json'>index.json</a> &middot; <a href='ATTRIBUTIONS.md'>ATTRIBUTIONS.md</a></p>"
    )
    (out_dir / "index.html").write_text(html, encoding="utf-8")

    return {"count": len(entries), "counts": counts, "generated": generated}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Build WacOS macOS icon catalog")
    ap.add_argument("--sources-dir", type=Path, required=True)
    ap.add_argument("--custom-dir", type=Path, required=True)
    ap.add_argument("--out-dir", type=Path, required=True)
    ap.add_argument("--base-url", type=str, default="https://badalemo.github.io/wacos-macos-icons")
    ap.add_argument("--limit", type=int, default=0)
    args = ap.parse_args(argv)

    summary = build_catalog(args.sources_dir, args.custom_dir, args.out_dir, args.base_url, args.limit)
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
