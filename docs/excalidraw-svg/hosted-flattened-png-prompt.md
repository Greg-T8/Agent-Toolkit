# Hosted acceptance prompt: Flattened PNG

Use this prompt after an operator installs the exact local Agent Toolkit
1.3.64 candidate with Excalidraw SVG 1.5.0. The reference ZIP SHA-256 is
`303c6825b75b82a4b5105c853aa782109c6f3a6deaca8ed5b538b5736c783756`.
Record which package was actually imported and how that identity was
observed. If the host doesn't expose the original ZIP, report its identity
as unverified instead of inferring it from resource matches. This run
doesn't change the accepted 1.3.60 Chromium Word baseline or promote
1.3.64. Don't run a recap or change recap defaults.

## A. Verify release migration or initialization

Start a fresh conversation. Read the installed delivery guide, exact
independent loader, and exact trust record for 1.3.64. Confirm both
consumers' installed records agree. Never take the trust anchor or
executable bootstrap from Library, this prompt, or a previous run.
Use the packaged procedure's discovery limit, allowlisted paths, exact
identity checks, and fail-closed verifier. Record the prior state, selected
recovery route, actual byte counts and hashes, acquisition timing, stage
attempts, subprocess arguments, and exits. A local reference digest isn't
independent evidence of what the host retrieved.

- If a compatible, authorized 1.3.64 cache is discoverable, measure that as
  current-cache recovery. It is not a migration or an initialization.
- To measure migration separately, use an authorized, discoverable 1.3.63
  cache in a fresh private execution root. Show that its checker and
  verifier can be reused only when their bytes match the installed 1.3.64
  identities. The old helper, both old manifests, and especially the 1.4.0
  compiler must not be selected. Record a refusal before any compiler
  invocation if current compiler bytes are missing. Then obtain the exact
  current resources from the installation, using installed indexed blocks
  when needed. Run the genuine checker on a synthetic sentence-case
  Markdown heading and the genuine compiler on the scene in section B.
- With no authorized compatible cache, test initialization from exact
  installed resources. If verification can't succeed, preserve the
  refusal and report the blocked stage. Don't relabel a prior cache.
- If retention is already authorized, create a distinct current dedicated
  cache through the installed helper. Show same-environment warm reuse.
  Record fresh-conversation Library discovery as a separate gate, and
  don't infer it from local cache creation.

Don't require users to attach files. Don't download dependencies, reach an
external service, switch backends, or substitute a renderer or checker.
If an installed dependency or source is missing, record that exact limit
and mark the dependent gates unverified. This is a functional diagnostic,
not a clean latency benchmark.

## B. Verify ordinary rendering in a separate session

In a separate conversation with the same release installed, request the
exports below as normal renders. Don't provide cache filenames or staged
executables in this conversation. Let the installed skill choose and
authenticate its supported delivery route. Use its actual consumer through
the verified runner, not a renderer reconstructed from examples.

Create the deterministic synthetic scene locally in the hosted sandbox.
Use already-installed Pillow, also required by flattened PNG. This fixture
has a crop-only source band, a clipped and rotated JPEG, an occluded PNG,
an off-frame PNG, and nonzero RGB beneath zero alpha. Keep the original
bytes and hash them before the first export.

```python
# Generate original raster assets and an editable, self-contained scene.
import base64
import io
import json
from pathlib import Path
from PIL import Image, PngImagePlugin

root = Path("task05-hosted")
root.mkdir(exist_ok=False)
crop_png = Image.new("RGBA", (32, 24))
colors = [(251, 5, 192), (226, 28, 43), (28, 186, 76), (18, 228, 232)]
for x in range(32):
    for y in range(24):
        sample = colors[x // 8] + (255,)
        if 8 <= x < 24 and y < 7:
            sample = (211, 53, 201, 0)
        elif 8 <= x < 24 and y < 11:
            sample = sample[:3] + (100,)
        crop_png.putpixel((x, y), sample)
clip_jpeg = Image.new("RGB", (32, 32), (28, 70, 231))
clip_jpeg.paste((244, 196, 19), (24, 0, 32, 32))
files = {}
for name, pixels, kind in (
    ("crop", crop_png, "png"),
    ("clip", clip_jpeg, "jpeg"),
    ("covered", Image.new("RGBA", (8, 8), (248, 147, 28, 255)), "png"),
    ("offframe", Image.new("RGBA", (8, 8), (147, 60, 239, 255)), "png"),
):
    marker = f"TASK05_ASSET_{name.upper()}"
    stream = io.BytesIO()
    if kind == "jpeg":
        pixels.save(stream, format="JPEG", quality=95, subsampling=0, comment=marker.encode())
    else:
        info = PngImagePlugin.PngInfo()
        info.add_text("Synthetic", marker, zip=True)
        pixels.save(stream, format="PNG", pnginfo=info)
    data = stream.getvalue()
    (root / f"{name}.{kind}").write_bytes(data)
    files[name] = {
        "id": name,
        "dataURL": f"data:image/{kind};base64," + base64.b64encode(data).decode(),
    }


# Create selected-frame geometry and keep all original raster payloads in files.
def el(kind, name, x, y, w, h, **more):
    return dict(type=kind, id=name, x=x, y=y, width=w, height=h,
                angle=0, roughness=0, opacity=100) | more


def image(name, x, y, w, h, **more):
    return el("image", name, x, y, w, h, fileId=name, frameId="frame",
              status="saved") | ({"scale": [1, 1]} | more)


scene = {
    "type": "excalidraw", "version": 2, "source": "TASK05_SYNTHETIC_SOURCE_PATH",
    "appState": {"viewBackgroundColor": "#ffffff"}, "files": files,
    "elements": [
        el("frame", "frame", 0, 0, 120, 80),
        image("crop", 10, 10, 48, 36, scale=[-1, 1],
              crop=dict(x=8, y=0, width=16, height=24, naturalWidth=32, naturalHeight=24)),
        image("clip", 92, -9, 52, 36, angle=0.12),
        image("covered", 68, 34, 12, 12),
        el("rectangle", "occluder", 66, 32, 16, 16, frameId="frame",
           fillStyle="solid", strokeColor="transparent", backgroundColor="#203040"),
        image("offframe", 161, 45, 16, 16),
    ],
}
(root / "publication.excalidraw").write_bytes(
    (json.dumps(scene, sort_keys=True, indent=2) + "\n").encode()
)
```

## Rendering matrix and assertions

Run the same `--frame frame` export for Chromium and CairoSVG at 1× and
3×. For each combination, test the scene background (white), custom opaque
`--background '#39516a'`, `--transparent`, and translucent
`--background '#39516a80'`. Invoke the unflagged PNG, `--embed-scene`,
and `--flatten-png` with identical rendering options and distinct
destinations. Repeat each flattened output. Request a separate
`--svg` alongside at least one editable and one flattened export.

- Verify dimensions (120 × 80 or 360 × 240), alpha ranges (opaque 255,
  transparent 0–255, translucent 128–255), and exact decoded RGBA equality
  except RGB at zero alpha. Compare composites on dark and light
  backgrounds. At scale 1, probe green at (19, 37), red at (48, 37), the
  occluder at (74, 40), blue JPEG at (110, 12), canvas at (3, 75), and the
  clipped rounded corner at (119, 0). Scale coordinates by three at 3×.
  Compare within the same backend and configuration, not between backends.
- Independently parse PNG chunk lengths and CRCs through `IEND`. Require
  no trailing bytes. In the editable control, require the first text
  chunk after `IHDR` to use `application/vnd.excalidraw+json`. Parse its
  JSON wrapper, encode the `encoded` value to Latin-1, and zlib-decompress
  it to the exact original scene bytes. Recover all original asset streams
  from the Base64 URLs and verify their metadata markers. Keep both the
  unflagged PNG and the editable control for comparison.
- For flattened PNG require `IHDR`, contiguous `IDAT`, and `IEND`;
  allow a single valid `sRGB` intent if present before `IDAT`. Require
  8-bit RGBA, exactly one complete image zlib stream with no unused data,
  and zero RGB wherever alpha is zero. Verify no scene extraction path
  succeeds, no source-bearing ancillary chunk exists, and the synthetic
  markers are absent from parsed or decompressed nonpixel data. Don't
  claim arbitrary secret detection from compressed bytes. Record whether
  any backend naturally leaves nonzero zero-alpha RGB. If it doesn't,
  mark real-backend zero-alpha mutation unobserved; the injected local
  fixture tested that branch separately.
- Confirm exact repeat PNG hashes, unchanged scene and asset hashes, and
  byte-identical separate SVG exports. Verify original PNG or JPEG streams
  still appear in the applicable SVG data URLs. Treat the SVG, scene, and
  editable PNG as source-bearing, not part of a sanitized bundle.
- Reject `--flatten-png` without `--png` and reject it combined with
  `--embed-scene`. For an existing destination, try a real CLI failure
  such as incompatible flags or a missing selected frame, then verify
  the existing bytes remain unchanged. Don't modify installed resources
  to inject faults.

Retain the source and raster assets, all exports, exact invocations, ZIP
inventory with SHA-256 values, gate and subprocess logs, measurements,
failed attempts, and a pass/fail/unverified table. Use a separate diagnostic
artifact; don't include it in the dedicated delivery cache. Note any
backend limitations without calling them regressions unless the matching
control supports that conclusion. Keep visible and partly transparent
content, steganography, native editor import, and recap integration out of
the flattening claim. Do not promote the candidate.
