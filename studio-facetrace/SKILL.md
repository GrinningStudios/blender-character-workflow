---
name: studio-facetrace
description: Build or review Grinning Studios Headmaker Step 6 facial topology in Blender. Use for FaceTrace cages, mirrored eyelids and globes, oral anatomy, dental fitting, ICT expression transfer, smile, grin, frown, scowl, blink corrections and offline or private motion review on an existing head.
---

# Headmaker Step 6

## Choose the task first

For an existing head, motion edit or viewer request, start at the latest approved save. Skip construction and sample replay unless rebuilding was requested. Read [Revision and anatomy checks](references/revision-review.md) and [Whole-face motion](references/expression-transfer.md). For preserved topology run [the Blender comparison](scripts/check_revision.py) with the actual names and controls. For local, offline or phone delivery follow [viewer delivery](references/viewer-delivery.md) and use [the offline builder](scripts/offline_viewer.cjs) with compatible assets. Local review is the default. Tailscale is optional.

For new topology, follow the construction path below. For new anatomy or motion requirements, verify the relevant research and save the sources, limitations and tested decisions.


For new construction read [the recovered Step 6 prompt](assets/FaceTrace-08/Blender%20Prompt.txt), [operation and limits](assets/FaceTrace-08/README.txt) and [research record](assets/FaceTrace-08/Research.txt). Follow the user's current scope. For topology review deliver raw editable wire first. Do not create expression demos, rig, unwrap or paint when only topology is requested.

## Identify the inputs

Preserve the approved head, references, scene and rig. Use a new folder on the working drive. Verify the actual input, upstream version and axes. Step 5 normally supplies a reduced, upright, single uncompressed GLB. Do not run reduction again automatically. For multipart Humanoit exports keep the approved reference intact and isolate a working surface. Identify separate eye cards, lip ribbons, ears and dental parts. Never rely on painted mouth strips as oral anatomy. Do not carry forward failed experimental meshes.

Inspect the front, both sides, back, obliques and underside. Identify actual ear type and protect approved ear exteriors, jaw and facial landmarks. Use matched images from that character. Consult the research record and verify anatomy, edge flow and motion for new regions before changing them. Keep private assets local.

## Recover the intended edge flow

Use the archived [0.5 generator](references/05-trace.py) and [guide](references/05-profile.json) as construction evidence. Compare the original extend_mouth and cheek strips with the 0.8 generator. The right-hand 0.5 example is the target for connectivity. Follow the contour beyond both commissures, widen the outer rings into the cheeks and carry them down the tapered chin to the jaw. Check the redirects and pole placements, especially below the lip and at the nasolabial transition. Ring counts alone do not reproduce that pattern. Reject pinched corners, isolated concentric patches, rectangular transitions, arbitrary grid holes, and equating neutral collision checks with approval.

The original 0.8 sample has 18 rings of 56 around the mouth and 12 rings of 48 per orbit. Inspect the source's actual paths, bridges and face indices. Keep true lid margins, inward returns, globe support, and continuous eyelid-to-brow, nose and cheek paths. Distinguish the alar wing, nostril recess and rim. Plan the lip roll, seal, continuous mouth lining, upper/lower arches and gums, and tongue separately. Join them anatomically, keeping moving parts separate.

## Fit the character

Copy assets/FaceTrace-08 into the working folder. Calibrate the views and anchors using editor.html and save a model-specific .profile.json by the source GLB. Check the camera and eye_fit parameters and every path before bridging. The supplied profile belongs to one beast-ear bust. For lateral elf ears or different proportions follow the custom fitting instructions in the prompt. Preserve tip, perimeter, back and attachment. Never silently apply the beast-ear profile to an elf or change the approved sculpt to fit a template.

Inspect the working copy of trace.py, including trace, rings, extend_mouth, sew, alar_patch, cavity, seat and wrap_lids. Use Trace Head.cmd on the calibrated single mesh, or run Blender in a disposable background process with --factory-startup --disable-autoexec --python-exit-code 1 --python trace.py -- SOURCE.glb OUTPUT_FOLDER. Keep the working copy and calibrated inputs. For custom anatomy, adapt upstream guides and construction in that copy and record the differences. If the stock tracer cannot support the source, disclose the limitation before substituting another method. Label a custom Step 6 cage accurately and record which parts used the stock tracer.

## Verify and hand off

Use matched orthographic views with hidden surfaces occluded. Compare raw wire with the user's topology reference and check the form against their own head. Inspect the connected loops across the whole face and the protected silhouette from front, profile, oblique and underneath. Audit reciprocal mirror pairs, adjacency, pole placement, flipped and intersecting faces, boundaries, oral clearance and any detached patches. For a topology-only request stop at the editable review file and list unfinished regions. For requested motion review follow the original prompt, including eye clearance and dental checks. Read the generated reports. Save and reopen a versioned .blend. Preserve the generator, guide, inputs manifest, constraints and failure notes beside it.

## Version E dental reference

[Recovered dental steps](references/dental-e.py) replay the C, D and E edits on the original unmodified FaceTrace 0.8 finished sample in a disposable background session. They modify in-memory data only. Never apply twice or use the dimensions on a different head. For another character fit the approved result as a reference and test the bite, both arches, neighboring contacts, lining and tongue. The original sample has 14 teeth per row. The front teeth grow more than the posterior teeth. Preserve the tighter gaps without intersections. The sample and private character images are not bundled.

## Motion and expression handoff

Read [Whole-face motion and transfer](references/expression-transfer.md) for facial retopology intended for animation, eyelid fitting, mouth interiors and smile review. Check the rested cage and actual eye sections before motion. Preserve a versioned neutral and compare the reopened mesh.

