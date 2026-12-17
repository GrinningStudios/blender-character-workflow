# Required mouth geometry before paint

This applies to new humanlike character heads including stylized and anime heads. For existing projects see recovery below. Use [mouth construction](mouth-form.md) and [interior layout](mouth-rig.md).

## Scope before paths

- **Complete** is the default, including for an older plan with no oral_mode. If the request calls for a character head, expressive face, animation, or approval before painting, plan the oral lining, upper and lower teeth, upper and lower gums and tongue. A closed neutral portrait, absent interior drawing, milestone pause or approval of the outer face does not remove those parts. Infer hidden shapes conservatively and disclose them.
- **Study** is only for an explicit stand-alone topology or exterior study. Set form_plan["oral_mode"]="study" before layout. A study can use guides and stops there. It cannot authorize UVs, paint or a production rig.
- **Limited** is for an explicit user instruction to omit specific components or a user-specified anatomy that excludes them. Set oral_mode="limited" and oral_omit to the exact list of excluded role keys. Every remaining role is required. Never infer a limitation from silence or an earlier incomplete result.
- Both narrower modes require form_plan["oral_instruction"] with the exact user wording and packet["files"]["oral_brief"] pointing to its original text in UTF-8 at both reviews. The independent reviewer must compare the cited text to the actual brief and reject unsupported omissions. The checker cannot authenticate instructions. A changed scope requires fresh review.

## Order of work

1. Sketch coupled lip paths, lining, arch envelopes, separate gum and tongue topology with the facial cage. Keep guides separate from the five loose checkpoint A paths.
2. After A, construct the actual sparse components **before the cage review**. Fit their masses around the contact seam and inspect the open mouth. Clearance samples and envelopes are planning aids only. Save a new project version. Run the checkpoint on the scene in Blender. Recompute on reopening before detail.
3. Refine all six components together with the head. Inspect actual lip-to-tooth contact, gum attachment, tongue travel, lining continuity and cheek clearance on disposable copies. Repeat the full interior review at fitted geometry. Keep the cage connectivity and face selections stable. A topology change returns to the affected cage review.
4. Show the owner the cutaway and open-mouth poses alongside the head views before asking for geometry approval. Disclose unresolved defects. Obtain any required approval for the new combined candidate. Rerun before_paint on the reopened scene **before UVs or paint**. No geometry additions deferred to rigging.
5. After painting recheck the unchanged geometry against the approved candidate before rigging. Run the same before_paint guard with the original geometry evidence paths and the painted project's freshly evaluated arrays and oral sources. Keep the evidence project immutable. If geometry differs stop and review the change. Do not call a legacy incomplete paint checkpoint ready for rigging.

## Supply the actual scene at both reviews

Run require_review, before_detail, fitted and before_paint inside Blender with the correct view layer, neutral pose, evaluated Mirror and preview levels. The [oral checker](../scripts/oral_gate.py) reads the current scene. Put the following in each packet, adapting object names. Use the polygon indices from the evaluated mesh, before conversion to loop triangles. Keep a visible, render-enabled neutral assembly for inspection. No geometry is written by the checker.

~~~python
packet["oral"] = {
    "head": head.name,
    "sources": {
        "lining": [{"object": head.name, "faces": lining_polygon_ids}],
        "upper_teeth": ["Upper dental arch"],
        "lower_teeth": ["Lower dental arch"],
        "upper_gum": ["Upper gum"],
        "lower_gum": ["Lower gum"],
        "tongue": ["Tongue"]
    }
}
packet["files"].update(project="geometry.blend",
                       oral_cutaway="interior.png",
                       oral_poses="mouth-movement.png")
~~~

Each role takes a list of whole mesh object names, evaluated polygon selections or both. Use separate selections for integral gum bands, individual teeth or a lining continuous with the head. Selections must have real depth and distinct faces. Supply ordinary evaluated accessories in parts as usual, including separate interior objects. Preserve names and order. Supply the actual saved geometry project for this revision in files.project. Do not substitute the painted file for that evidence later.

- **oral_cutaway** is a distinct PNG board. Show the unpainted wire, open assembled view, side cut, and inside looking out. Label the objects or selected faces, both arches, gums, lining and tongue. Show attachment, orientation, arch curvature and enough oral depth. Confirm the declared selections in Blender.
- **oral_poses** is a separate PNG board. Show closed, partly open, wide open, smile and combined positions using the real parts. Include sections at contact, an upper-incisor/lower-lip speech contact and tongue lift for speech. Check rigid dental ownership, collision and containment. Never use only guide samples or a log. Keep material, silhouette and light comparisons honest.
- The independent response must assess **oral_anatomy** against oral_cutaway and **oral_clearance** against oral_poses. For a narrower brief also assess **oral_scope** against oral_brief. Read the request's required list dynamically. The previous 24-item checklist is insufficient. Reject stand-ins, falsely labeled face selections, objects hidden from delivery, missing oral parts, flat cards, untested clearance or mismatched scene evidence. Record uncertainty when an occluded part cannot be verified. A geometry hash cannot establish anatomy or observed motion.

## Recovery for an approved exterior or a painted legacy head

Keep the approved source and painted checkpoint intact. Work on a new copy only when the user requests a model repair. Preserve exterior vertex IDs, silhouette, materials, UVs and painted images. Inventory the lining before adding anything. Build missing parts as separate editable geometry wherever possible. Preserve a correct connected lining. Do not discard earlier work or rerun unrelated design stages.

For unchanged exterior connectivity, retain the original registered paths, remapping, targets and approvals as history. On the combined repair copy recompute the raw cage, bare scalp proof and evaluated geometry, use fresh phase evidence and renew the cage and fitted reviews under the complete scope. No reconstructed loose paths or backdated approvals. If the original registration is missing or invalid, document that limitation and use the existing repair workflow without claiming a full checkpoint pass. A previous exterior approval does not approve the added interior. Request the required approval on the combined geometry. Only then unwrap and paint the new parts and recheck the assembled result before rigging.
