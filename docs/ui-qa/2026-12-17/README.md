# Color Notes browser checks, 17 December 2026

Headless Chromium loaded Obsidian 1.15.1 app.css followed by the theme in an offline synthetic document. The [browser check](../../../check_browser.py) uses simplified markup and layout in place of the workspace and CodeMirror. It exercises CSS in a browser. Native desktop and mobile apps, vault persistence and external navigation were outside this run.

## Results

All eight combinations passed for published 3.4.2 and unpublished 3.4.4, light and dark, at 610 × 510 and 390 × 620 with the mobile class on the narrower viewport. Five Python source tests passed for the unpublished files.

In 3.4.3 a hovered editor label gained a solid underline alongside its dotted border. A URL containing a label could draw two borders. Version 3.4.4 suppresses the hover underline and leaves the nested label responsible for its own marker. The browser checks cover both normal and hovered links and inspect the nested parent separately.

Each sheet shows 3.4.4. The top row covers reading, Live Preview and source. The bottom row covers tasks, controls and a selected nested URL.

| Layout | Dark | Light |
| --- | --- | --- |
| Desktop | [Dark desktop](desktop-dark.webp) | [Light desktop](desktop-light.webp) |
| Mobile | [Dark mobile](mobile-dark.webp) | [Light mobile](mobile-light.webp) |

The fixture follows local fragment links, checks heading colors and unresolved dashes, hovers external links, edits text, checks mobile padding, toggles a task both ways, validates an empty and filled input, and moves keyboard focus through a dialog and menu. Buttons illustrate focus only. No application commands run.

## Repeat

From the repository root, use Python with tinycss2, Pillow, Playwright and its Chromium browser installed. Supply a local Obsidian 1.15.1 application archive and a new output directory. Only the stylesheet is read from the archive.

```sh
python -B -m unittest -v
python -B check_browser.py path/to/obsidian-1.15.1.asar new-output
```
