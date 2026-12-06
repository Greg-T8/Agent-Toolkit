# Excalidraw SVG embedded image implementation plan

Add inline PNG and JPEG rendering before adding crop and flip transforms.
This plan is for maintainers and acceptance testers of the independent SVG
renderer. Both pending hosted baseline gates, `SVG-A4` and `SVG-A5`, must
pass before implementation. Phase 3 also depends on phase 2 acceptance. See
the [implementation tracker](./excalidraw-svg-implementation-tracker.md).

Use installed skill resources, local execution, and already available
dependencies. The renderer does not require conversation attachments, a
hosted service, an MCP service, downloads, or dependency installation. Test
assets can come from small deterministic local fixtures. Real recap assets
must come from the recap source, not generated substitutes. Keep renderer and
backend selection explicit in diagnostics. Report failure without switching
renderers or backends. Leave the official Full exporter unchanged.

## Phase 2: Initial image support

### Scene and asset contract

Use the same native scene format for image and vector content. An element
with `type: "image"` references a top-level `files` entry by `fileId`.
The entry supplies `id`, `mimeType`, and `dataURL`. The scene can retain
native asset metadata such as creation time. Excalidraw's pinned
[element types](https://github.com/excalidraw/excalidraw/blob/v0.18.1/packages/excalidraw/element/types.ts#L135)
and [binary file type](https://github.com/excalidraw/excalidraw/blob/v0.18.1/packages/excalidraw/types.ts#L86)
define the interchange fields. Confirm permitted legacy omissions and image
status values against editor-authored scenes before freezing the subset.

Resolve only visible image references for rendering. Fail with the element
and file IDs if a visible image has no usable inline asset, even when the
requested frame does not contain that element. This matches the renderer's
whole-scene validation before selected-frame filtering. Deleted elements
and unreferenced assets must not trigger decoding or appear in SVG. Retain the
original JSON bytes separately. Reject non-null `crop` and non-identity signed
`scale` in phase 2. Resizing through scene width and height is in scope.

### Work sequence

| ID | Work package | Implementation and verification |
| --- | --- | --- |
| `IMG-01` | Establish editor references | Save editor-authored files with opaque JPEG, transparent PNG, repeated use of an asset, resizing, and rotation. Include a portrait and a landscape case and exercise native behavior when the element ratio differs from the asset ratio. Capture native Full reference output if the existing offline tool is available, and keep it distinct from SVG results. |
| `IMG-02` | Resolve and validate assets | After release verification and before writing output, validate the input contract below. Cache each validated referenced asset by ID for the duration of one run. Compute a SHA-256 of decoded bytes for diagnostics and compare against an independent expected SHA-256 when a trusted fixture manifest supplies one. Match release-shipped fixture bytes against the release inventory if fixtures are packaged. The scene's `fileId` does not authenticate asset bytes. |
| `IMG-03` | Emit image geometry | Add an image branch to scene validation, bounds, and element emission in the [compiler](../skills/personal/design/excalidraw-svg/scripts/render_scene.py). Emit a self-contained SVG `image` using a compiler-created data URL. Use scene width and height for placement and preserve source aspect ratio in the normal case. Choose explicit viewport behavior from the native references: reproduce validated nonuniform scaling if the editor stores it, or reject unverified ratio mismatches rather than guessing a crop or stretch. Keep SVG image geometry and bounds consistent. |
| `IMG-04` | Preserve alpha and clipping | Combine source alpha with element opacity once. Rotate around the scene element center using its angle in radians. Use the same rotated corners for bounds and rendering. Keep the image transform inside the existing scene-space frame clip wrapper and preserve scene order. A fully clipped child must not expand the canvas. Selected-frame exports retain exact frame bounds and omit frame chrome and unrelated content. |
| `IMG-05` | Verify backend behavior | Select Chromium and CairoSVG independently and test the same SVG, including the inline link attribute needed by both. Try SVG 1.1 `xlink:href` with a declared namespace and verify both installed implementations before choosing the final serialization. Decode and check a known raster patch so a blank image cannot pass. Keep Chromium offline with request blocking, and allow only compiler-generated raster data URLs and internal SVG references in the CairoSVG path. Test failures without fallback. |
| `IMG-06` | Preserve editable output | Keep the scene file unchanged. For opt-in `--embed-scene`, use the existing Excalidraw PNG text chunk to store the original scene bytes including `files`. Check chunk validation, byte-exact source recovery, and actual editor import with images present, correctly positioned, and editable. Test the standalone scene import separately. |
| `IMG-07` | Integrate with Word and accept the release | Use the selected Chromium or explicitly requested CairoSVG output in Word, with a caption and alternative text. For standard opaque figures, use a white canvas and 3× output. Keep the original scene, standalone SVG, and PNG as companion artifacts. Verify inline relationships, byte-identical embedding, and effective resolution at the placed width. Inspect every final page. Verify the packaged compiler and run the hosted checks in a fresh, attachment-free conversation. |

### Decode and integrity policy

Apply these checks to the image-bearing path. The existing vector-only path
must not gain a mandatory image dependency.

1. Bound the scene bytes before parsing. Reject duplicate image-file keys and
   inconsistent file IDs. Accept only strict Base64 `data:` URLs with the
   declared `image/png` or `image/jpeg` MIME type. Check the raster signature
   and decoder-detected format against the declared type. Reject remote URLs,
   local-file references, SVG, other active or unsupported formats, and
   multi-frame images. Never open a filename from an asset record.
2. Bound the encoded length before Base64 decoding. Validate decoded media
   and cap width, height, and pixel count before allocating decoded pixels.
   Then require a complete decode. A valid header is not proof of valid
   pixels. Evaluate the already installed Pillow decoder, including its
   decompression-bomb and truncation handling. If the required decoder is
   unavailable, fail the image-bearing path without installing anything. Do
   not change behavior for vector-only scenes.
3. Bound per-asset bytes, aggregate unique pixels, visible references,
   final SVG bytes, and PNG scene metadata size independently. Account for
   repeated inline copies if they multiply serialized output. As starting
   test limits, evaluate 8 MiB encoded scene input, 4 MiB decoded bytes per
   asset before pixel expansion, 16 megapixels per asset, and 32 megapixels
   across referenced assets. Calibrate final limits against host memory and
   realistic screenshots. Keep input budgets separate from the existing
   output pixel limit. Test values at and above each published limit.
4. Baseline both backends with PNG alpha, JPEG orientation, and color
   profiles. Decide whether to reuse validated input bytes or emit a bounded
   render-only PNG with a documented orientation and color policy. Prefer a
   metadata-free render-only representation if raw bytes would expose
   metadata or yield different pixels across backends. Never rewrite the
   original asset in the editable scene. Report element or file IDs and failure
   categories without logging data URLs.

Standalone SVG image data remains extractable, even when clipped. Embedded
PNG scene metadata exposes all original scene content, including off-frame
or unreferenced assets, regardless of the visible export. Keep it opt-in and
off by default for Word distribution. If the original scene cannot be shared,
do not distribute the editable companion or metadata-bearing PNG. Visual
clipping does not redact data.

### Phase 2 acceptance matrix

Use small, asymmetric fixtures with known pixels for measurable checks.
Pin fixture digests and record the actual backend versions. The
[CairoSVG support reference](https://cairosvg.org/svg_support/) is a starting
point for inline raster images, clipping, and transparency, not evidence that
the installed version renders the planned combination correctly.

| Area | Acceptance evidence |
| --- | --- |
| Placement and source fidelity | At both 1× and 3×, measure geometry and sample interior pixels for unscaled and resized PNG/JPEG, overlapping vector elements, repeated IDs, and a rotated image. Compare editor-authored cases against native reference output when available. Document tolerances for JPEG decoding and antialiasing. |
| Alpha and clipping | On transparent and white canvases, check transparent corners when expected, exact alpha-255 white corner pixels for opaque output, and expected source-over compositing away from edges. Check that full-scene and selected-frame exports preserve crossing, fully clipped, overlapping, and rotated image membership. |
| Validation | Reject missing or malformed data, invalid references, duplicate keys, MIME mismatches, truncated data, unsupported formats, oversized assets, and unsupported transforms before producing an export. Confirm no external access in either backend. Test that no renderer executes if the installed release manifest is unavailable or mismatched. |
| Scene metadata | Verify extraction gives the original hash and exact bytes, with asset IDs and payloads unchanged. Reopen both the standalone scene and the generated PNG in the actual editor before claiming compatibility. Record extraction, editor import, and visual comparisons as separate results. |
| Word | Compare PNG bytes inside the DOCX. Use a representative figure with at least 300 effective ppi at its final display size. Report intrinsic source image resolution separately because upscaling does not add source detail. Open and visually inspect all final pages for size, legibility, clipping, and pagination. |
| Regression and release | Rerun the alpha, frame, vector-only, font, background, and backend tests. Test the byte-verified installed bundle from a clean hosted conversation using locally staged or generated fixtures, with no attachments or runtime downloads. Capture exact commands, version checks, exit codes, hashes, and limitations. |

If a backend or editor is unavailable, label its check unverified and retain
the source. A passing Chromium export alone does not establish CairoSVG or
editor compatibility.

## Phase 3: Cropping and flipping

Start after phase 2 acceptance. Read the editor's crop values and signed
`scale` axes from native fixtures. Validate natural dimensions against
the decoded asset, validate positive in-bounds crop extents, and reject
nonfinite coordinates and scale values outside the verified native subset.

1. Derive the image-local source rectangle and its mapping to the displayed
   element. Use explicit positive-sized SVG geometry and an image-local clip
   path. Keep that clip distinct from the scene-space frame clip.
2. Match the editor's transform order for crop, horizontal and vertical
   mirrors, and center rotation. Start with a candidate pipeline of source
   projection into the crop viewport, local mirroring, scene rotation, and
   then frame clipping. Verify or revise it using asymmetric editor-generated
   fixtures before treating it as the contract.
3. Test crop only, each flip alone, both flips, crop plus flips, and combined
   rotation and frame clipping. Use non-square assets and off-center crops to
   expose axis and origin mistakes. Compare visible corner markers, edges,
   and bounds with editor or Full references. Recheck transparent pixels,
   selected-frame exports, embedded scene import, and Word. Document that
   pixels outside the visible crop can remain recoverable from SVG or
   editable metadata.
