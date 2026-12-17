# Building smooth anime cat ears in Blender

**Mandatory attachment check.** Read [the attachment protocol](quality-review.md). Validate the bare head first. Separate ear work may change only the ears. Check the full raw shell for stretched rows from root through tip. Reject any unplanned scalp change, then review tip, rim and footprint separately.


Use this when the design calls for cat ears on a character. Work in the order of connectivity, form, surface detail and rig. Preserve the rest of an existing character. A topology study ends before paint or rigging.

## Start with the fewest faces that can describe the shape

1. Keep an intact, visible copy of the skull. Hide hair, tufts and textures. Register front, profile and both three-quarter views to the crown, temples and chin. Record any inconsistent yaw or perspective. Keep the same camera, scale and lighting for each comparison. Name the near ear in each view.
2. Draw three paths in space on one side. Trace the inner edge from its crown contact to the tip, the outer edge from temple to tip, and the root where it meets the round scalp. Look at the side view while placing the front points. Mark the forward and rear contacts separately. Mark the point of maximum width on each side. Mirror on the head's local X plane.
3. Start from a single quad with an upper edge narrowed to a short tip. Split along its length only when a fold needs depth. Split across it when the silhouette needs a bend. A useful first test has two columns and two rows, nine control points and four quads per ear. Use fewer when they suffice. Keep one editable side, with live Mirror before a temporary Catmull-Clark preview. Use the head origin or a mirror object. Apply no subdivision.
4. Inspect the raw cage and its smooth preview on the skull. Judge only the tip, outside arc, root and orientation. If the root looks high, move its points over the curvature of the temple while pinning the tip and dome. If the ear looks like a horn, check the depth of the leading edge, the opening direction, and how far down the trailing edge meets the skull. Correct these using existing vertices. A grid dense enough to hide a bad profile defeats this test.

## Decide whether a cut earns its place

Save the sparse stage. Name one visible error, draw the intended path of one new strip, predict the change in a second view, then add it on a copy. Check all cameras again. Dissolve it when moving an existing row produces the same result. Never add a uniform grid of rings to solve a local fold. Avoid repeatedly subdividing and smoothing the whole ear.

| Evidence on the bare form | First action | Additional geometry only if needed |
|---|---|---|
| Tip spacing matches but the crown disappears | Move the inner endpoints away from the center and seat them against the dome | One root row to maintain contact during rotation |
| Front is correct but profile has a stalk or hanging lobe | Change the front and rear root depths independently. Follow the sloping contact line and inspect behind | A short transition near the attachment |
| Opening faces away in a three-quarter view | Rotate the existing fold around the root and compare the exposed inner widths of the near and far ears | One longitudinal strip to separate lip and recess |
| Bottom edge looks like a cup | Let the recess run down into the scalp and fade the rim independently on each side | Keep the lower edge free of a raised continuous sill |
| Tip folds over or pinches | Give the tip a short span and check section ordering and clearance | Cap with a small quad patch when thickness is needed |

## Preserve smooth shell edges

* Compare matching crops with the reference visible. Check the path from root to tip as one curve. The drawn outline of individual hairs belongs in a future groom. Keep the bare shell free of ripples, bumps and decorative dents.
* Trace both silhouette and interior ridge under fixed plain light. Inspect front, side, rear, below and both three-quarter views. Orbit slowly as well. A kink moving across the lit surface often points to an uneven change of tangent between sections. Check orthographic slices through the lower, middle and upper ear for doubles or folds.
* At equally spaced points along a smooth margin, compare the signed turn between successive tangent vectors. Repeated sign changes on one continuous convex arc indicate waviness. An abrupt isolated jump can indicate a flat spot next to a squeeze. Exclude the designed tip and intended changes of curvature. Check the evaluated curve as well as the control hull. Inspect visually even when the numbers look clean.
* Repair the first faulty span by sliding, aligning or dissolving points along the flow. Keep the intended extreme points still. Recheck with the key light on the opposite side, then restore the comparison lighting. Do not hide a defect with normals, gradients, shadows, fur or extra subdivision.

## Build the depth and attachment that the design needs

Sight down the tip toward the root. The two rim edges have different turns and the interior is an open folded sheet. Tilt the opening according to the sheet, often slightly outward. Keep the folds running lengthwise. Allow a broad root, thin tip and smooth back. Check thickness near tight bends. On a separate ear, weighted Solidify can preview thickness. Explicit back faces give direct control over the rear silhouette. An alternative sparse study uses a path, a taper and a concave bevel profile. Keep their resolutions independent and low.

Compare contact methods on the same unmodified head before committing. For a modular avatar ear, keep the cranium intact, tuck the base inside and check that neither an open end nor a cut edge emerges. For continuous skin, fit the simple ear first. Plan the footprint, match boundary counts at corresponding front and rear points, remove just the covered scalp patch and bridge the rings without a twist. Separate scalp support from the mobile ear. Do not let a weld erase the crown arc. Respect any explicit requirement for a single surface or detachable accessory.

Check mirror partners, edge flow, orientation, unexpected boundaries, thickness and intersections in the cage and subdivided result. Distinguish the intended overlap of separate pieces from self-crossings. On a copy test an outward splay and backward bend around the actual attachment. Watch the root and stationary forehead. Discard the test. Report the inspected angles and unresolved visual errors separately from mesh audit results.

## Evidence and limits

* [Signyamo's Blender 3.6 character study](https://signyamo.blog/3d_animal_ear-tail/) compares three avatars, including separate embedded ears and a closed base. It discusses motion clearance, converting a curve and rebuilding the tip. Use the construction lessons. Omit ornamental changes to the outer contour for a smooth design.
* [Signyamo's Blender 3.3 curve method](https://signyamo.blog/blender3-3_make_animal-ears/) separates the path, taper and cross-section, with independent resolution along and around the ear.
* [Fusako's lesson 08, illustrated notes](https://vtuber-hudan.hatenablog.com/entry/Blender_FusakoIsMyGod_8) and [Hono's reconstruction](https://hitoriwork.hatenadiary.jp/entry/2025/07/26/201142) document one shared lesson on plane extrusion and variable thickness. The first gives timestamps for the ear at 13:12 and thickness at 16:42.
* [Atam Academy's angle study](https://atam-academy.com/blog/50779/) covers outward orientation and side and rear projection. [Monika Zagrobelna's feline anatomy](https://monikazagrobelna.com/2019/07/24/sketchbook-original-how-to-draw-cats/) illustrates the base, opening and folded cartilage. These are drawing references.

The small starting cage, cut decisions and smoothness tests are practical modeling guidance. The example face count is adjustable. No artist's preset dimensions override the supplied design.
