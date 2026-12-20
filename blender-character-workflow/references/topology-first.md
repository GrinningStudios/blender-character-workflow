# Topology first for Blender characters

**Production order** — topology → mesh form → UVs and painting → rigging → validation and delivery. This is the workflow for this skill. Studios vary. Reference study, intended movement and scale inform the first stage. A cage is itself a mesh. The first stage decides connectivity and builds the simplest useful cage. The second shapes the volume and surface in detail. Keep topology work separate from redesign.

For a partial request run the prerequisite checks on the affected region, do only the requested work and verify its dependencies. A topology-only repair ends with the same likeness and functioning existing data. Do not add paint, a new rig or a new expression design. A later-stage request on an existing asset starts by checking its earlier stages. If they fail, isolate the cause and preserve the original. Never treat an audit as permission to replace a character.

For new bilateral faces the [face checkpoints](face-checkpoints.md) are mandatory. Run the layout checkpoint on the original loose paths. Create and inspect the coarse cage in a separate step. The structural audit below is one part of that process. Its result alone never authorizes detail. If a later check fails, repair the earliest affected stage before proceeding.

## 1. Plan movement and build the control cage

For a new bilateral face follow [the patch construction guide](facial-cage.md) and use [Head construction](head-planes.md) to plan the broad supporting planes and their edge paths before any detailed feature rings. Verify oblique width and the underside on the open layout.

1. Preserve a versioned baseline. Identify the editable source, evaluated surface, rest pose, Basis, active keys, attachments, modifiers, units, target display distance, articulated regions and export constraints. Capture the raw wire and the lit shape with matched cameras. For a scan or sculpt, retain it as a projection reference. For a production character inventory and preserve UV sets, materials, weights, rig, drivers, vertex order, keys and animation. Do not destructively remesh the original.
2. Classify references by purpose. A wire example specifies edge paths, spacing and deformation support. Only designated design references determine likeness. Draw the profile, feature rings, muscle directions, compression zones, anchors and intended flow changes over the views. Identify the stationary and moving sides of each crease. Allocate matching edge counts before connecting strips. Begin with an open sparse layout. Build rings first, bridge the intervening patches second.
3. Establish the anatomical mirror plane from the resting mesh. Inspect object and parent transforms and scale. Prefer local X = 0. For a new bilateral character work on one half with a Mirror modifier before smoothing, Merge and Clipping enabled at a scale appropriate to the seam. Snap intended center vertices onto the plane, keep lips and eyelids separate and weld the seam once. Test the result on a full mirrored copy. A rotated or offset source may need a mirror object or transformation to anatomical coordinates for measurement. Preserve world placement, animation and bind transforms.
4. On an existing full bilateral cage, verify a one-to-one pairing first. Enable local X Mirror for symmetric edits when aligned. Topology Mirror can help Blender identify partners on a displaced mesh. Neither toggle creates missing edges or makes scripted writes symmetrical. Never stack a full second half on a full head. For code, build a stable reciprocal index map, reflect vertex displacement vectors, force midline lateral displacement to zero and mirror each new edge and face with reversed winding. Pair split, dissolve, merge, edge rotation and triangulation choices explicitly. Rebuild the pairing after changes to connectivity.
5. Keep neutral connectivity paired. Keep deliberate asymmetry such as a scar, hair part, limb difference, unilateral expression or costume in its designated layer or separately scoped part. State the scope and excluded boundaries. Test paired expression deltas relative to their own reference keys. Never average a wink into both eyes. Never move a center seam to compensate for misregistered drawings.

### Place loops by function

| Area | Build and connect | Prove on a disposable copy |
|---|---|---|
| Eyes and brows | Closed aperture rings with inner return, lid margin, lid body and crease support. Correspond upper and lower segments across the closure line. Follow the globe or designed eye surface in depth. Reserve brow travel and attach lashes to the moving rim. | Slide upper and lower lids around the eye through partial and full closure. Check canthi, iris exposure and lash contact from below and obliquely. |
| Mouth and cheeks | Continuous concentric lip and muzzle loops. Carry both corners into cheek flow. Keep upper and lower seal vertices distinct. Roll the inner lip into an oral cavity. Route smile compression toward the nose wing. | Close, purse, smile, open and combine. Check profile projection, lip seal, corner pinching, teeth clearance and inside faces. |
| Nose, chin and jaw | Wrap each nostril rim into a return. Bridge to brow, cheek and upper lip. Trace under the lower lip over the chin, around the mandibular border to its rear turn. Give the underside and throat independent rows. | Check front, profile, underside and three-quarter at once. Look for a second cheek bulge, a flat chin shelf or a seam across the throat. |
| Skull, ears, hair | Broad evenly spaced skull patches. Plan a rim, fold and root for each intended ear. Keep mobile hair roots and bend segments distinct from skin. Include scalp and hidden surfaces exposed during motion. | Hide hair to verify the skull. Check turns, ear bends and displaced locks. Do not import anatomy from a topology reference. |
| Neck, torso, shoulders | Carry neck rings into clavicle and upper back. Route an armhole around the deltoid through the armpit and back. Preserve chest and scapular sliding room. | Turn, tilt, reach overhead, across and behind. Check shoulder volume, armpit folds and collar contact. |
| Pelvis and limbs | Separate leg openings into gluteal and groin flow. At a hinge start with a bend row and support on both sides. Give the stretching side room and prevent rows stacking inside the fold. Spread twist along the shaft. | Squat, sit, extend, twist and bend deeply. Check knee, elbow, wrist and ankle silhouettes and volume. |
| Hands, feet, accessories | Branch thumb web and finger roots deliberately. Carry knuckle loops over each joint. Support ankle and toe roll. Plan garment seams and moving attachments separately. | Make a fist, pinch, spread and toe roll. Inspect webbing, fabric intersections, roots of appendages and any exposed body surfaces. |

Prefer controlled quad patches on moving skin. Redirect excess rows gradually in broad low-strain planes. Inspect vertices with other than four incident edges under subdivision. Keep poles away from lip corners, lid seals, joint creases and important highlights. Use triangles only with a stated reason and a deformation check. Avoid n-gons on deforming surfaces. Reject isolated subdivision islands, abrupt density cliffs and random diagonals. Add a row only when it improves a measured silhouette, detail or motion defect. Keep a separate triangulated export when needed.

**Topology acceptance** — review the unsmoothed wire and smoothed surface side by side. Run the structural check below. Trace every required loop and inspect spacing, poles, crossings, normals and self-intersections. Test representative movement with temporary vertex offsets or the existing controls before investing in detail. A closed loop can sit on the wrong tissue. Zero structural errors alone cannot pass the stage. If a defect appears, fix the cage, recheck both halves and repeat. Record the unresolved items instead of advancing a failed stage.

## Read-only topology audit

Run [topology_audit.py](../scripts/topology_audit.py) directly for synthetic tests. For Blender use the absolute path to this skill's script in the example below. It needs only Python's standard library. Use Object Mode and a full neutral editable cage. For live Mirror, evaluate through the Mirror stage alone on a disposable copy, excluding final subdivision, pose and render triangulation. Check the original half separately for unintended openings.

~~~python
import runpy
audit = runpy.run_path(str(script_path))
report = audit["check_object"](obj, tol=tolerance_in_local_units, group=region_name,
                                ring_groups=single_loop_group_names)
print(report)
if not report["structural_pass"]:
    raise RuntimeError("Repair or investigate topology before advancing")
~~~

Set region_name to None for a complete bilateral mesh or a nonempty vertex group name for a symmetric patch. Each ring group must be exactly one closed, unbranched loop. For a partial inspection without defined groups, identify and inspect relevant rings manually. A new bilateral face still requires all named paths in the face checker. Set tolerance from numerical precision and object scale well below the shortest intentional spacing. Never raise it just to pass. For a different mirror plane transform input coordinates first and use audit(points, faces, tol=..., edges=...). Declare actual intended openings by explicit vertex-index edge pairs in allowed_boundary. The check counts full in-region faces, separately reports cut faces, and uses surrounding incident faces when detecting open edges. Review cut_face_ids at the join, then expand the selection if needed. Inspect elongated_faces by face index and ratio. For full bilateral heads the [spacing limits and independent review](quality-review.md) are mandatory on raw geometry at both stages. A structural pass can still fail spacing. The script checks signed volume per consistently wound, closed component in a complete test. Check face orientation manually on open or cropped patches, nested cavities and mirrored transforms. A closed outer shell must face outward. Confirm internal walls in section. Check local mirror settings or the alternative pairing method independently.

Require zero missing, ambiguous or nonreciprocal partners, unmatched edges and reversed-cycle face mismatches in the bilateral region. Investigate split seams, unwelded edges, invalid faces, disconnected fans and winding. Check that the region covers the intended area. Near-coincident intentional surfaces need separate scopes or a verified index map. Side ratios over the configurable threshold flag faces for review, without deciding artistic quality. For a locked cage compare ordered face cycles and vertex IDs to the baseline too. A symmetrical reindex can still break a morph. Inspect self-intersections, shape keys, overlays, pole placement, projection error and deformation separately. Recheck after each connectivity change, before painting and after reopening the saved file.

## 2. Shape the mesh

Work outside in. Fit the cranial envelope, cheek and jaw planes, silhouette and section curves before smaller features. Combine all views against one frozen baseline before committing a move. Slide vertices tangentially to improve spacing and reproject to the intended surface with limited distance and region masks. Avoid snapping opposite lips, fingers or inner lids together. Keep the base cage editable. Inspect both the intended subdivision level and the raw cage. Hold camera, palette and lighting fixed. Use real light and flat diagnostic colors. Never hide form errors with painted shadows, normal edits or color gradients.

Measure deviation in both directions against the approved surface and compare matched views. Record units, region, sampling, median, high percentile, worst location and visible silhouette differences. Check movement through intermediate shapes. If more loops are needed return to stage 1. Before UVs freeze vertex order and connectivity and save the accepted version.

## 3. UVs and painting

On stable geometry mark seams, unwrap, test checker scale and orientation, identify accidental overlaps, mirrored text, inversions, stretching and packing margins at the intended resolution. Check eyelids, lips, fingers and cloth in relaxed and stretched states. Give intentional asymmetrical detail unique UV space. For vertex color workflows verify attribute domain and density. Preserve earlier UVs and paint if outside scope.

For baking lock the final export diagonals and tangent convention first. Inspect cages and ray misses at close layers. Check padding, mip bleed and seam continuity. Paint surface color separately from lighting. Set color spaces by channel and inspect all sides at target distance. Verify external and packed resources after reopening. If topology changes, revalidate mapping and rebake affected regions before rig work.

## 4. Rigging and delivery

Build final bones, pivots and controls after painting. Keep deformation bones distinct from animator controls. Mirror rest axes, names and weights where intended. Skin weights belong here. Normalize deform groups and check missing weights, stray influence, roll, target influence limits and twist. Add expression keys and correctives against the stable cage. For an existing rig preserve the rest matrices, reference keys, masks, drivers, constraints and animation. If topology changed, explicitly transfer each dependency on a copy and verify its behavior.

For animated eyes follow [Gaze and eyelids](eye-rig.md). Verify both eyes focus through a head turn, partial closure and diagonal gaze. Check unilateral wink, lash follow and cheek lift.

Before rigging apply the [mouth geometry checkpoint](oral-checkpoint.md) to the assembled, painted head. Stop if the interior was omitted or changed after approval.

For facial rigs follow [Mouth interior and controls](mouth-rig.md). Check jaw ownership of the lower teeth, head ownership of the upper teeth, lip closure independent of jaw opening and the combined corner poses at intermediate values.

Test neutral, unilateral, intermediate, extreme and combined poses, including blinks during a jaw opening, shoulder elevation with twist and a deep bend. Inspect the evaluated surface, clothing, teeth, hair and accessories for collisions and sliding. Check every transition required by the brief. Report sampled frames precisely. Reopen the saved file. For game delivery reimport the actual export or test in the engine. Compare scale, axes, binds, deformation, morph names and values, materials, normals, tangents, triangle counts and LOD behavior. Keep the editable master separate.

Record each decision with baseline, scope, symmetry plane, tolerance, measured errors, visual evidence, motion tests, exclusions and next action. Missing evidence means unverified. A downstream defect goes back to its earliest cause. Recheck dependent work after any repair.

See [Free lessons and production references](character-lessons.md) for the worked examples behind these choices.

## Rebuilding a head after reduction

Use the approved sculpt and a new landmark layout. Never wrap a previous character's cage blindly. Compare the neutral from matched cameras before and after each projection or bridge. Inspect the alar wings and septum from below, lip rolls in profile and the mandibular border from behind the ear. A crease can follow compressed rows despite a watertight mesh. Check spacing and normal changes under grazing light, and distinguish a change to the source sculpt from a topology repair. Reopen the actual file and compare vertex coordinates by index if topology is unchanged.
