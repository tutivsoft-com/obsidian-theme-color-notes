# Color Notes

An Obsidian theme with useful semantic colours and polished defaults.

Published version 3.4.2. The theme supports light and dark modes and requires Obsidian 1.15.1 or later. The preview screenshots were captured in Obsidian 1.15.1 on Windows.

## Preview

![Dark mode](screenshot.png)

![Light mode](screenshot-light.png)

## Install manually

1. Download `manifest.json` and `theme.css` from [the latest GitHub release](https://github.com/tutivsoft-com/obsidian-theme-color-notes/releases/latest).
2. Put both files in `.obsidian/themes/Color Notes/` in your vault.
3. Open **Settings > Appearance** and select **Color Notes**. Choose a supported base colour scheme.

## Check the source

With Python 3.9 or later and `tinycss2` installed, run `python -B -m unittest -v` from the repository root. The tests use the unpublished files in `next-release/` and check stylesheet structure, link and text contrast in both modes, mobile editor padding, and version metadata.

See the [browser regression check](docs/ui-qa/2026-12-17/README.md), the [Windows UI check](docs/ui-qa/2026-11-24/README.md), and the [original design plan](PLAN.md). [MIT license](LICENSE).

## Next source version

Source version 3.4.4. The editor keeps a single dotted marker on external links during hover. Test the [manifest](next-release/manifest.json) and [stylesheet](next-release/theme.css) together in a disposable vault. The root installation files remain at published version 3.4.2. This next version is not published.
