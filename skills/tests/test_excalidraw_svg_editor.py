# ---------------------------------------------------------------------------
# Description   : Verify embedded SVG-rendered PNG in the Excalidraw editor
# Context       : Agent Toolkit offline diagram rendering
# Author        : Greg Tate & coding agent
# Last Modified : 2026-12-06
# Revision History:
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
        encoded = base64.b64encode(png.read_bytes()).decode("ascii")
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch(executable_path=str(browser_path))
            context = browser.new_context(offline=True, viewport={"width": 1000, "height": 800})
            context.route("**/*", lambda route: route.abort())
            page = context.new_page()
            page.set_content("<div id='root' style='width:1000px;height:800px'></div>")
            page.add_script_tag(content=bundle.read_text(encoding="utf-8"))
            page.wait_for_function("window.editor && document.querySelector('.excalidraw')")
            # Drop a PNG into the actual editor and wait for its import handler.
            page.evaluate("""encoded => {
              const raw = atob(encoded);
              const bytes = Uint8Array.from(raw, character => character.charCodeAt(0));
              const data = new DataTransfer();
              data.items.add(new File([bytes], 'scene.png', {type: 'image/png'}));
              document.querySelector('.excalidraw').dispatchEvent(
                new DragEvent('drop', {dataTransfer: data, bubbles: true, clientX: 100, clientY: 100})
              );
            }""", encoded)
            page.wait_for_function(
                "count => window.editor.getSceneElements().length >= count",
                arg=len(expected["elements"]), timeout=20000,
            )
            loaded = page.evaluate("window.editor.getSceneElements().map(element => ({id: element.id, type: element.type}))")
            actual_ids = {element["id"] for element in loaded}
            expected_ids = {element["id"] for element in expected["elements"]}
            if actual_ids != expected_ids:
                raise AssertionError(f"Editor imported {actual_ids}, expected {expected_ids}")
            # Change an imported element through the editor API to verify editability.
            first = expected["elements"][0]
            page.evaluate("""id => {
              const elements = window.editor.getSceneElements().map(element =>
                element.id === id ? {...element, x: element.x + 15} : element
              );
              window.editor.updateScene({elements});
            }""", first["id"])
            page.wait_for_function(
                "expected => window.editor.getSceneElements().find(e => e.id === expected.id).x === expected.x + 15",
                arg={"id": first["id"], "x": first["x"]},
            )
            print(f"Offline Excalidraw editor imported {len(loaded)} editable scene elements")
            browser.close()
#endregion

#region ENTRY POINT
if __name__ == "__main__":
    main()
#endregion
