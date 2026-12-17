"""Run from the repository root with an Obsidian 1.15.1 archive and a new output directory."""

import json
import struct
import sys
from io import BytesIO
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

with open(sys.argv[1], "rb") as f:
    _, n, _, l = struct.unpack("<4I", f.read(16))
    # ASAR offsets are relative to the end of the padded JSON header.
    d = json.loads(f.read(l))["files"]
    x = d["app.css"]
    f.seek(8 + n + int(x["offset"]))
    base = f.read(x["size"]).decode()
with sync_playwright() as engine:
    browser = engine.chromium.launch()
    p = browser.new_page(viewport={"width": 720, "height": 560}, offline=True)
    p.set_default_timeout(2000)

    def css(s, k):
        return p.locator(s).evaluate("(e,k)=>getComputedStyle(e)[k]", k)

    def setup(folder, mode, mobile, content):
        p.set_content(
            f'<body class="theme-{mode} {"is-mobile" if mobile else "mod-windows"}"><main class="workspace-leaf-content">{content}</main></body>'
        )
        for style in [base, Path(folder, "theme.css").read_text(), layout]:
            p.add_style_tag(content=style)

    layout = """body{display:block;background:var(--background-primary)}
 main{padding:20px;max-width:700px;margin:auto}
 header{background:var(--background-secondary);padding:12px;color:var(--text-muted);margin-bottom:16px}
 .panel{padding:16px;background:var(--background-secondary);border-radius:8px}
 main .menu,main .modal{position:static;transform:none;width:auto;min-width:0}
 p{margin:12px 0}main .cm-contentContainer,main .cm-content,main .markdown-source-view{width:100%;max-width:100%;display:block!important;position:static} main .cm-content{white-space:normal;width:100%!important;flex:1 1 auto!important}
 .markdown-rendered :is(h1,h2,h3,h4,h5,h6){margin:10px 0}
 """
    reading = """<div class="markdown-rendered"><h1>Field colors</h1>
 <p><strong>Bold signal</strong>, <em>italic detail</em>, <mark>marked text</mark> and <code>code</code>.</p>
 <p><a class="internal-link" href="#map">Heading map</a> · <a class="internal-link is-unresolved" href="#missing">Missing note</a> · <a class="external-link" href="https://example.com/">Reference</a></p>
 <h2>Violet canopy</h2><h3>Green understory</h3><h4>Orange markers</h4><h5>Field protocol</h5><h6>Reference notes</h6></div>"""

    def editor(source):
        links = (
            '[Reference](<span class="cm-url">https://example.com</span>)'
            if source
            else '<span class="cm-link"><span class="cm-underline">Reference</span></span>'
        )
        return f"""<div class="markdown-source-view mod-cm6"><div class="cm-s-obsidian cm-contentContainer"><div class="cm-content" contenteditable="true">
  <p><span class="cm-header cm-header-1">{'# ' if source else ''}Field colors</span></p>
  <p><span class="cm-strong">Bold signal</span> and <span class="cm-em">italic detail</span></p>
  <p><span class="cm-hmd-internal-link"><span class="cm-underline">Heading map</span></span> · <span class="is-unresolved"><span class="cm-underline">Missing note</span></span></p>
  <p>{links}</p><p><span class="list-bullet"></span> Spring observations</p>
  </div></div></div>"""

    tasks = """<div class="markdown-rendered"><h2>Survey checklist</h2>
 <p><input type="checkbox"> Prepare the survey</p><p><input type="checkbox" checked> Record baseline</p>
 <div class="callout" data-callout="tip"><div class="callout-content">Check visibility before counting.</div></div>
 <pre><code><span class="token keyword">const</span> species = <span class="token string">"wren"</span></code></pre></div>"""
    controls = """<div class="modal"><h2>Observation</h2><input type="text" required placeholder="Layer"> <button class="mod-cta">Save</button></div>
 <p>Related notes</p><div class="menu"><button>Heading map</button> <button>Study lab</button></div>"""
    out = Path(sys.argv[2])
    out.mkdir()
    for mobile in [False, True]:
        w, h = (390, 620) if mobile else (610, 510)
        p.set_viewport_size({"width": w, "height": h})
        for folder in [".", "next-release"]:
            for mode in ["dark", "light"]:
                shots = []
                for title, content in [
                    ("Reading", reading),
                    ("Live Preview", editor(False)),
                    ("Source", editor(True)),
                    ("Tasks", tasks),
                    ("Controls", controls),
                ]:
                    setup(
                        folder,
                        mode,
                        mobile,
                        f"<header>Color Notes　 /　 {title}　 /　 {mode.title()}</header>"
                        + content,
                    )
                    p.mouse.move(1, 1)
                    if title == "Reading":
                        assert len({css(f"h{i}", "color") for i in range(1, 7)}) == 6
                        assert css(".is-unresolved", "textDecorationStyle") == "dashed"
                        p.click("a.internal-link:first-child")
                        assert p.url.endswith("#map")
                        p.click(".is-unresolved")
                        assert p.url.endswith("#missing")
                        target = ".external-link"
                    elif title in ["Live Preview", "Source"]:
                        target = (
                            ".cm-url" if title == "Source" else ".cm-link .cm-underline"
                        )
                        if mobile:
                            assert css(".cm-content", "paddingInlineStart") == "8px"
                        assert p.locator(".cm-content").bounding_box()["width"] > 300
                        p.focus(".cm-content")
                        p.keyboard.press("Control+End")
                        p.keyboard.insert_text(" • 12")
                        assert "12" in p.inner_text(".cm-content")
                    elif title == "Tasks":
                        box = p.locator("input").first
                        box.check()
                        assert box.is_checked()
                        box.uncheck()
                        assert not box.is_checked()
                    else:
                        assert not p.eval_on_selector("input", "e=>e.checkValidity()")
                        p.fill("input", "Canopy")
                        assert p.eval_on_selector("input", "e=>e.checkValidity()")
                        for selector in [
                            ".modal button",
                            ".menu button:first-child",
                            ".menu button:last-child",
                        ]:
                            p.keyboard.press("Tab")
                            assert (
                                p.locator(selector + ":focus-visible").count()
                                and css(selector, "outlineStyle") == "solid"
                            ), selector
                        p.keyboard.press("Shift+Tab")
                    if title in ["Reading", "Live Preview", "Source"]:
                        for hover in [False, True]:
                            if hover:
                                p.hover(target)
                            if folder != ".":
                                assert (
                                    css(target, "textDecorationLine") == "none"
                                    and css(target, "borderBottomStyle") == "dotted"
                                ), title
                            else:
                                assert css(target, "textDecorationStyle") == "dotted"
                    p.wait_for_timeout(120)
                    if folder != ".":
                        shots.append(Image.open(BytesIO(p.screenshot())))
                if shots:
                    setup(
                        folder,
                        mode,
                        mobile,
                        "<header>Color Notes　 /　 URL selection</header>"
                        + editor(True).replace(
                            "https://example.com",
                            '<span class="cm-underline">https://example.com</span>',
                        ),
                    )
                    p.hover(".cm-url .cm-underline")
                    assert css(".cm-url", "textDecorationLine") == "none"
                    assert css(".cm-url", "borderBottomStyle") == "none"
                    assert css(".cm-url .cm-underline", "borderBottomStyle") == "dotted"
                    assert css(".cm-url .cm-underline", "textDecorationLine") == "none"
                    p.locator(".cm-url .cm-underline").select_text()
                    shots.append(Image.open(BytesIO(p.screenshot())))
                    sheet = Image.new("RGB", (w * 3, h * 2), shots[0].getpixel((0, 0)))
                    for i, im in enumerate(shots):
                        sheet.paste(im, ((i % 3) * w, (i // 3) * h))
                    sheet.save(
                        out / f'{"mobile" if mobile else "desktop"}-{mode}.webp',
                        quality=85,
                    )
                print(folder, mode, w, "passed")
    browser.close()
