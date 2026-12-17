# Face checkpoints for new bilateral heads

Read [Reference matching and independent reviews](reference-review.md) before layout. The required reference targets, blink data, evidence and reviewer rules there apply to both stages.

These checks apply to the entire neutral head cage including both mirrored halves. Exclude separate accessories. For other scopes follow the entrypoint. Use [the face checker](../scripts/face_gate.py) in Python 3.10+ with NumPy and the sibling scripts. The functions raise on failure. Do not replace them with a boolean, catch failures to proceed, or weaken the tolerance or tests for a preferred result.

Read [Spacing and independent review](quality-review.md) before layout. Read [Facial depth and likeness](facial-depth.md). Prepare form_plan from the reference before recording paths. A structural report from an older skill remains diagnostic only.

## A. Save the initial paths before bridging

Use the design images for proportion and the wire examples for flow. Record reference, scale, movement, protected landmarks, inferred depth and a rejection criterion for each disputed area. Keep the planned crease paths, spacing changes, intended poles and compression directions visible on the working views. Start one half with X Mirror, Merge and Clipping. Check the welded mirror result. Draw only the primary paths in the first line mesh. Keep guides separate. Inspect all four views. Save the line mesh and record the paths before any patch fill. A layout file from another build or a selection extracted from an existing face is invalid.

Use a new project directory for each attempt. Supply actual data from the complete evaluated line mesh. Stage A accepts only those five paths with no faces. Name the paths eye.L, eye.R, mouth, jaw.L and jaw.R. Pass each ring once around without repeating its first ID. Pass each jaw from the shared chin center through the rear bend to the side of the skull. Supply the zero-based bend index in each ordered list as the common corner argument. Include at least two spans on each side of the bend. Review anatomical placement and projection independently.

~~~python
import runpy
from pathlib import Path
gate = runpy.run_path(str(skill / "scripts" / "face_gate.py"))
def arrays(mesh):
    return ([tuple(v.co) for v in mesh.vertices],
            [tuple(e.vertices) for e in mesh.edges],
            [tuple(f.vertices) for f in mesh.polygons])
plan = project / "paths.json"
gate["record_layout"](plan, *arrays(line_mesh), ordered_ids, corner=bend_index, tol=tol, form_plan=form_plan)
~~~

Before bridging, complete the [patch plan](facial-cage.md) on separate guides. Use gate["flow"]["layout"] on the named boundaries, check its returned perimeter for unmatched internal sides, and draw every redirect. Show the plan with the loose layout.

Use a tolerance in local units well below intentional spacing. Preserve these landmarks while laying out the coarse strips. If their placement or edge counts prove wrong, return to the loose paths and save a new attempt. Review the actual saved wire before continuing. Keep this run separate from the bridge operation.

## B. Inspect the connected cage before detail

Bridge outward from the paths. Route extra rows away from expression creases. Review both the raw half and the full mirrored result before subdivision, pose or triangulation. Save that exact neutral cage. Use a stable ID map when the evaluated mirror reorders vertices. Each entry maps a layout ID to the corresponding current index. Use None only for unchanged indexing. Declare only individually verified intended boundary pairs such as the neck opening.

~~~python
import json
report = gate["inspect_cage"](plan, *arrays(full_cage), remap=layout_to_cage,
                               allowed_boundary=approved_open_edges)
(project / "cage.json").write_text(json.dumps(report, indent=2), encoding="utf8")
~~~

B also checks through the chin center and follows the exterior strips on the jaw-connected skin. Read report["support"] in [the cage guide](facial-cage.md). Identify the first change of flow and its destination in the existing flow finding and closeups. Include the moving area in motion evidence. Repeat this inspection on the fitted form using the same vertex IDs. Rerun B and review when an older receipt lacks support data.

A named group may join two crossing rows. At an ordinary four-edge vertex, the next edge in the same row lies opposite the incoming one. Switching to an adjacent edge that shares a face fails the continuous row test. An irregular junction on the claimed uninterrupted jaw path requires rerouting the strip. Inspect irregular ring vertices manually. For an existing model, use gate["trace"](faces, ordered_ids, closed=False) to diagnose the path without changing it. A redirected path can be intentional on another design. State where it changes rows and assess deformation. Do not claim an uninterrupted loop.

Before fitting separate ears, record the bare skull using [the attachment protocol](quality-review.md). Repeat B after fitting. Define ear_raw at every call from the current unsubdivided, mirrored ear mesh (None for integrated or absent ears). Recompute it on reopening. Keep it out of handoff.json.

Apply the [mouth geometry checkpoint](oral-checkpoint.md) before cage and fitted reviews. Register scope before layout. Supply packet["oral"], cutaway, pose board and saved geometry file at both reviews. Recompute in Blender at every guard. The code below assumes that packet is complete.

Include packet["files"]["closeups"] in both phases as specified in [Spacing and independent review](quality-review.md). Inspect scan()["skew"], scan()["area_jumps"] and the marked face IDs on both sides.

## C. Review the evidence before running any detail operation

Open the saved comparison images. Use one distinct file per angle showing wire and smoothed surface at matching scale. Review each angle against the corresponding reference or mark the view inferred. Trace the jaw, eye and mouth paths on the mesh, inspect the transition through the underside and compare adjacent rows under real lighting. Include every flagged face and pole in inspection. Test representative motion on a temporary copy, including eyelid closure, mouth opening and a smile for a full expressive face. Check for pinching and intersections in intermediate positions. Save motion evidence. Apply no production rig or paint during these tests.

Record each finding after inspection. Use dictionaries keyed by gate["VIEWS"] and gate["CHECKS"]. Each item has only a specific finding field. Never include a passed flag. Each view also needs a file path under file. For density explain every increase or why the sparse layout suffices. For motion describe the actual tests and result. Record failures, unknowns and missing checks in packet["blocking"] and stop. Keep failures for diagnosis. Never auto-fill approval from file presence or generate placeholder evidence.

~~~python
# Use project-relative file names and reopen from the project directory.
# Store paths as strings and the mapping and boundary pairs as lists.
form = gate["form"]
# Pass the neutral skin object with Mirror and the intended smooth preview enabled.
# Use the same object with Mirror alone for the separate cage arrays.
skin = form["surface"](head)
# Inspect all evidence, then save the cage packet as described in facial-depth.md.
handoff = dict(packet=packet, views=views, checks=checks, motion_file=str(motion_file),
               remap=layout_to_cage, allowed_boundary=approved_open_edges)
(project / "handoff.json").write_text(json.dumps(handoff, indent=2), encoding="utf8")
request = gate["require_review"](report, views, checks, motion_file, skin=skin, packet=packet, ear_raw=ear_raw)
(project / "cage-request.json").write_text(json.dumps(request, indent=2), encoding="utf8")
~~~

Stop and obtain the independent response per the review guide. Then run separately.

~~~python
handoff["response_file"] = "cage-response.json"
(project / "handoff.json").write_text(json.dumps(handoff, indent=2), encoding="utf8")
receipt = gate["require_review"](report, views, checks, motion_file, skin=skin, packet=packet, ear_raw=ear_raw, response_file=handoff["response_file"])
(project / "review.json").write_text(json.dumps(receipt, indent=2), encoding="utf8")
~~~

Start the separate detail invocation with this guard on the reopened, unchanged cage. Load the recorded findings and evidence paths from the project. Do not replace a receipt during this call.

~~~python
handoff = json.loads((project / "handoff.json").read_text(encoding="utf8"))
form = gate["form"]
skin = form["surface"](head)
gate["before_detail"](project / "review.json", plan, *arrays(full_cage), skin=skin, ear_raw=ear_raw, **handoff)
~~~

On mismatch review the changed work afresh. Store the accepted cage separately from subsequent fitting. Keep the recorded paths traceable during fitting and rerun the structural audit on the new coordinates. Recheck visual form and motion. The pre-fit landmark comparison belongs to the original cage.

The script checks evidence structure and edge connectivity. Only direct review can judge whether the images show the right model, the loop follows the anatomy, movement works and the design matches. Neither a digest nor a self-reported finding proves chronology. Never report a recorded review as user approval.


## D. Fitted candidate and approval

Repeat the connectivity, spacing, contact and movement tests for the fitted revision. Preserve the last accepted cage separately. First verify the stored neutral cage and receipt with before_detail. Add cage_review (path to that review.json) to the fitted packet. For each candidate use a new fitted packet and include all visible accessories by stable names. Key feline ear surfaces as "ears". Keep the same reference frame, unit, skin isolation and evaluation settings.

~~~python
skin = form["surface"](head)
parts = {name:form["surface"](obj) for name,obj in accessories.items()}
raw = arrays(fitted_full_cage)  # current Mirror result without subdivision
request = form["fitted"](plan, skin, packet, parts=parts, raw=raw, ear_raw=ear_raw)
(project / "fit-request.json").write_text(json.dumps(request, indent=2), encoding="utf8")
~~~

Stop for a separate fitted review. On return recompute the same arrays from the exact revision.

~~~python
candidate = form["fitted"](plan, skin, packet, parts=parts, raw=raw, ear_raw=ear_raw, response_file="fit-response.json")
(project / "candidate.json").write_text(json.dumps(candidate, indent=2), encoding="utf8")
~~~

Present the candidate as awaiting review. Provide actual file links and name any uncertainties. Respect a requested owner checkpoint. Save review fields revision (candidate revision), role (owner or independent), reviewer (identity), decision (accept only on explicit acceptance), blocking (list), record (file of actual response). If owner approval is requested set owner_required to True in the original form_plan. Reopen and recompute raw, skin and parts before proceeding. Re-run the following guard before UV and paint work.

~~~python
form["before_paint"](plan, skin, packet, parts=parts, raw=raw, ear_raw=ear_raw, response_file="fit-response.json", review=review)
~~~

A changed surface, accessory, objection or comparison requires fresh review. An unresolved criterion can be shown as a failed study. Do not sign off on behalf of the owner.
