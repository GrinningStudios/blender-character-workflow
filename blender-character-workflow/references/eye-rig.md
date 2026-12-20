# Gaze, eyelids and expressive eye animation

**Required for reusable characters.** Follow [Deliver moving eyes](eye-delivery.md) through assembly. Check the white with the movers hidden, the socket return at grazing angles and actual control response after reopening. Repeat after joins, rescaling and export.

Read with [Eye design](eye-form.md). Plan movement before layout. Use disposable shape tests during geometry reviews. For a rigged deliverable repeat with the actual controls after paint. Preserve neutral vertex correspondence, approved materials and any existing user animation.

## Build broad controls first

1. **Aim.** Give each globe a pivot at its own center. Align a consistent forward axis through the iris marker. Use a shared target with independent offsets, predictable up direction and an animator override. Expose head-relative and world-relative aim when needed. Check that moving the head does not move a world target twice. For a finite target aim each eye from its own origin. Copying one rotation to both eyes can miss a nearby point. A distant target approaches parallel sight lines.
2. **Gauge perceived focus.** Check the intended target from the shot camera and both three-quarter directions, with the head turned and still. Compare visible wedges of white, pupil centers and lid overlap. Large eyes can look divergent despite mathematically correct axes. First verify pivots, bridge occlusion and iris placement. If needed provide a small, named per-eye gaze adjustment with a reset. Keep the symmetric base intact. Never silently drive the neutral mesh from the review camera.
3. **Carry the iris.** Parent a spherical design's iris and pupil to the eye rotation once. For a curved stationary shell map the aim to a point on that surface, orient consistently and conform the footprint. Check the edge of travel for stretching, reversed tangents, protrusion or the iris vanishing behind the shell. Keep pupil scale independent of gaze. Test both without catchlights.
4. **Lid follow.** Layer independent upper and lower follow over the opening. In down-gaze let the upper lid travel with the iris and fit the lower response from reference. In up-gaze check for surprise or excessive white. Provide separate upper lift, lower lift and narrowing. Give the blink authority over the final seam. Adding an unmasked follow after closure can reopen it.
5. **Local controls.** Use paired upper and lower deformations with individual left/right blink and a master blink. Place influence along the lid strips and blend outward over the brow and cheek. Preserve lash attachment with the same moving skin or transferred local weights plus matching correctives. Inspect interpolated frames because bone weights alone may miss shape-key motion. Keep lashes out of globe rotation. Test one side with the other side stationary. For asymmetric keys see the [Blender setup](mouth-rig.md#blender-setup-for-a-one-sided-smile).

## Make a blink that wraps

- Sketch the relaxed closed curve across the eye surface first. A relaxed blink, a pressed squint and an eyes-closed smile can have different seam curvature and cheek compression. Place the meeting line from the design. The upper lid commonly travels farther. Do not impose a fixed split.
- Move corresponding upper and lower samples toward their shared seam around the support. For a sphere, interpolate the directions from pivot to open and closed positions along the shorter arc and preserve the designed radial clearance. Transport the adjacent rim and fold with their thickness. For an irregular surface follow sampled surface sections or a fitted guide. Inspect the actual corneal bulge at off-center gaze. A straight blend between valid endpoints can cut through a curved eye.
- For Blender keys, a useful first corrective on a fixed support is the sculpted half pose minus the simple half blend in the same space. Add only that residual to Basis. Start with weight 4b(1−b) for blink input b in [0,1]. It vanishes at both ends. Verify quarter and three-quarter travel in section and at gaze extremes. If the residual changes with aim, use dedicated combinations or surface tracking. Do not count the jaw or head transform twice.
- At half travel preserve the designed inner and outer turns while the exposed area narrows. A smaller copy of the open eye reads as shrinking. Review corner positions, the visible opening and lid overlap separately. At full blink establish a continuous seal, no intersecting surfaces, no bright slit, lash inversion or residual pupil. Confirm the brow does not collapse onto the lid.
- Test playback separately from shape. Start with faster closure and gentler reopening for a natural blink, then tune timing to the performance. A half-weight pose is a geometric sample, not necessarily the middle frame. Use purposeful saccades with holds. Avoid constant jitter, mandatory blinks on every glance or a single fixed blink interval.

## Review the performance

Use registered views, intermediate turns and a final shot-size preview. Show bare and assembled comparisons in the existing closure evidence. Repeat the critical cases on both eyes. Mark any absent feature as untested.

| Exercise | What to check |
|---|---|
| Neutral → partial → full → reopen, plus each wink | Stable corners, lid travel around the support, full coverage without lash help, return to the exact neutral pose. |
| Near and far targets, left/right, up/down and diagonals | Shared focus, pupil visibility, lid follow and clearance against the actual eye. Check moving head with stationary target. |
| Blink during down-gaze and up-gaze | No contact loss, fold-through, white flash or corrective pop. Inspect quarter poses and the return stroke. |
| Smile and laugh, concern, anger, surprise | Compare brow slope, lower-lid lift, cheek volume and iris exposure with the matching expression drawings. A lifted cheek should not bury the lower rim. Preserve identity outside the acting regions. |
| Slow yaw past three-quarter into profile, then reverse | Far-eye foreshortening, near lashes, iris sliding, shell edges, gaze continuity. Review with hair off, then with the final assembly when in scope. |

Inspect sampled collisions and swept motion separately. Check that the upper lid, lower lid, lashes and globe stay correctly ordered. Verify saved controls after reopening and repeat in the requested export target. Document whether evidence came from temporary deformation, actual controls or an exported rig.

## Diagnostic readings

The existing [reference review](reference-review.md) still checks both paired margins through neutral, half and full closure. Its measurements.blink_motion now includes the following additional observations per eye from [eye_motion.py](../scripts/eye_motion.py). Coordinates are head-local X lateral, −Y forward, Z up. These orthographic readings describe the supplied contact rows. Verify the outer skin and true camera projection separately.

- **Chord and span.** Verify corner_candidates on the wire. A unique shared neighbor at each end is only a candidate. If ambiguous, the chord joins the first and last sampled midpoints and is labeled sample_midpoints. Use profile(vertices, pairs, ends) with verified inner and outer IDs when needed. half_span_ratio compares frontal half and neutral chords. Check unintended shortening against visible corners. There is no universal ideal ratio.
- **Shape.** tilt_deg rises toward the outer end. Positive outer_setback means that end is farther back. upper_peak and lower_low give fractional distance along the chord and signed perpendicular offset divided by span. They describe sampled extremes and may shift on almost flat runs. max_vertical_gap and max_pair_distance distinguish height from 3D separation.
- **Path.** Compare max_half_off_segment with max_travel. A small value means the sampled half pose lies near straight segments. This is a cue to inspect sections on curved eyes. It does not prove clipping, establish blink timing or measure the unsampled path.

For a calibrated spherical proxy and a finite gaze target, in one consistent coordinate frame:

```python
from runpy import run_path
eye = run_path(str(skill_dir / "scripts/eye_motion.py"))
clearance = eye["sphere_clearance"](ordered_inner_rim_xyz, globe_center, radius)
degrees_off_target = eye["aim_error"](pivot, point_on_forward_axis, target)
```

Check each continuous margin separately at every sampled pose. Negative clearance locates an edge passing inside that sphere, even between vertices. Verify against the real mesh, including faces, cornea and surface thickness. For non-spherical eyes use actual mesh contact tests instead. Aim error measures the supplied axis, not perceived focus. Use a calibrated axis point from the evaluated eye, never an axis constructed from the expected target itself. Record both sides and any intentional artistic offset. No automatic likeness or rig approval follows.

## Sources and application

- [Pixar's SIGGRAPH notes, section 1](https://research.pixar.com/docs/2024.SiggraphTalks.HNSZ.pdf) describe half-open eyes reading as smaller and apparent gaze divergence on oversized eyes. The tests here adapt those concerns to a conventional bilateral cage.
- [Blender Studio's eye rig chapter overview](https://www.blenderstudio.cn/en/training/facial-rigging/chapter/4-eyes/) covers local lid controls, iris, pupil, follow and blink. [Disney Research on blink perception](https://la.disneyresearch.com/wp-content/uploads/Modeling-and-Animating-Eye-Blinks-Paper.pdf) informs full closure and asymmetric timing.
- [AnimSchool on eye darts](https://blog.animschool.edu/2022/08/31/animating-the-eye-dart/) and [brow acting](https://blog.animschool.edu/2018/09/20/the-basics-of-bangin-brows/) inform performance checks. The corrective formula, diagnostics and review procedure are local implementation choices.

## Smiling, blinking and socket clearance

Inspect the eye in the context of the whole expression. Use a cheek raise that gathers below the outer lid and a separate lid response that curves around the globe. A partial blink alone pulls the upper lid down without cheek compression. See [Kinematic analysis of a Duchenne smile](https://pubmed.ncbi.nlm.nih.gov/26741999/). Derive weights on the character. When a full blink supplies closure, fade competing lid deltas to zero at closure. Keep cheek displacement clear of the closing margins.

For staged blink keys reconstruct the blink amount from their actual weights. Verify the evaluated expression and blink together at 0, 25, 50, 75 and 100 percent and between stages. Explicitly zero all keys before saving a neutral file. Reload in a fresh process and check the driven eye value and evaluated vertices for each expression, including release back to neutral. A nonzero mouth value alone does not prove the eye driver works. Match viewer morph order and cancellation logic to Blender. Test with autoplay paused and running.
