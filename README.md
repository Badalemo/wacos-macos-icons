# WacOS macOS Icons Catalog

Auto-updating open-source macOS icon catalog for **WacOS**, published as a lightweight searchable `index.json` + optimized PNGs on GitHub Pages.

- **Catalog URL:** `https://badalemo.github.io/wacos-macos-icons/index.json`
- **Auto-update schedule:** Weekly via GitHub Actions (`.github/workflows/sync-icons.yml`) and on every push to `main`.

## Included Open-Source Icon Sources

| Source | License | Description |
| --- | --- | --- |
| `vinceliuice/MacTahoe-icon-theme` | GPL-3.0 | macOS Tahoe-style app icons |
| `vinceliuice/WhiteSur-icon-theme` | GPL-3.0 | macOS Big Sur / Sequoia-style app icons (unique apps not already in MacTahoe, plus search aliases) |
| `chris1111/IconSet-Tahoe-Style-Linux-Mac` | MIT | Tahoe Liquid Glass PNG icon set |
| `custom/` | User | Custom `.png` / `.icns` icons added directly to this repository |

## Adding Your Own Icons

Drop `.png` or `.icns` files into [`custom/`](custom/) (for example `custom/My App.png`) and push to `main`. The next workflow run automatically cleans the app name, generates a 64×64 thumbnail + 256×256 icon, and adds it to `index.json`.

## License

This repository and build scripts are licensed under the **GNU General Public License v3.0** (`LICENSE`). Individual icon assets remain under their respective upstream open-source licenses (GPL-3.0 or MIT), documented in the generated `ATTRIBUTIONS.md`.
