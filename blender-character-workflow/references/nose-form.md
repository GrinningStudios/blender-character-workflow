# Building an anime or comic nose in 3D

Use before path layout and again on the raw cage and fitted surface. For repairs, inspect the existing shape first. Keep the original material, normals and lighting setup intact. Use flat clay and real light for inspection. A mark in a drawing may describe a shadow, a contour or a shorthand symbol. Establish which from the other views before giving it an edge.

## Decide what must survive a turn

- **Minimal manga.** A dot or no line from the front can coexist with a strong side silhouette. Find the root hollow, bridge slope, tip break and retreat to the upper lip in profile. Use a narrow crest with soft transitions into the face. A missing front line alone gives no evidence for flattening the face or closing the nostrils.
- **Western comic.** Read the light-facing ridge, side planes and underside as a tapered solid. Trace how much of the far wing is hidden in a turn. Keep intentional changes of plane broad enough to read after subdivision. Move a light across the form to distinguish a permanent plane break from an ink shadow. Avoid cutting a groove along the ink.
- **Semi-realistic hybrid.** For a quiet frontal bridge with an angular profile, keep depth from the side drawing, set crest width and sidewall spread separately from the front and check the near wing at three-quarter. A crisp profile can have a small rounded tip in cross section. If the upshot reveals two curved apertures, give each a real rim and inward wall even when they barely show head-on. Avoid importing childlike button proportions or a generic realistic width rule.

Record the intended simplifications and the evidence for each. Default to physical nostril returns. Omit them only for a deliberately solid design supported by the brief or consistent turnarounds. Record that choice explicitly. A hidden base remains uncertain. Never substitute painted dots, detached inserts, manipulated normals or a camera-dependent shape for the requested geometry.

## Before filling the cage

Use the calibrated cameras and [reference targets](reference-review.md). Draw these guides separately from the five primary face paths. Compare all available views together before moving any shared point. Register the head on independent anchors first. A smiling low view changes the wings and lip height. A tilted head changes the apparent bridge length and nostril exposure.

| View | Record from the drawing | Verify on the same 3D block |
|---|---|---|
| Front | Root height between inner lids, narrowest crest, outer wing span, center divider and exposed rim arcs | The crest, wing width and gap between openings can vary independently. Check adjacent cheeks for a second bulge. |
| Profile | Trace brow → root → bridge → tip → underside → junction above lip → upper lip. Measure signed forward offsets from one head datum. | Compare tip projection relative to root **and** upper lip. Check the slope change under the tip and the short turn into the philtrum. |
| Below | Mark tip, two wing insertions, divider, narrow and broad ends of each opening, and their long axes | Compare the triangular footprint, rim thickness, distance between openings and what the near edge hides. Also inspect straight up to see the full base. |
| Three-quarter | Trace visible bridge against the far eye and cheek, tip overlap, near wing and any visible far rim | Check where the far wing disappears through neighboring angles. Distinguish the wing's contour from its crease against the cheek. |

A tip alone cannot establish shape. Plan distinct visible landmarks under nose.* such as nose.root, nose.tip, nose.base, nose.wing.L and nose.rim.L. Include evidence for width, projection and underside wherever visible. Use anatomical points consistently and separate names for moving silhouette tangencies. Record occlusions and estimated turns in the view basis. Leave unseen coordinates unknown. Keep interior samples out of the exterior depth probes.

## Construct the smallest useful mirrored patch

1. **Plan the routes.** On one half mark the center seam, a longitudinal crest boundary, sidewall into inner socket and cheek, outer wing turn toward the upper lip, and a separate ring for each aperture after mirroring. Count corresponding spans before bridging. Reserve enough tissue between the rings for a continuous columella, the exposed divider. Keep redirects away from its narrowest point, rim bends and the crease that lifts in a sneer.
2. **Connect the wedge.** Keep the seam welded on the mirror plane. Use widely spaced quads from brow to root, bridge and tip, continuing under to the upper lip. Set the section across the root, mid-bridge and tip separately. Let the sidewall broaden into the upper cheek without dragging the inner eye. Check the wedge in all four views before adding support. A squeezed edge pair along the seam makes a blade.
3. **Turn the wings.** Wrap the outer path around each wing into its insertion beside the philtrum. Position its attachment in depth from below and in profile. Keep the outer crease, fullest part of the wing and inner rim distinct. Preserve cheek and upper-lip motion beyond the wing. If there is no room for the turn, redistribute the surrounding spans first.
4. **Roll the rim.** On the inclined underside, reserve a closed polygon boundary per opening. Remove any spanning cap at the entrance. Shape the aperture from below, tapering the medial end and rounding the outer turn when shown. Carry a matching row inward along the local passage, usually up and back. Vary the overhang around the rim. Check wall thickness in section and place any internal closure beyond the visible return. Prevent contact with the opposite passage or mouth cavity. A dark flat cap immediately behind the opening fails.
5. **Refine selectively.** Inspect raw and subdivided results at the same scale. If subdivision erases a designed turn, first adjust the contributing rows together. Add a local span only where the old spacing cannot carry the curve. Preserve the broad cheek, welding and left/right correspondence. Repeat the four views before committing. Follow the existing cage and fitted checkpoints.

## Diagnose by section and movement

Show the bare wire and clay together. Cut virtual sections on the midline and through both wings. Trace the outside of the wing over the rim, down its inside and back to the face. Check the actual smooth surface for collapse and wall intersections. Include underside and oblique closeups. Sweep a real light across the stationary head in a temporary review view, then return to the comparison light.

| Symptom | Check before adding edges |
|---|---|
| Tiny front dots or two punched circles | Compare base pitch, rim axis and wing coverage against the upshot. Check the underside in profile before deepening a cavity. |
| Sharp tip became a beak or a marble | Check root depth, crest width, tip radius and return separately. Keep the upper lip and chin registered. |
| Pinched root or missing far eye | Compare the bridge cross section with inner socket depth and camera yaw. Check both three-quarter directions. |
| Dirty shadow or moustache-like groove | Trace spacing and face angles from the wing onto the muzzle. Look for a pole, doubled surface or abrupt crease under the wing. |
| Good outline, flat underside | Verify the columella stands clear of both apertures and the wings wrap back into the cheek. Check for a flush cap or a rim that rolls outward. |

For animation, test a temporary flare, upper-lip raise or one-sided sneer, then a smile on a disposable evaluated copy. Watch the wing lift and spread with the cheek while the upper bridge stays stable. Inspect for a closing passage, pinched philtrum, sliding crease, torn seam or lip collision. Restore neutral and verify the mirrored source is unchanged. Include findings with the existing closeups and motion evidence. Do not add a permanent rig at this stage.

### Check the return on a quad cage

For corresponding closed rows run [nose_return.py](../scripts/nose_return.py) on each side. Supply all faces of the connected cage, including the surrounding skin. Use distinct vertex IDs in matching cyclic order, with no repeated endpoint. Derive a local inward direction for that side from the planned passage before reading results. Example in a head frame with +Y back and +Z up, for an equal upward and backward slope:

```python
from runpy import run_path
measure = run_path(str(skill_dir / "scripts/nose_return.py"))["measure"]
report = measure(vertices, faces, [outer_support, rim, inner_row], (0, 1, 1))
print(report["strips"][0])
```

Append deeper rings if available. Each strip reports signed steps, depth from the rim in model units, and median depth divided by maximum 3D rim span. Inspect edges with nonpositive steps individually. An overhang or curved passage can legitimately reverse locally. A positive median can hide a folded corner. The tool checks continuity of the supplied strips only. It cannot establish visibility, thickness, overall attachment, likeness or freedom from intersections. For unequal rows or a redirect, trace the corresponding sections manually and record the reason. Never rebuild solely to fit this diagnostic.

## Sources and application

- [CLIP STUDIO's Japanese drawing guide](https://www.clipstudio.net/oekaki/archives/149614) and [AnimeOutline](https://www.animeoutline.com/how-to-draw-anime-and-manga-noses/) inform the low-angle footprint and the range of manga omissions.
- [How to Draw Comics Academy](https://www.howtodrawcomicsacademy.com/post/how-to-draw-noses) and [Proko](https://www.proko.com/course-lesson/how-to-draw-a-nose-anatomy-and-structure) inform the planar block and wing return.
- [Anogame's Blender blockout](https://anogame.net/blender-1-4-nose/) and [Morley's Blender walkthrough](https://mmorley.hatenablog.com/entry/blendercharacter04) show sparse construction, underside shaping and extrusion. Use the character's local axes.
- [Thunder Cloud Studio](https://thundercloudstudio.artstation.com/blog/AgRyn/modeling-guide-to-face-topology) and [Reallusion](https://wiki.reallusion.com/Content_Dev%3ACC_Face_Topology_Guide) distinguish flow around the wing from the inner rim and explain why placement affects deformation.
- [Epic's expression library](https://dev.epicgames.com/documentation/en-us/metahuman/expressions-for-likeness-calibration) supplies motion references for the upper-lip raise and nose wrinkle. The strip diagnostic and evidence requirements are local workflow choices.
