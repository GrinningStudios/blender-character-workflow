# Designing a sparse facial cage

Use this during layout and construction of a new bilateral subdivision head. For an existing mesh use it diagnostically, within the requested scope. Preserve valid existing controls and the design. The half-cage, evaluated mirror and subdivided surface are three distinct things to inspect.

## Before the first face

1. Put the design views and topology examples on different layers. Mark the camera assumptions, landmarks and contours on the design. From the wire examples trace the routes around openings, the joins to adjacent regions and the reduction into larger planes. Hide their silhouettes. A template's socket size, jaw and skull proportions do not transfer with its routing.
2. On separate guides establish the longitudinal section through forehead, nasal root, tip, lip rolls, chin recess, pad, underside and throat. Cross it with transverse sections at the brow, outer eye, cheekbone, mouth corner and jaw turn. Include the rear skull and a bottom outline of both mandibular borders. Resolve their shared points in 3D. Use the same scale and cameras for every check. The far cheek contour slides across vertices with yaw. Do not force a single edge to be its apparent outline in all views.
3. Mark surfaces that slide, compress or stay relatively quiet during the intended performance. Draw the path along a fold and the rows crossing it. Think through a half blink, a smile with an open jaw and pursed lips. Allocate enough cross rows for the volume to roll between the two neighboring planes. Reserve the space for these motions even at rest.
4. Place just the five [checkpoint A](face-checkpoints.md) paths in the line mesh, working on one side with live Mirror and a welded midline. Put eye and lip paths at the margins that will meet. Keep upper and lower samples distinct, with shared corner landmarks only. Match opposing samples by closure position on the curved surface. Match left to right by reflection. This does not require the top arc to copy the bottom arc.
5. Sketch the remaining patch boundaries separately. Save a count and direction for each side, its shared neighbor, destinations of surplus lines, and the motion each extra row buys. Use the least geometry that holds all observed turns. Consider deleting every second proposed cross row on the sketch. Retain a row when its removal visibly loses a turn, a moving contact or a planned connection. Do not hide a prefilled mesh behind the guides.

## Count the edges before bridging

Count spans, including the closing span of a ring. Adjacent patches traverse a shared side in opposite directions. A regular rectangular quad grid needs equal counts on opposite sides. Every all-quad disk needs an even perimeter since each interior edge is counted twice. Even parity by itself guarantees neither a rectangular grid nor good geometry.

Use the [cage flow helper](../scripts/cage_flow.py) on the actual construction plan before bridging. An illustrative two-patch example follows. Substitute the measured sides. Split a long side into named subpatches when it changes neighbor. Keep this plan separate from the evaluated-surface sampling patches used by the form checker.

~~~python
flow = gate["flow"]
plan = flow["layout"]({
    "outer cheek": [("orbit", 5), ("temple seam", 3), ("lower cheek", -5), ("smile side", -3)],
    "temple": [("brow side", 4), ("scalp", 3), ("arch", -4), ("temple seam", -3)],
})
# Each pair of opposite sides matches here. Check plan["perimeter"] against the sketch.
~~~

The example joins a 5 by 3 cheek and a 4 by 3 temple along the **three-span seam**. Reuse the same four vertex IDs in reverse boundary order. The five and four are on different sides of neighboring grids. Never bridge a shared seam to a duplicate of itself.

- Directly bridging five spans to four with three spans at each end gives 5 / 3 / 4 / 3, an odd perimeter. Rebuild the shared sampling on both neighbors. If the count changes a primary path, redo A.
- A 5 / 3 / 3 / 3 patch is even. Two lines need somewhere to go. First test whether the denser side can lose that pair. Otherwise draw the diversion on the broadest quiet plane, locate the junctions and split into simpler patches. Follow the extra strips to their actual destinations. Check the result in a moving pose. Never collapse two spans onto one vertex to hide the mismatch.
- For a regular strip register landmarks first, then compare intermediate samples by 3D arc length. Check the diagonals and the shortest cross-edge. Equal counts can still produce a twisted bridge if the first sample is offset by one. Two distinct rails run in matching sample order even though neighboring patch boundaries traverse a shared side in reverse. The optional `flow["strip"](rail_a, rail_b, closed=True)` returns faces for ordered, disjoint rails with aligned starting points and traversal. Verify winding before insertion. It does no fitting or automatic phase selection.

## Build in strips with an inspection between regions

| Region | First connection | Where to turn the next rows | Reject and repair |
|---|---|---|---|
| Orbit | Plan the [eye surface and closure](eye-form.md) before filling. From the margin carry one continuous exterior band over the lids. Turn inward separately for thickness. Wrap the curved eye from both canthi. | Route the upper patch to the brow plane and the lower patch over the cheekbone. Let the outer corner feed the temple. | A round tube forces the outer lid to swell. Reposition the corner and its outgoing rail in depth and inspect a half blink. |
| Mouth | Follow [Mouth and lip construction](mouth-form.md) from the contact line through the roll into the muzzle. Give opening mouths an inner return and plan dental space. | Carry distinct upper and lower paths past each corner into the cheek. Turn one toward the nose wing and spread the other toward the lower cheek. | If the corner pinches, inspect the first redirect and the opposing lip samples. Rebuild the corner fan before adding lip detail. |
| Nose and cheek | Keep the nasal wing, lower socket and upper lip independent until their spans are registered. | Follow the [nose construction guide](nose-form.md). Route the outer wing toward the philtrum and give each opening its own rim and inward turn. Use the cheek as a transition between the socket, muzzle and lateral plane. | Long diagonal rays from a nostril into the jaw, or a ridge beside the mouth, call for moving a junction or redistributing a strip. |
| Chin and mandible | Carry a single border from one ascending ramus through the chin to the other. Offset it toward the cheek and separately underneath toward the throat. | Mark the pad, body, rear bend and rising ramus. Turn under the jaw independently of the neck. Preserve the gap and angle seen from below. | A silhouette that survives only from the front means rechecking the sections. Change the throat takeoff independently of chin projection. Keep the soft cheek above the structural border. |
| Cranium | Solve separate forehead, sidewall, crown and occipital patches with sparse transverse arcs. | Reduce surplus facial rows before the dome. Spread redirects over lower-strain areas away from the temple outline and ear rim. | Check a bare back and high oblique view for a pinched cap or fan. Resolve the skull before fitting separate ear shells. |

At each join compare the unsubdivided wire and the actual subdivision preview in registered front, profile, low and oblique views. Inspect the plain surface under a fixed light, then sweep the light to expose puckering. Change only geometry to fix a surface defect. Leave colors, normals tricks, smoothing filters and production rigging out of this diagnosis.

## Trace the built mesh and stress the transitions

For this skill's new bilateral cages, B requires one unbroken exterior strip on each aperture and a jaw path continuous through the center. These are construction choices for this workflow. The code follows opposite edges through actual quad faces on the jaw-connected side. A return inside a socket or mouth cannot substitute for the exterior. The report traces up to three bands for diagnosis. Three is a reporting limit, never a density target.

- Read `report["support"]` and mark the returned face IDs, irregular vertices and first change on a wire close-up. A change outside the first strip can be intentional. Explain its destination and test it in motion. A boundary can also have non-four valence. Distinguish it from an interior pole. Continuing for three rows says nothing about what happens farther out.
- On a disposable copy use the same vertex IDs in neutral, intermediate and extreme states. Test the existing [movement evidence](reference-review.md) plus the region at risk. For blinks follow the eyeball and inspect corner separation. For the mouth check the contact, partway opening, smile and smile with jaw drop. Observe the cheek and underside at the same time. Compare raw and subdivided folds. A pole dragging a dimple, a lid cutting through, an inverted corner or a jaw ridge continuing into the neck requires a repair.
- If the raw wire kinks, reroute first. If the raw wire is clean but smoothing dimples, compare span lengths and valence in the adjacent two rings, then move the redirect or spread the transition. If motion fails only with weights, compare the same pose on the temporary geometric test before changing connectivity. Recheck every affected view and mirrored side. Evidence of a clean neutral surface alone cannot establish animation readiness.

## Sources and limits

- [Blender Studio, Facial Retopology – Patches & Poles](https://blenderstudio.cn/en/training/stylized-character-workflow/facial-retopology-patches-poles/) links the practical patch layout, planning layers and Rain examples.
- [Thunder Cloud Studio, Modeling guide to face topology](https://thundercloudstudio.artstation.com/blog/AgRyn/modeling-guide-to-face-topology) illustrates outer canthus exits, mouth corners and inner returns.
- [Takayama et al., Pattern-Based Quadrangulation for N-Sided Patches](https://igl.ethz.ch/projects/patch-quad/pattern-based-quadrangulation.pdf) gives the boundary parity argument and examples of irregular patches.
- [OpenSubdiv, Modeling Tips](https://opensubdiv.org/docs/mod_notes.html) illustrates density transitions and high-valence caps. The all-quad master is a workflow choice.
- [Autodesk, Modeling the Head](https://download.autodesk.com/global/docs/softimage2012/en_US/userguide/files/face_modeling_ModelingtheHead.htm) connects compression and motion to edge directions. Its software-specific polygon budgets do not set our density.
- [Reallusion, CC Face Topology Guide](https://wiki.reallusion.com/Content_Dev%3ACC_Face_Topology_Guide) illustrates failure cases for eyelid margins, lip closure and corner contact. Use them as diagnostic examples without inheriting a vendor mesh.
