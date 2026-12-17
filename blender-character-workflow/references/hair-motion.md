# Fluid motion for stylized hair

Plan the controls with the [hair cage](hair-form.md). Use disposable bend probes during construction. Build the production rig after approved fit and painting. For an existing rig, preserve a baseline and work on a copy.

## Choose what moves together

- Start with a head-following root section. Put the first free joint where the lock actually lifts away. Follow its curved rest path through the centers of its sections. Check the roll of the wide face along the entire lock. Preserve the rest bends when controls are zeroed.
- Give neighboring locks with shared contacts a common driver. Keep their cross rows and weight transitions aligned. Blend smoothly along distance down the lock. Weight each ring coherently around its circumference to avoid shearing. Map small attached strands to the same parent segment until they visibly separate. Avoid nearest-surface transfers across unrelated overlapping layers.
- Give a lock its own control when it crosses a different obstacle, fans apart or needs independent posing. Provide broad sweep and lift, local bend and twist, and a way to reduce secondary motion or override a troublesome tip. The number of visible hairs does not determine the number of controls.

Example for long waves around pointed ears and a high collar, to be adapted to the art.

| Region | Primary movement | Contact and detail |
|---|---|---|
| Part and crown | Follow the skull and preserve lift | Check both ear bases during ear movement |
| Forelock | Short free end with restrained lag | Preserve the intended eye opening through blinks and turns |
| Cheek waves | Independent left and right arcs | Route in front of or behind the collar deliberately |
| Back waves | Broad shared sweep with overlapping side sections | Hold volume off the upper back and slide around shoulders |
| Split ends | Inherit the parent, then separate slightly | Offset recovery and avoid independent root drift |

## Pre-paint deformation review

On a duplicate bend the actual coarse cage at the planned joints with temporary transforms or a disposable deformer. Twist a broad wave and spread a split. Compare rest, bend and return with the guide paths visible. Repeat with the fitted details. Check the shortest inside edge, width across the bend and whether attached accents stay seated. Inspect actual surfaces around the ears and shoulders. A successful probe shows deformation potential only. A static request ends at its specified scope.

## Production controls

1. Start with keyed poses on the groups. Verify a head turn with secondary motion disabled. Roots follow once, lengths remain stable, and the intended crest and twist survive. Fix double transforms, bad roll or weighting first.
2. Layer in follow-through. Let the head lead, then the middle, then the tips. At a stop the ends continue briefly, reverse and settle. Tune return strength to recover the designed wave, then damping to control overshoot. Vary timing by length, restraint and contact. Avoid identical oscillation on every lock. Check gravity at rest before adding wind.
3. Choose a delivery path. For Blender, use deform chains with FK or spline controls. Check stretch and roll before adding dynamics. For a dense back section an animated or simulated low-resolution proxy can drive detailed meshes with Surface Deform. Bind close to the intended layer in rest pose. Separate proxies where nearby layers move independently. Rebind after relevant edits. Avoid applying the same motion through both the proxy and an armature.
4. For a real-time avatar use supported bone chains and the target solver. In VRM 1.0 assign the joints and collider groups, review the center of motion, then adjust stiffness, drag, gravity and radius on the target. Check both whole-body travel and local head turns. Blender constraints and simulation caches need an explicit export plan. Bake supported transforms for fixed clips or configure runtime dynamics for interactive motion. Do not apply both to the same secondary movement.
5. Use simple moving contact shapes at relevant skull, ears, jaw, neck, collar, shoulders, chest and back surfaces. Size them for the visible thickness. A centerline can clear a collider while the edge of a wide lock penetrates. Check both edges. Handle persistent contact with a guided pose, extra local control or supported collision solution. Document missing body or costume parts and any stand-ins. Leave those contacts unverified until tested on the actual asset.

## Evidence before claiming fluid motion

Review the saved result in motion at playback speed and frame by frame through fast changes. Include a slow turn both ways, a fast reversal and stop, a nod or bow and recovery, and a shoulder lift or walk when available. Include ear motion when applicable. Inspect front, profile, oblique, below and rear. Keep a short clip or timed sequence with rest, lag, maximum swing and settled frames. Inspect the moving geometry with flat materials as well as the final appearance.

| Symptom | First repair to try |
|---|---|
| All hair swings like a board | Split by contact route and stagger free lengths |
| Strands scatter or reveal the scalp | Restore shared root influence and overlap before increasing damping |
| Lock collapses or corkscrews | Check ring orientation, roll continuity, arc length and weights |
| Wave goes straight under gravity | Restore the curved rest pose and tune return forces |
| Chatter or popping near a shoulder | Check initial penetration and moving collider transitions, then solver steps |
| Tips buzz after stopping | Inspect drive duplication, damping and timestep sensitivity |

Recheck affected neighboring groups after repairs. Verify the imported asset in the requested runtime before claiming export readiness. State whether the result is manually poseable, baked or reactive, what was inspected, and any known clips or untested contacts.

## Technique sources

- [VRoid hair bounce](https://vroid.pixiv.help/hc/en-us/articles/900006910023-I-want-to-edit-hair-bounce) and [Blender Hair Tool rigging examples](https://joseconseco.github.io/HairToolDocs_28/hair_animation/) illustrate grouping, fixed roots and chain placement. No add-on is required by this guide.
- [Disney Animation, Moana hair simulation](https://media.disneyanimation.com/uploads/production/publication_asset/167/asset/moanaHair_abstract1.pdf) explains why twist and early motion review matter for waves. [Directing Hair Motion on Tangled](https://media.disneyanimation.com/uploads/production/publication_asset/8/asset/artDirectHair11.pdf) combines posing and simulation.
- [Blender Surface Deform](https://docs.blender.org/manual/en/latest/modeling/modifiers/deform/surface_deform.html) covers proxy binding.
- [VRM 1.0 Spring Bone specification](https://github.com/vrm-c/vrm-specification/blob/master/specification/VRMC_springBone-1.0/README.md) and [UniVRM setup](https://vrm.dev/en/univrm1/vrm1_tutorial/springbone/) document runtime parameters and collider groups.
