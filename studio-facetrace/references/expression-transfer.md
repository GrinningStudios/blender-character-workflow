
# Whole-face motion and transfer

## Preserve the source

Record an approved neutral, exact cage, axes, mirror pairs, stage and camera setup. Rebuild landmark correspondence per head. Audit eyelid, lip, nostril, ear and jaw loops before fitting. Use topology distance and component masks to prevent influence jumping across lip, lid or dental gaps. Keep paired changes mirrored in local head coordinates. Preserve deliberate asymmetry.

## Build the expression

1. Review multiple people and multiple intensities separately. [Smile anatomy](https://pmc.ncbi.nlm.nih.gov/articles/PMC4439690/) and [3D measurements across four intensities](https://pubmed.ncbi.nlm.nih.gov/36171175/) guide coordinated motion. Measure direction and relative travel in the current face. Never paste population distances into an unscaled head.
2. Fit the cheek pad, upward and backward corner travel, upper lip lift and cheek compression together. Check the fold alongside the nose in motion. Avoid drawing an S curve into the lip or stamping parallel grooves across the philtrum. Preserve lip thickness while the inner surface slides along the actual dental arch. Check the underside at a grazing angle.
3. Compare the [lower lip center and sides](https://www.plasticsurgerygroup.co.uk/media/oume4vbf/quantitative-analysis-of-normal-smile-with-3d-stereophotogrammetry-an-aid-to-facial-reanimation.pdf). Carry the entire roll and lining back toward the teeth, with greater lift at corners. Keep the hollow over the chin. Check overjet, vertical overlap, gum show, tongue clearance and arch width in profile. Move the lower teeth and gum together with jaw rotation and translation. Check front and rear tooth travel independently. Vary central, lateral, canine and posterior crowns on both arches with rounded contacts and modest rotation. Reject visible gaps, collisions and identical blocks.
4. Build the broader smile separately. [Eye and cheek motion](https://pubmed.ncbi.nlm.nih.gov/26741999/) and [nose and chin variation](https://pubmed.ncbi.nlm.nih.gov/36908751/) guide review. Lift cheek volume toward the outer eye, preserve lid wrap and fade competing lid corrections through blink. Avoid a hard horizontal band below the lower lid. Test onset, peak and release as [distinct phases](https://www.frontiersin.org/journals/psychology/articles/10.3389/fpsyg.2018.00202/full).

## Transfer and verify

Use [ICT FaceKit](https://github.com/USC-ICT/ICT-FaceKit) paired donor expressions and [Mesh Expression Retargeter](https://github.com/Vidyut/mesh-expression-retargeter) on a disposable copy. Fit the donor neutral first. Check landmark sides, mouth center, separate upper and lower margins, both corners, cheek and orbit. Rebuild the fit map after edits. Record coverage and inspect unmapped areas. Keep raw deltas separately. Regularize the connected surface using region-aware constraints. Pin protected features and solve clearance against the recipient's own teeth and eyes. Record which donor channels survive and which controls are custom.

Reopen both files and compare basis, evaluated neutral and face indices. Sweep each expression and jaw in 10 percent intervals plus crossfades. Test each with staged and intermediate blinks, including full closure. Inspect both arches, seal, inverted faces, penetrations, stretched quads, temple and nose ridges and corner pinches. Compare whole face and closeups, front, both obliques, profile and underneath. Check the exported viewer with paused and moving controls. Record residual defects even when sampled collision tests pass. Save scripts, source IDs, references, rejected attempts and user decisions with the version.

## Separate smile intensity from jaw opening

Confirm the intended bite for each expression. In this workflow Grin is a huge smile with a clenched jaw and exposed teeth. Happy is a huge smile with a slightly open jaw. Keep cheek and eye involvement for both. A neutral dental pose may still have a gap. Rotate the lower arch and gums as a rigid unit toward first contact, checking all posterior and anterior surfaces, preserving overbite and allowing tiny numerical clearance. Inspect residual side gaps and check the closed bite with lips hidden. Fit the lower lip and lining around that result. Validate transitions, not just endpoints. Measure evaluated tooth clearance and inspect both front and oblique views.

## Stray lines during expression review

Reproduce the artifact at a fixed camera, then vary antialiasing, depth range, surface sidedness and visibility of internal parts independently. Check actual boundary edges and changes of surface normal in the matching posed mesh. If isolated dark fragments disappear without multisampling, test higher pixel density with multisampling disabled. For real ridges, fit broad local tangent patches to the moving skin with falloff, excluding returns, interior, lip margins and protected features. Recheck the neutral, dental contacts and half poses. Keep viewer-only normal adjustments distinct from edits to the Blender keys.

## Frown and scowl

Separate a sad frown from an angry scowl. Use [facial action combinations, Table 1](https://ibug.doc.ic.ac.uk/media/uploads/documents/tac_survey_2017.pdf#page=2) as a guide. Lift the inner brow and depress the corners for sadness. Draw the brows inward and down, tighten lids and compress the lips for anger. Fit actual surface movement before adding eyebrow paint. Protect the mobile lid loops, fade the squint at full blink and compare evaluated full closure to the existing blink. Log any baseline contact separately. Carry the corner motion through the lining with a continuous field across opposed margins to preserve the seal. Inspect under brow shadows and check the closed lips for gaps and spikes from multiple angles.
