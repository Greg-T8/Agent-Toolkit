# Excalidraw SVG image crop and flip design

Excalidraw SVG 1.4.0 implements this design. It crops in source coordinates,
reflects the displayed crop, rotates about the displayed element center, and
applies frame clipping in scene coordinates. It preserves original source
bytes. Hosted validation is separate from the 1.3.2 Word publication
baseline.

## Native reference and compatibility boundary

The unchanged [Full exporter](../../skills/personal/design/excalidraw-full/scripts/export-scene.mjs)
uses Excalidraw 0.18.1 to restore scenes and call its official PNG and SVG
export APIs. Inspection of the locally packaged runtime confirmed that
the native canvas path draws the stored source rectangle to the stored
element width and height. The native SVG path offsets the full raster in a
crop mask and applies signed image scale before rotation. The editor's
crop-editing helpers may express a reflected UI offset; that offset is not
the stored source rectangle. Do not mirror the source origin a second time.

A local Full run with Chromium 159.0.8154.6 confirmed all 52 interior pixel
probes in the transform matrix at 3×. It also matched the planned 296 × 241
px raster dimensions of the isolated rotated crop. Its native matrix SVG
contained 13 image uses and nine crop masks. These are local native
reference results, not implementation or acceptance results for Excalidraw
SVG. Neither CairoSVG parity nor interactive editor import was tested.

The local Full selected-frame PNG differed from the SVG contract at two
control points: the native output painted the corner at `(1, 1)` and
included the overlapping nonmember at `(94, 65)`. Keep the existing SVG
rounded frame clip and membership-only selection. Use Full to establish
image semantics, not to replace accepted SVG-specific frame behavior.

## Input and transformation design

Normalize geometry only after existing scene and image validation. A
missing or null `crop` means the whole decoded image. Missing `scale`
retains the identity behavior. Accept only exact two-axis `scale` pairs
of numeric `1` and `-1`; resizing comes from positive element width and
height, not scale magnitudes. Reject malformed shapes, booleans, nonfinite
values, zero or unsupported scale magnitudes, and unsupported rounded image
corners. Keep rounded frame clipping in scope.

For a non-null crop, require finite numeric `x`, `y`, `width`, and
`height`. Require positive integer `naturalWidth` and `naturalHeight`
matching the bounded decoded raster. Support valid fractional crop values.
Reject negative origins, nonpositive extents, and source overruns beyond a
documented floating-point roundoff allowance; clamp only that narrowly
defined roundoff. The implementation allows eight units in the last place
at the decoded size. It caps the projected full raster at 10 million scene
units per edge, validates derived coordinates, and preserves earlier limits.
Fail before opening either output when scene validation fails.

Let `(cx, cy, cw, ch)` be the validated source crop and `(W, H)` be the
stored element size. A source point `(u, v)` maps to
`((u - cx) * W / cw, (v - cy) * H / ch)` inside the display viewport.
Use that map for rendering, bounds, and tests as follows:

1. Emit the original inline image with positive width
   `naturalWidth * W / cw` and height `naturalHeight * H / ch`, at
   `(-cx * W / cw, -cy * H / ch)`. Keep `preserveAspectRatio="none"`.
2. Reflect each negative axis about the center of the `W × H` viewport.
   For an axis with length `L`, the reflected coordinate is `L - p`.
   Clip the reflected image to the untransformed local viewport. Use an
   internal `clipPath` distinct from the frame clip. Check coverage outside
   the viewport and compare high-contrast interpolation inside it with
   the native PNG.
3. Place the viewport at stored `x`, `y` and rotate it about the
   displayed center. Apply image opacity once. Preserve original scene
   order for source-over compositing, including partially transparent PNGs.
4. Apply the existing scene-space rounded frame clip outside the image
   transforms. Preserve nonmember rendering in whole-scene output. For
   a selected frame, keep only its members, omit frame chrome, and use its
   exact viewport independently of export padding.

Use a small shared geometry representation for normalized crop, element
viewport, transform, and bounds. In whole-scene output, use the rotated
display-viewport corners, never the oversized underlying image rectangle.
A reflection does not change the viewport bounds. For a frame member, use
the intersection of the rotated viewport polygon and rounded frame
geometry to decide visibility. Test corner-only misses that rectangular
bounding-box overlap cannot exclude. Preserve existing frame-label
allowances and vector bounds. Do not trim by raster alpha or change exact
selected-frame bounds. Raster dimensions remain the ceiling of viewBox
size times scale.

Compile one self-contained SVG using the existing validated inline PNG and
JPEG URL policy. Prefer ordinary image groups, user-space clips, and
explicit transforms to copying the native SVG's mask and symbol structure.
Verify the same standalone SVG on both backends before adopting the
serialization. Do not send the original through a new encoder in editable
mode. Keep source JSON immutable and embed it unchanged when requested.

## Regression strategy

Use the [immutable hosted 1.3.0 archive](../../skills/tests/fixtures/excalidraw-svg-hosted-1.3.0.zip)
for exact release replay. Keep the existing [alpha and frame evidence](../../skills/tests/fixtures/excalidraw-svg-hosted-1.2.0/ACCEPTANCE_REPORT.md)
and [renderer tests](../../skills/tests/). Replay previous fixtures against
the candidate build as well as against the exact baseline. Preserve
background alpha, frame membership and clipping, asset validation, resource
limits, external reference rejection, typography, canvas bounds, connector
geometry, editable metadata, and Word integration.

Maintain a versioned expectations set. The original 1.3.0 archive still
expects `crop`, `flip-x`, and `flip-y` to be rejected. Reclassify those
three inputs as positive cases only in the new release's matrix. Keep
`nonidentity-scale`, `rounded-image`, and unrelated invalid fixtures
negative. Add dedicated negative fixtures for malformed crops and scales,
source-dimension mismatch, and invalid off-frame transforms. Do not edit
the original archive or weaken its requirements.

The [bundled crop and flip scenes](../../skills/personal/design/excalidraw-svg/references/crop-flip/)
contain an asymmetric RGBA PNG and RGB JPEG with flat patches. The
[original binary fixtures](../../skills/tests/fixtures/excalidraw-svg-crop-flip/)
are available for independent comparison. The PNG
includes opaque, partially transparent, and fully transparent regions.
Distinct excluded bands expose an off-by-one crop or an incorrect crop
origin. The three editable scenes cover 13 transform cases, layering and
selected-frame controls, and rotated fractional bounds. The
[pixel oracle](../../skills/personal/design/excalidraw-svg/references/crop-flip/expected.json)
pins each source and specifies interior probes before canvas translation.
Treat the fixtures as deterministic test inputs, not editor-authored import
proof or substitutes for actual recap images. Capture representative
editor-authored scenes when verifying editor compatibility.

## Feature-specific acceptance criteria

Use these checks for candidate acceptance. Run both Chromium
and CairoSVG at 1× and 3×. Sample transparent, white, and translucent
backgrounds where compositing is tested. Compare interior pixels with the
independent oracle, native image behavior with Full, and crop edges with
backend-specific tolerance. Do not compare whole PNGs byte-for-byte across
backends. Fix tolerances before judging a candidate: up to four channel
units for PNG interiors, 10 for decoded JPEG interiors, and at most one
output pixel for an antialiased edge band. Require exact dimensions and
exact clear alpha outside the edge band. Compare only alpha where RGB is
undefined at zero alpha.

The one-pixel edge band is a coverage tolerance outside the viewport. It
isn't a requirement to flatten colors inside the crop: the native renderer
interpolates across the source crop boundary inside the visible viewport.
Compare that interior ramp against Full so that the reference, not a flat
edge assumption, controls the expected colors.

| ID | Case | Evidence required |
| --- | --- | --- |
| `CF-01` | No crop, horizontal flip, vertical flip, and combined flips | Asymmetric markers move to the expected locations for all four sign pairs. Bounds and center do not move. |
| `CF-02` | Source crop, fractional crop, and crop with scaling | Crop selects the stored source rectangle. Excluded bands stay absent. Test a source-edge crop and proportional and independent-axis resizing. Check both crop edges and center samples. |
| `CF-03` | Crop with each flip, rotation, and combined transforms | Use noncentral crops at 30° and 90° plus both flips together. Compare fixed source markers after rotation to detect pivot errors or double reversal. |
| `CF-04` | PNG transparency, JPEG, opacity, and stacking | Decode upright JPEG and compare flat patches. Probe transparent and partial source alpha and image opacity separately, then combined. Verify image over shape, shape over image, and image over image. |
| `CF-05` | Frame clipping and selected export | Test contained, crossing, fully clipped, and corner-only members. Nonmember remains visible in whole-scene output and absent when selected. Check exact selection bounds, rounded clear corners, and absence of frame chrome. |
| `CF-06` | Canvas and visible bounds | Check zero and nonzero padding, fractional rotated bounds, and output dimensions. The full source raster cannot enlarge the crop's canvas. Test a fully clipped child that must not contribute bounds. |
| `CF-07` | Standalone SVG and parity | Parse the SVG and verify internal clip IDs and original decoded asset digests. Rasterize the same markup with each explicit backend without external resources. Match the same geometry and interior-pixel oracle. |
| `CF-08` | Editable scene | Hash before and after and recover exact scene bytes from whole and selected PNG metadata. Verify actual native scene and PNG editor import separately, including editable crop, scale, and asset references. |
| `CF-09` | Fail-closed validation | Reject malformed crop and scale records, invalid geometry, and original invalid inputs under both backend selections. Require actionable element or file diagnostics, no new export artifacts, no fallback, and unchanged resource limits. |
| `CF-10` | Release and recap regression | Verify the packaged compiler, rerun the earlier suites and the Word gate with the candidate, and test transformed image placement in an additional Word recap. Keep hosted, local native, and editor results separate. |

## Publication-safe export

**Visual clipping and cropping do not constitute redaction.** A selected-frame
PNG with `--embed-scene` can contain the entire original scene and unrelated
assets. A standalone SVG can retain full source image bytes behind a crop,
frame clip, or overlapping element. Simply removing SVG metadata or omitting
PNG scene metadata does not sanitize a companion SVG or editable scene.

Recommend an explicitly selectable, raster-only publication profile as a
separate deliverable. Render exactly the intended scene or selected frame
using the requested backend, then encode the visible composite into a new
bounded PNG. Start from decoded output pixels, copy no original image
chunks or scene data, zero RGB at zero alpha, and strip text, EXIF, and
other ancillary metadata except explicitly approved and tested output color
information. An opaque background is preferable when transparency is not
needed. Reject combination with `--embed-scene` and refuse companion
scene or ordinary SVG output in this profile. Do not alter the normal
full-scene metadata contract or silently switch formats or backends.

If SVG delivery is required later, consider a new SVG containing only the
sanitized flattened composite and no other resources. Cropping the original
raster into a derivative may remove out-of-crop pixels, but can still
disclose pixels concealed by frame edges, opacity, and layering. It is
not the recommended publication option.

Test the proposed profile with distinct off-frame assets, unique metadata
markers, concealed raster bands, overlapped elements, and hidden RGB.
Decode the output and inventory all chunks or references. Confirm absence
of original asset payloads, editable scene data, and concealed probes while
retaining intended visible pixels. Fail without producing a publication
file if any requirement cannot be met. The profile cannot remove sensitive
information that remains visible, including information composited with
partial transparency. This mode is evaluated, not implemented.
