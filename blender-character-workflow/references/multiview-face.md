# Multi-view sculpting for stylized heads

Start with the [head construction plan](head-planes.md). A multi-view fit can refine a sound layout. When the underlying feature supports are missing, return to the sparse layout before solving displacements.

Start with [the topology and symmetry checks](topology-first.md) on a versioned copy. Use this fitting procedure after the cage passes. Inspect with flat diagnostic colors and real lights while preserving existing paint. Keep personal paths, studies and dimensions with the project.

## Read the volume

1. Separate the fixed skull, eye sockets, cheekbone, tooth-bearing muzzle, lower jaw and throat from the mobile lips, eyelids and brows. Draw the turn of the jaw from chin to rear angle. Inspect horizontal sections through the orbital rims, nose base, lip seal and chin, plus sagittal sections off the centerline. Look for a secondary bulge below the mouth, pinched corners and a shelf across the cheek. Protect designed creases.
2. Pair each calibrated drawing with the same pose and camera of the evaluated mesh. Record camera elevation, scale, center, focal model and expression. Distinguish head tilt from camera tilt by checking the neck. Approximate drawings can disagree. Preserve the residual instead of stretching a view. Hold out an oblique angle for review.
3. Label evidence by kind. Use stable points such as the lip center and nose tip as correspondences. For a silhouette reselect the visible extremum in each section from that camera, every round. For an interior jaw line use the change in surface direction across the cheek, underside and throat. Do not pin a single vertex to all three outlines. Treat paint, lashes, toon outlines and shadow boundaries as appearance evidence unless clay and sections confirm them.
4. Use flat albedo under real lights. Give each region one uniform base color in a Diffuse BSDF or non-emissive Principled BSDF connected to Material Output. Preserve the source palette. Use a broad area light above and to one side, and a weaker fill if needed. Enable cast shadows and use Rendered view with Scene Lights and Scene World. Let the surface and occlusion determine light and shadow. Disallow painted or baked shading, color ramps, fake highlights, cavity overlays and normal edits to disguise defects. Keep lighting, view transform, exposure, palette and assignments fixed across geometry trials. As a separate verification, move the key to the opposite side while holding pose and camera fixed. Real shadows should move. Check sections and contours to confirm the form. An unlit pass may be used only as a separate albedo diagnostic. It cannot show the full structure of the face.

## Portable tools and example

Use [the NumPy helper](../scripts/multiview.py) in Blender Python or a Python environment with NumPy. Run it directly for a synthetic self-test. No model download is required. The helper does not move vertices. Supply a mesh in the chosen local space and define the camera rows in that same space. For perspective use the local projection Jacobian at each point instead, updating after every pass.

~~~python
from multiview import combine, section
# Local axes here are right, toward viewer, up. Displacements are in model units.
rows = [[1,0,0],[0,0,1], [0,1,0],[0,0,1], [1,0,0],[0,.6,.8]]
move, residual = combine(rows, [[.2,-.1, .3,-.1, .2,.1]])
# For a real mesh, recompute crossings every trial, filtering by visible region.
# line = section(points, edges, [0,0,1], height)
~~~

Use one column per observed axis and one row per vertex in the shift array. Divide pixel deltas by pixels per unit and invert image-down coordinates first. Replace example axes with calibrated camera axes. Group points by confidence and visibility. Set missing measurements to zero weight. Freeze support boundaries, smooth the resulting 3D field, check contact and accept or roll back. The check_flat(objects) function checks for simple light-responsive materials with fixed base colors. Check the render engine, visible lights, cast shadows and light movement separately. Verify viewport settings, attributes and material assignments separately.

Record the round number, mesh identifier, projection, expression, baseline, measured deviations, continuity issues and decision. Inspect each view independently and block any major structural error. Share the procedure and synthetic tests without bundling character assets, private paths or other creators' meshes.

## Plan all views before writing coordinates

- Freeze one baseline including shape keys and attached parts. Independently propose signed screen-plane corrections in front, profile and low views. Mark unobserved axes unconstrained. Convert positions to common physical units. Keep a neutral correspondence separate from an expression delta. When only a smiling low view exists, evaluate that pose. Do not use its lips to fit the neutral mouth.
- Assemble all view equations in local coordinates. For a point use the two projection rows. For a contour project each row onto its visible contour normal and discard tangential drift. Weight known views and stable features above inferred shading. Solve the stacked system with displacement regularization. A practical objective is the sum of squared weighted projection errors plus a penalty on the squared mesh Laplacian of displacement, with fixed support boundaries. Avoid triple counting motion along shared axes. Bound the step if the drawings disagree.
- Enforce mirror pairs on the combined neutral field. For each pair average one displacement with the reflected opposite displacement, write that vector and its reflection, and zero midline lateral drift. Fair the combined field before committing once, then enforce and verify pairing again. Smooth displacement for ordinary moves. Existing ripples require a separate localized fairing target on the surface with the lip seal, eyelid margins, alar openings and intentional ridges constrained. Inspect shrinkage. Preserve broad cheek support around the mouth. Roll each lip toward the seam without creating a raised oval. Check the jaw from underneath, then trace the full side profile into the throat.
- Keep vertex identity, rig and UVs where possible. Move coupled pieces and neighboring loops consistently. Propagate basis displacement to relative keys exactly once. Test half expressions and extremes including mouth interior contacts. Avoid accumulating smoothing by rebuilding trials from an immutable baseline.
- Compare matched front, profile and underside renders plus the held-out turn before planning the next change. Log errors by feature, gaps, foldovers and continuity regressions. Inspect personally. Report measured changes with the same mask and scale, and never translate them to likeness percentages. Retain a stronger earlier candidate if later iterations regress. Reopen the selected file and render it again.

## Why these checks are here

- [Blender Studio, Sculpting a complete Planar Head](https://studio.blender.org/training/stylized-character-workflow/5d3a1bd54bc3ff1bb9513d3e/) treats broad planes as an early construction stage.
- [PAniC-3D](https://arxiv.org/abs/2303.14587) explains ambiguity from illustrated anime outlines and complex hair. Separate structural evidence from ink and shading.
- [FLAME contour fitting discussion](https://github.com/TimoBolkart/TF_FLAME/issues/18) distinguishes inner landmarks from dynamic boundary landmarks. [Mao et al., CVPR 2025](https://openaccess.thecvf.com/content/CVPR2025/papers/Mao_Learning_Person-Specific_Animatable_Face_Models_from_In-the-Wild_Images_via_a_CVPR_2025_paper.pdf) discuss view-specific outer edges.
- [Todd et al. on shape perception and lighting](https://pubmed.ncbi.nlm.nih.gov/25761340/) found systematic differences in judgments of shape under changing illumination. Use independent geometric evidence.
- [libigl, deformation](https://libigl.github.io/tutorial/#deformation) develops smooth displacement fields. The procedure above is a practical adaptation for editable character meshes. It does not require a trained face model or a particular library.



## Using a Blender orthographic camera

Supply evaluated transforms and render resolution. Fit lens scale and pose first. Read the same samples from the evaluated mesh at the intended frame. Use matched topology if transferring a deformation back to the cage.

~~~python
import numpy as np
from multiview import camera_rows, combine, fair
# obj, scene, three cameras, visibility weights and the edge array come from the scene.
# target_px and current_px have shape (n, 3, 2), measured from the image top left.
rows = np.vstack([camera_rows(cam, obj, scene) for cam in cameras])
offsets = ((target_px-current_px)*[1,-1]).reshape(-1,6)
move, residual = combine(rows, offsets, weights)
move[anchors] = 0
proposal = fair(move, edges, anchors)
~~~

This example assumes one shared set of six weights per visibility group. The displacement field must contain one vector per mesh vertex before diffusion. For sparse markers, solve or interpolate to a dense field first. Do not smooth across disconnected lips, touching eyelids or separate attachments. Check the closure transition at every frame, including adjacent keys and intermediate frames. A blink may need its own correction when the resting eyelid changes. Compare the original and edited closed pose and adjust only the affected key when possible.

## Visible section lines in Blender

[section_review.py](../scripts/section_review.py) traces contours from the evaluated triangles. In a temporary copy, select the mesh. Supply an existing solid line material and choose spacing and radius in local units. The following example assumes a meter-scale model with Z up and X across the face. Rotate into a suitable coordinate system first if necessary. Use minimum_height for a head region on a full body. The height cutoff filters triangles and may leave open ends. Projection overlap, grazing angles and occlusion can hide parts of these lines. Inspect numeric sections to confirm any suspected defects.

~~~python
import bpy
from section_review import trace_sections
source = bpy.context.active_object
lines = trace_sections(source, bpy.data.materials["Line"], (.005,.004), .00018)
~~~

Run again for a different frame in a fresh temporary scene. Never export the inspection curves with the character.

## Measure a contour without confusing it with the jaw

Use [plane_sections.py](../scripts/plane_sections.py) on one isolated evaluated surface. Supply object-space levels in local units. The defaults assume local +Z up, +X screen right and the viewer on −Y. The returned columns give the slice coordinate, left and right bounds, then depth at the left and right contacts. For a rotated orthographic view supply unit camera up, right and toward-viewer vectors in object space. Remove nonuniform scale from the measurement copy first. For perspective, project the visible surface into the camera before comparing.

~~~python
import runpy
measure = runpy.run_path(str(skill_dir / "scripts" / "plane_sections.py"))["evaluated"]
front = measure(head, levels)
side = measure(head, levels, across=(0,1,0), forward=(1,0,0))
~~~ 

Mark rows where ears, neck or other overlapping geometry becomes the extreme. Exclude those rows from a face-width comparison and inspect the intended ridge on a dedicated strip. A jump in the depth of a silhouette contact merits a look at the section. It may simply be a switch between two visible extrema. Report the actual sampling range and the reference uncertainty. The script cannot identify anatomy or judge likeness.

