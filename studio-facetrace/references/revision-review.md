# Reviewing a saved head or adding motion

## Choose the right entry point

- For a new reduced sculpt, follow the construction instructions in SKILL.md. Work one side, reflect across the anatomical midplane and verify reciprocal pairs. Identify actual openings and detached parts before placing loops. For a new character, derive new guides from the approved shape. The original 0.5 and 0.8 examples document edge flow. The later elf used a custom cage.
- For an accepted cage, start with the latest approved editable save. Do not regenerate the head or reapply sample profiles. Identify the active head, driven objects, eye guides, neutral frame, axes, scale, vertex order, shape keys, modifier stack and dependencies. Record approved differences and rejected trials. A preview or viewer binary cannot replace the source.
- For motion-only changes preserve the raw and evaluated neutral, old keys, teeth, eyes, camera, materials and all unrelated objects. Work in a fresh version. Use a separate background Blender process. If the existing project has a paging stop, keep it enabled.

## Construction checks that carry across characters

Follow the approved surface and inspect both wire and shaded depth. Keep a continuous nasal tip and central strip between the two nostril paths. Trace each rim into the rear flare. A crease below the jaw is separate from the mandibular border. Keep the two philtral columns and the bow distinct from unwanted horizontal ridges. Protect the approved lip edge during skin cleanup. Keep intended boundaries documented, including any open neck.

Determine ear type per reference, including mixed sets. Preserve tips, outer contour and back surface. Shape the bowl, inner rim and recess, lobe if present and supported base loops. Inspect the root behind the ear and under the jaw through movement. Do not copy an elf ear onto a beast-ear character.

For eye work inspect the globe and both lid margins in cross-section. Fit clearance through the whole blink. Protect overlap at the two corners, return thickness and the curve over the globe. Separate the brow arch from the mobile lid with a soft recess. Check from the far side, below, front and three-quarter at open, partial and shut states. A persistent spike through the whole blink warrants inspecting the base. Keep the iris guide separate. Hide the globe for skin UV painting. Leave eyelid folds out of painted color and check closure under moving light.

## Motion and verification

Read expression-transfer.md for tissue movement, dental arches and movement sources. Derive paired deltas in head coordinates. Preserve intentional neutral asymmetry. Use the full connected displacement across the lips and lining where margins nearly meet. Inspect the seal in section. A hard mask ending at an eyelid or a tooth can introduce a ridge. Keep moving eyelid returns protected and blend brow motion gradually over the forehead. Fade competing eye motion at full closure. Keep jaw opening, emotional intensity and blink independently reviewable.

Run the bundled check_revision.py from a disposable Blender process for a same-topology motion addition. Use absolute paths. Example with two equally spaced, piecewise-linear blink stages:

    blender -b --factory-startup --disable-autoexec --python-exit-code 1 --python check_revision.py -- BEFORE.blend "Old head" AFTER.blend "New head" --expression Frown --expression Scowl --blink "Half blink" "Full blink" --corrective "Lid tighten"

Substitute the actual names and list every blink stage in increasing order. Omit the optional corrective if absent. Omit blink stages for a mouth-only check. Omit all optional arguments for exact preservation checks alone. Use this on directly editable relative shape keys with zero posed values at file open. Adapt the control binding for bone rigs, drivers on input channels, different blink conventions or intentional topology edits. The script opens files without saving and replaces the loaded scene. Never run it in the user's interactive session.

Require AUDIT_OK. The check compares stored and evaluated head positions, transform, polygon indices and old key positions. It sweeps each requested key in tenths, then samples nine blink positions at full expression, reports corrective values, checks new nonadjacent polygon intersections against the corresponding original blink and checks return to neutral. Review baseline contacts separately. Fewer contacts may mean a gap. Rerun with extra combinations for independently blendable controls. Check triangulated exports separately because different diagonals can change contact results. This check cannot certify visual quality, driver equivalence, separate globe clearance, dental contact or full rig behavior.

Check both arches for collisions, neighboring crown clearance, gum seating, tongue and lining at rest, partial and peak. Measure bite clearance at the arch surfaces and review side and underside with lips hidden. Reopen the versioned output, verify expression reset and show matched cameras, including visible problems. Record what changed, what was protected, which comparisons ran, and which were skipped.

## Continuity

Keep a project-local index with approved base, rejected trial reasons, fitting code, custom maps, viewer assets, test reports and next unresolved issue. Leave personal paths and head data out of distributable skills. Record reusable findings in this skill when a method changes. Do not infer a successful deployment from the existence of build files.
