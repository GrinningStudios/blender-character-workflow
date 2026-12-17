# Mouth interior, teeth and facial controls

Use with [mouth construction](mouth-form.md). Follow the [mouth geometry checkpoint](oral-checkpoint.md). Build the full interior during geometry work and test it on a disposable copy. Leave production controls until geometry and paint are complete. Only an explicitly stand-alone study may end with guides.

## Teeth, lining and tongue

1. **Reserve space.** In head coordinates draw upper and lower arches behind the inner lip. Check them in top, side and oblique sections. Establish the dental midline, incisor edge heights, front-to-back relationship, row widths and smile exposure from the design. A closed portrait does not establish bite or tooth length. Use an open or teeth-baring drawing when available. Label inferred choices.
2. **Fit the masses.** Block each arch as a curved strip with front, biting edge and back thickness. Turn the strip into the cheek at the sides and give the gum edge depth. Keep upper and lower sets separate. Fit closed, part-open and wide-open positions before cutting individual teeth. A flat white plate spanning the lips will break in oblique view. Do not widen the neutral face to fit a generic set.
3. **Choose detail at shot size.** For a graphic anime smile, keep a readable continuous arc with a few restrained changes in edge height. For closer comic work, distinguish broad front incisors, narrower neighbors, the canine turn and receding side teeth. Keep shallow rounded separations and a coherent gum line. Check from below for thickness and back faces. Do not cut deep black slots or draw separators to imply form. Add pointed canines only when designed. Test them against the lower lip during speech.
4. **Enclose the opening.** Continue the inner return behind both corners into an oral cavity with a roof, sides, floor and recessed back. Allow the cheeks to slide past the dental rows. Close sight lines into the skull from low and side views without capping the lip opening. Give the tongue a rounded tip, body and root with space inside the lower arch. Check that the tongue can approach the upper ridge and lower again.
5. **Inspect clearance.** Hide one side on a review copy. Check the lip lining against teeth and gums, upper against lower teeth, and tongue against arches and floor throughout opening. Look for cheek breakthrough, cutting edges through skin, gum gaps, visible shell ends and exposed back walls. Separate designed touches from penetration by inspecting adjacent frames and sections. Preserve the neutral fit when correcting a pose.

## Production rig after geometry and paint

- **Frames of motion.** Set the jaw pivot from the head's joint region. Check the incisor and chin trajectories in profile. Add controlled translation only if the opening arc needs it. Attach upper teeth and upper gum rigidly to the head or maxilla and lower set to the jaw, using a single transform chain per set. Check neutral binding and avoid double transforms. Start the tongue in jaw space with base, middle and tip controls. Keep palate support in head space and the floor with the jaw.
- **Broad controls.** Provide jaw open separately from lip parting, closure and press. Begin upper central support mainly on the head and lower support mainly on the jaw. Blend the corner and lining across both according to observed motion. Verify a relaxed opening before adding lip offsets. Keep left and right corner controls independent on the symmetric rest cage.
- **Arc controls.** Give the animator upper and lower center, side and corner control over the existing arcs. Support lift, depression, spread, backward pull, protrusion, curl and inward roll as required. Blend influence along the surface so an upper lip weight cannot leak to the lower lip across a tiny gap. Keep cheek lift separately adjustable. Test corner travel in depth as well as height. A smile must not drag the teeth.
- **Contact.** Use paired samples at corresponding positions from corner to corner. In one coordinate frame evaluate each unconstrained lip after jaw and expression. For each pair choose a shared meeting point between the two, biasing toward whichever margin should move less. Interpolate each margin to it by the same seal weight. Fade into neighboring rows to preserve the roll. Compute from independent inputs to avoid a driver cycle. Allow the center to part while the corners stay closed, then release outward. Limit automatic sticking on wide openings. Provide an explicit override for pressed lips and speech.
- **Correctives.** First repair neutral form, binding and weights. Sample jaw and corner controls separately and together. For a remaining combination defect sculpt only the residual in the correct deformation space. Drive it from both inputs, fade it out on each single axis, and test halfway. Check modifier order and shape-key space to prevent double jaw motion. Use separate left and right corrections where needed. Keep exaggerated dental deformation opt-in and separate from lip polish.
- **Delivery.** Check that controls return to the original rest state. Reopen and test saved poses. If exporting, verify the destination can reproduce the controls, bake supported equivalents when necessary and check the imported result. A temporary deformation test supplies no production rig.

## Blender setup for a one-sided smile

Decide how asymmetry will work before locking vertex IDs. Keep the editable mirrored source. A key sculpted on one half before a live Mirror also appears on the other half. For a live setup place the independent bone deformation after Mirror, create both paired vertex groups such as corner.L and corner.R and verify the [Mirror vertex group settings](https://docs.blender.org/manual/en/latest/modeling/modifiers/generate/mirror.html) by pulling just one side. Check the midline for tearing and double weights.

For independent full-face keys use a full bilateral deformation mesh derived from the approved mirror, with the center welded. Prepare it before the topology lock, verify correspondence and repeat affected checks if IDs or connectivity change. Preserve any existing rig and keys in repair work. After painting, use [relative shape keys and vertex group masks](https://docs.blender.org/manual/en/5.0/animation/shape_keys/shape_keys_panel.html) with feathered transitions. Check the sum of left and right pulls at center. The combined smile should reproduce the intended bilateral shape without doubling the center lift.

Example for normalized inputs: jaw open at 1 and left smile at 1 flatten the corner, while each isolated pose looks correct. Capture the uncorrected combination and its sculpted target in the **same** space. For a Basis-relative corrective, add only the target minus uncorrected displacement to Basis. Convert any posed displacement back through the deformers first. Start with a driver weight of jaw_open × smile_L for values in [0,1]. Check (0,1), (1,0), (0.5,0.5) and (1,1) and the opposite smile. If the half pose creases, revise the response or add an in-between. Do not key a second complete smile.

## Exercise the range

Use only motions within the brief. Test at both cage and fitted reviews on copies. Repeat using the actual controls for rigged delivery. Record frames or control values and sample intermediate states in both directions. Use the same neutral head coordinates and comparison cameras.

| Exercise | Look for |
|---|---|
| Relaxed rest → press → release | Natural terminal curve, inner contact across the intended span, no accidental tooth flash, puckering or welded lip centers. Preserve an intentional resting gap. |
| Small opening → wide laugh → close | Center parts progressively, corners retain thickness, teeth track their owners, chin travels with jaw, tongue and lining remain contained. |
| Left and right smile → full smile → open smile | Cheek lift, lip thinning without disappearance, near and far corner overlap, upper tooth exposure. Check each combination at half travel. |
| Pucker → open funnel → wide vowel | The lips project and narrow, then roll around the opening. Avoid a rigid tube or collapsing center. |
| M/B/P → F/V → OO → EE in neutral and smile | Bilabial closure, lower lip approaching upper incisors, rounded and then spread poses. Keep the underlying expression. For tongue controls also test L and a return to rest. |

## Measurements on evaluated geometry

Use [mouth_motion.py](../scripts/mouth_motion.py) for matched rows. Supply head-local XYZ, default +Z up and −Y forward. Pass the same odd count of samples on each arc in the same order from one corner through the center to the opposite corner. Use corresponding distinct IDs except for shared endpoints. Verify IDs on the evaluated wire, including added subdivision samples. For uneven topology, sample corresponding positions along each actual arc and identify them as interpolated. Never recycle unrelated IDs to make a pair.

```python
from runpy import run_path
tools = run_path(str(skill_dir / "scripts/mouth_motion.py"))
contact = tools["measure"](xyz, upper_contact, lower_contact)
parting = tools["measure"](xyz, upper_visible, lower_visible)
print(contact["max_gap"], contact["widest_pair"], contact["reversed_pairs"])
print(parting["corners"])
print(tools["arch_drift"](rest_in_owner, pose_in_owner))
```

- Evaluate contact only where closure is intended. Inspect separation and signed vertical gap along the span. Set tolerances from shot scale and design beforehand. A reversed pair invites a section check for overlap or sampling error. Look for light leaks between samples. A tiny numerical separation alone cannot prove a seal.
- For visible margins, last_rise follows the midpoint of the two rows outward through the last interval. above_center and setback separately measure elevation and retreat. Positive values mean rising, higher and farther back respectively. Compare the same sample spacing across states. Check the actual visible tangent on the render because overlap can hide the midpoint. Verify each side independently.
- For each rigid arch, transform the same evaluated world points into its **intended** owner's coordinates at each frame using that frame's inverse head or jaw world matrix. Keep rest and pose sample order identical. Include the fronts and both rear turns. Use the actual owner, never the tooth object's own inverse, which would conceal slipping. Inspect the largest residual and the full motion arc. This check cannot detect a misplaced rest arch, collisions or a bad pivot. Report these separately.

## Production references

- [Blender Studio on lip controls](https://www.blenderstudio.cn/en/training/facial-rigging/chapter/3-lips/), [mouth corner correctives](https://www.blenderstudio.cn/en/training/facial-rigging/chapter/8-mouthcorner-shape-keys/) and [teeth and tongue](https://www.blenderstudio.cn/en/training/facial-rigging/chapter/7-teeth-and-tongue/) describe the control layers and optional exaggeration. [Pixar's SIGGRAPH rigging notes, section 3](https://research.pixar.com/docs/2024.SiggraphTalks.HNSZ.pdf) illustrate separating silhouette polish from dental placement on an extreme design.
- [Epic's teeth fitting guide](https://dev.epicgames.com/documentation/metahuman/metahuman-creator-teeth-and-eyelashes-tool-in-unreal-engine) and [expression reference](https://dev.epicgames.com/documentation/en-us/metahuman/expressions-for-likeness-calibration) inform the opening sweep and combined expression tests.
- [Microsoft's viseme groups](https://learn.microsoft.com/en-us/azure/ai-services/speech-service/how-to-speech-synthesis-viseme), [Essentials of Linguistics](https://ecampusontario.pressbooks.pub/essentialsoflinguistics2/open/download?type=pdf#page=110) and [AnimSchool's performance notes](https://blog.animschool.edu/2024/06/26/the-basics-of-facial-animation/) inform speech contact and maintaining expression. Adapt the sounds to the character's language. The measurements and rig recipe here are workflow choices.
