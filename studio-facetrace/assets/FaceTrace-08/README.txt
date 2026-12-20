FaceTrace 0.8 | Windows | experimental Blender feature tracing
Extract this whole folder to a writable local drive. Blender 5.3 was tested.
Drag a single uncompressed upright GLB bust onto Trace Head.cmd or double-click it to choose a file.
Blender runs separately in the background. It needs no Python install, network service or model weights.
The launcher checks BLENDER_EXE, a blender subfolder here or beside FaceTrace, standard Program Files locations and PATH.
Set BLENDER_EXE to your blender.exe path if needed.

Outputs in Results/<name>-trace-<timestamp>
Open Feature loops.blend. The selected head has named cheek and chin groups plus two bend groups in the default profile.
Toggle the reference mesh in the Outliner to see the cage alone. Disable In Front to inspect occlusion.
patches.json stores normalized Y-up vertices, quad indices and row length per patch.
profile-used.json records the search settings. Existing runs and source GLBs are preserved.

Calibration
The supplied profile targets the original 500K feline-eared bust, facing +Z with Y up in GLB.
Scale and translation are normalized using the bounding box. Rotations, body crops and feature proportions are not inferred.
Use Adjust guides.html in a result folder to reposition dots in local depth views, even after a missed ray.
Save the edited JSON beside your GLB as MODELNAME.profile.json and rerun on the original GLB.
Back up your current profile first. Keep curves ordered, including corners. The jaw runs from chin toward ear.
For large framing changes edit scale and offset_blender_xyz in the profile. Increasing scale zooms out.
The profile assumes a symmetric face with a closed mouth and pointed ears. Other heads may require substantial edits.
The tool searches near anchors for depth curvature, casts onto the visible surface and mirrors the positive-X half.
Check corners, ear bases, occlusion and the mirrored side. Partial patches intentionally have open borders.
No production rigging, textures or automatic face recognition. Not production-ready.
For integration use the same Blender invocation as run.ps1, supplying an absolute input GLB and output root after --.


Full study
The default bust has only beast ears. Each shell connects to seven 48-point attachment rings. Ear guide dots are legacy visual references only. Axis and section placement are calibrated in trace.py. Test tilt moves both ears up to five degrees in either direction.
Neck controls demonstrate turns, nod, extension, side bends and one combined pose. Use one slider at a time. The pinned base stays in place. Inspect the throat for compression. These are provisional poses, not an anatomical rig. See Research.txt for evidence limits. Check scalp spacing and thin quads near the crown before skinning.

0.7 facial tests
12 rings per eye and 18 around the mouth, including two inward rows each.
The default profile is specific to one bust. Face-only mode skips the entire ear and jaw subsystem.
Each run saves Review.txt and motion-tests.json. Checks sample each key alone at 0, 25, 50, 75 and 100 percent.
The report measures the connected face and cavity, counts normal reversals and nonadjacent overlap candidates,
then tests for overlap again with faces inset by 0.1 percent to distinguish seam contact.
Ratios compare individual edge lengths and total patch area to rest. Gaps use normalized units.
Warnings for edge ratios outside 0.45 to 1.65 are heuristics. Open patches cannot establish enclosed volume.
The jaw-open and brow keys simulate regional movement on the lower face and orbital skin. The eyes use measured spherical clearance. There is no jaw bone. The preview images are a separate review of the sample.
Use START HERE.txt for the optional assisted Blender workflow. The supplied prompt requests additional work
beyond the automatic test. It requires a capable assistant with access to your local files and Blender.



0.7 connects both eye rings to the nose and upper cheeks. The full profile also joins the jaw.
Seven rings per nostril fit the sculpted recesses. The nose uses a calibrated position relative to the mouth.
Check the underside before accepting it. There is no automated fit guarantee on other heads.
The lips return into a sealed oral shell. The inferred upper and lower teeth, gums and tongue are separate meshes.
The upper arch stays fixed. The test keys drive the lower arch and tongue with Blender property drivers.
Use one control at a time. The tests check the oral shell and the separate parts against each other at five samples.
Teeth intentionally enter their own gums. Those pairs are excluded. See oral-clearance.json.
The original reference is hidden. The full profile joins forehead, scalp, ears and neck. Eye apertures and the neck base stay open.
No independent nostril flare, tongue rig, individual dental anatomy or combined-expression validation.
Use connections.json for all cage faces. cage.npz stores the deforming cage, excluding the separate oral objects.
See Research.txt for scope, references and the research-first instruction in Blender Prompt.txt.
Dental revision 1 has 14 stylized crowns per arch. The tongue is a simplified editable speech surface.
The arch and cavity dimensions are inferred from the lip region and calibrated for this particular character.
Use the facial cage sliders, one at a time. Hide the upper lip and cheek area in Edit Mode for interior inspection.

Ear constraint
Preserve the original outer ear geometry exactly. Only edit the inner bowl and the transition up to the fixed rim. Keep the back, outer perimeter, tip and attachment fixed. Compare all protected coordinates against the original in every saved pose. Check silhouettes around the head. Reject a result that changes the exterior.
For individual fitting, select the cage and Basis shape key. In Edit Mode deselect all, select the Inner ear only vertex group and disable proportional editing. Keep the outside fixed. Recheck the tilt poses after editing. This profile is calibrated to the sample bust.


Eye fitting in 0.8
Select the head in Feature loops.blend. Under Mesh Data > Shape Keys slide Blink from 0 to 1 and back. Use one test at a time. Leave arc keys driven. Switch Solid shading to Material color for the temporary iris guides. The two eye objects have their origins at their own centers in neutral. Test gaze in neutral only. Neck test keys are demonstrations, not a production rig. Bake drivers or recreate them for game export.

This profile assumes the sample's symmetry, upright pose and landmarks. Recalibrate for each new head. In the model's .profile.json, optional eye_fit values offset (0.335 from medial corner), height (0.16 above rim mean), radius (0.72 capped at midline clearance) and recess (0.045 behind median fit) are fractions of opening width. Inspect the change from the source. For asymmetry, protruding corneas or non-spherical designs fit custom supports first. Never substitute the sample profile without inspection.

Read Review.txt and eye-clearance.json before unwrapping. Clearance excludes the buried strip. Positive buried values mean the hidden edge sits inside the sphere. Measurements are normalized head coordinates. Check the rendered profile, both corners and underside. A passing sample cannot guarantee combined expressions, subdivisions, gaze extremes or export. Regenerate after changing the fit. Old UVs and paint were not transferred.
