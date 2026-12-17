# Stylized hair for animation

For anime, comic and hybrid designs, keep three things distinct. A **lock** is a visible shape. A **guide** sets its path and roll. A **motion group** collects locks that travel together. A single group can carry many small details. For moving hair also use [Hair motion](hair-motion.md) from planning onward.

## 1. Design the paths before building surfaces

- Preserve the approved bare head, ears, UVs and rig. Keep an independently hideable hair collection. Inspect the scalp, part, temples, nape, ear insertion and brows with the hair hidden. For additions to a painted head, run the stages on the new work and recheck its interactions with the approved parts. Existing approval covers only the unchanged work.
- Use matching views. Trace the outer envelope, part direction, crown lift, major wave crests and troughs, face openings, shoulder crossings and gaps between locks. Specify which locks pass in front and which pass behind. Mark inferred back or hidden shapes. Inspect the top and rear even when no art covers them.
- For each major group, record its root patch, guide path, fixed section, first moving bend, contacts and tip destination. For example, a side wave may start beside the part, clear the ear base, roll outward at the cheek and land in front of the collar. A lock routed behind the same shoulder needs a different motion group. Maintain bilateral correspondence for matched masses. A drawn side part or asymmetric sweep can change the flow without changing the skull.
- Draw sparse 3D guides. Place points at changes of direction, volume or contact. Evaluate from front, profile, oblique and below together. Check in plan view that the hair wraps around the skull. A wave that disappears edge-on may need depth or roll. Save this layout before surfacing.

## 2. Build the editable cage

1. Establish coverage at the roots and nape. Where needed, use a thin fitted underlayer beneath overlapping roots. Keep the actual part visible and route around ear openings. Leave room for ear rotation. Keep the length free of scalp projection.
2. Give each large lock a broad face, a narrower return and a taper. Sketch a few cross sections perpendicular to its path. A flattened diamond suits a turning lock, a softened trapezoid suits a broad back wave. Follow the drawing. A circular section of constant radius repeated across the head makes tube-like bundles. A single flat strip can disappear in profile.
3. In Blender, bridge these sections directly or use a low-resolution Bézier path and a custom closed bevel profile. Adjust tilt to roll the broad face through the wave. Use radius or taper for scale. To change width and thickness independently, edit the section rings or drive their two local axes separately. Keep the guides when converting a duplicate to mesh. Check for flips across inflections, folded inner faces on bends, doubled caps and squeezed tips.
4. Run quad strips lengthwise. Align cross rows on adjacent locks at the same shared bends. Fit extra rows where curvature, a split or a joint needs them. Keep broad quiet spans economical. Keep split junctions away from the sharpest bend. Check seams and normals where tips close. Avoid zero-area faces. If a separate wisp emerges from a lock, seat its root inside the parent and share the local deformation through the overlap.
5. Review the actual unsubdivided wire and the evaluated surface. Inspect base coverage and cut sections at the crown, ears and tight turns. For moving hair, flex a disposable copy before adding detail. Correct any gaps, flips, volume loss or rigid hinges at their source.

## 3. Fit, detail and finish

- First judge the primary masses alone in silhouette and uniform clay. Keep the designed negative spaces. Use the same cameras as the bare head. A front-view match with a thin back or a bulky profile fails the fit.
- Add smaller locks that emerge from and rejoin those masses. Stagger their splits, lengths and wave peaks. Reserve fine strands for selected contour breaks, the part and framing accents. Keep quiet surfaces between accents. Hide the fine layer and check that the style still reads. Add geometry for a tip or gap that must survive a rotation.
- Rerun wire, multi-angle, clearance and disposable motion checks on the assembled version before UVs. Preserve any requested owner review. Changed connectivity reopens cage review. Changed paths reopen fit and motion review.
- Once accepted, unwrap along the flow with a consistent root-to-tip direction. Put seams on concealed returns. Check a directional grid through twists. Use color detail for fibers and light-responsive highlights for sheen. Never use painted shadow to supply missing depth. Compare with flat materials under moving light. For cards also inspect backfaces, alpha sorting and shimmer at the target distance. Production rigging follows the texture stage.

## Technique sources

- [六色, Blender hair modeling](https://note.com/rikuhayasaka/n/n5ab4a25233d1) covers anime mesh sections, matching cuts across locks and tip splits.
- [VRoid, hairstyle editing](https://vroid.pixiv.help/hc/en-us/articles/900005678786-How-do-I-customize-hairstyles) illustrates guide, profile and twist controls.
- [Blender curve geometry](https://docs.blender.org/manual/en/5.3/modeling/curves/properties/geometry.html) describes bevel and taper controls.
- [Disney Animation, Hierarchical Controls for Art-Directed Hair](https://media.disneyanimation.com/uploads/production/publication_asset/175/asset/a13-kaur.pdf) describes progressive clump design and layered control.
