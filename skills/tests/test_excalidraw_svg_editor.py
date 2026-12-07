# ---------------------------------------------------------------------------
# Description   : Verify embedded SVG-rendered PNG in the Excalidraw editor
# Context       : Agent Toolkit offline diagram rendering
# Author        : Greg Tate & coding agent
# Last Modified : 2026-12-07
# Revision History:
#   2026-12-07 - Check native crop and scale records after editor import
#   2026-12-06 - Verify standalone and PNG imports with editable image assets
#   2026-12-06 - Verify a supplied hosted PNG and decoded source in the editor
#   2026-12-06 - Initial version
# ---------------------------------------------------------------------------
"""Exercise PNG import in an offline local Excalidraw editor installation."""

#region IMPORTS
import argparse
import base64
import json
from pathlib import Path
import subprocess
import sys
import tempfile
#endregion

#region MAIN WORKFLOW
def main() -> None:
    """Build a local editor harness and import an SVG-rendered PNG by drop."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--node-modules", type=Path, required=True)
    parser.add_argument("--browser", type=Path, required=True)
    parser.add_argument("--scene", type=Path)
    parser.add_argument("--png", type=Path)
    args = parser.parse_args()
    if bool(args.scene) != bool(args.png):
        parser.error("--scene and --png must be provided together")
    verify_editor(args.node_modules.resolve(), args.browser.resolve(), args.scene, args.png)


def verify_editor(
    modules: Path, browser_path: Path, source_scene: Path | None, source_png: Path | None
) -> None:
    """Run the actual editor without a server, navigation, or network access."""
    from playwright.sync_api import sync_playwright
    # Bundle the already-installed editor and React for a blank offline page.
    entry = """
import React from 'react';
import {createRoot} from 'react-dom/client';
import {Excalidraw} from '@excalidraw/excalidraw';
createRoot(document.getElementById('root')).render(
  React.createElement(Excalidraw, {excalidrawAPI: api => { window.editor = api; }})
);
"""
    build = """
const esbuild = require(process.argv[1] + '/esbuild');
esbuild.buildSync({
  stdin: {contents: process.argv[2], resolveDir: process.argv[1], sourcefile: 'test.jsx'},
  bundle: true, write: true, outfile: process.argv[3], platform: 'browser',
  format: 'iife', loader: {'.woff2': 'dataurl', '.png': 'dataurl', '.svg': 'dataurl'},
  define: {'process.env.NODE_ENV': '"production"'}, logLevel: 'silent'
});
"""
    root = Path(__file__).resolve().parents[1]
    compiler = root / "personal/design/excalidraw-svg/scripts/render_scene.py"
    scene = source_scene or Path(__file__).parent / "fixtures/excalidraw-svg-features.excalidraw"
    expected = json.loads(scene.read_text(encoding="utf-8"))
    with tempfile.TemporaryDirectory() as directory:
        bundle = Path(directory) / "editor.js"
        png = Path(directory) / "scene.png"
        subprocess.run(["node", "-e", build, str(modules), entry, str(bundle)], check=True)
        if source_png:
            png = source_png
        else:
            subprocess.run([sys.executable, str(compiler), str(scene), "--png", str(png),
                            "--browser", str(browser_path), "--embed-scene"], check=True)
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch(executable_path=str(browser_path))
            context = browser.new_context(offline=True, viewport={"width": 1000, "height": 800})
            context.route("**/*", lambda route: route.abort())
            page = context.new_page()
            page.set_content("<div id='root' style='width:1000px;height:800px'></div>")
            page.add_script_tag(content=bundle.read_text(encoding="utf-8"))
            page.wait_for_function("window.editor && document.querySelector('.excalidraw')")
            verify_import(page, png, "image/png", expected)
            page.evaluate("window.editor.resetScene()")
            verify_import(page, scene, "application/vnd.excalidraw+json", expected)
            browser.close()


def verify_import(page: object, path: Path, mime: str, expected: dict) -> None:
    """Exercise the editor's file-drop path, decoded assets, and scene edits."""
    payload = {
        "encoded": base64.b64encode(path.read_bytes()).decode("ascii"),
        "name": path.name,
        "mime": mime,
    }
    page.evaluate("""({encoded, name, mime}) => {
      const raw = atob(encoded);
      const bytes = Uint8Array.from(raw, character => character.charCodeAt(0));
      const data = new DataTransfer();
      data.items.add(new File([bytes], name, {type: mime}));
      document.querySelector('.excalidraw').dispatchEvent(
        new DragEvent('drop', {dataTransfer: data, bubbles: true, clientX: 100, clientY: 100})
      );
    }""", payload)
    visible = {e["id"]: e for e in expected["elements"] if not e.get("isDeleted")}
    page.wait_for_function(
        "count => window.editor.getSceneElements().length >= count",
        arg=len(visible), timeout=20000,
    )
    loaded = {e["id"]: e for e in page.evaluate("window.editor.getSceneElements()")}
    assert loaded.keys() == visible.keys(), f"{loaded.keys()} != {visible.keys()}"
    # Verify the editor retained the original raster and placement of each image.
    images = [element for element in visible.values() if element["type"] == "image"]
    imported_files = page.evaluate("window.editor.getFiles()")
    for image in images:
        current = loaded[image["id"]]
        for key in ("x", "y", "width", "height", "angle", "fileId", "frameId", "opacity"):
            assert current[key] == image[key], f"{image['id']}: changed {key}"
        assert current.get("crop") == image.get("crop"), f"{image['id']}: changed crop"
        assert current.get("scale", [1, 1]) == image.get("scale", [1, 1]), (
            f"{image['id']}: changed scale"
        )
        data_url = imported_files[image["fileId"]]["dataURL"]
        assert data_url == expected["files"][image["fileId"]]["dataURL"]
        width, height = page.evaluate("""async (url) => {
          const image = new Image();
          image.src = url;
          await image.decode();
          return [image.naturalWidth, image.naturalHeight];
        }""", data_url)
        assert width > 0 and height > 0
    # Move an image through the real editor API, or a vector in a vector-only scene.
    edited = images[0] if images else next(iter(visible.values()))
    page.evaluate("""id => {
      const elements = window.editor.getSceneElements().map(element =>
        element.id === id ? {...element, x: element.x + 15} : element
      );
      window.editor.updateScene({elements});
    }""", edited["id"])
    page.wait_for_function(
        """expected => window.editor.getSceneElements()
          .find(e => e.id === expected.id).x === expected.x + 15""",
        arg={"id": edited["id"], "x": edited["x"]},
    )
    print(f"Offline Excalidraw editor imported {len(loaded)} editable elements "
          f"({len(images)} images) from {path.name}")
#endregion

#region ENTRY POINT
if __name__ == "__main__":
    main()
#endregion
