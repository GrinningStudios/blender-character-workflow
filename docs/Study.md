# Building a Blender skill around Kycera

**Project verdict · Inefficient with current models. The result is not worth the cost.**

The brief was to turn drawings of Kycera into an editable character head with the sharp planes of a Western comic, the economy of anime features and a pair of feline ears. The harder question was whether a fresh AI session could repeat the work without an artist pointing out the same mistakes every time.

<p><img src="images/front.jpg" width="32%" alt="Released head from the front"> <img src="images/turn.jpg" width="32%" alt="Released head at three quarters"> <img src="images/profile.jpg" width="32%" alt="Released head in profile"></p>

*The downloadable head in Blender. The cropped neck is the open attachment edge. The study covers the head alone.*

## 01 · How a critique became a skill

A front view could look better after an edit while the profile got worse. Lifting the chin shortened the distance from the mouth and left the cheeks hanging low. Pulling out the side of the face to lengthen the jaw made the jowls wider. From below, the underside turned into a continuous rounded shelf.

Those failures were too specific for an instruction like “improve the anatomy.” We started translating each one into a decision the next model would have to make, a view that could expose a bad decision and a file that another reviewer could inspect.

- **First, record the intended change.** To lengthen the underside, identify where the throat starts. Moving the chin forward also moves the front silhouette and changes the lip relationship.
- **Check all the projections together.** Register the front, profile, low angle and three-quarter drawings separately. Examine the skull, jaw turn and throat in the same proposed 3D edit. A misplaced eye makes a poor camera anchor.
- **Keep the failure visible.** Compare the same cameras in unpainted clay and wire. Reverse the light and orbit between views. A flattering still can hide a hollow cheek or a crease behind the jaw.

We tried repeated rounds of review, first with three views, then four. Raising the target from a ten-point scale to 98 out of 100 did little to correct generous judgments. The useful feedback named a particular edge, the direction it missed and the view where the repair had to hold. An experimental points system was retired. Direct Blender scripting and Blender MCP both featured in the work. The project did not isolate their effects in a controlled comparison.

## 02 · The wire changed the order of work

<p><img src="images/cage.png" width="48%" alt="Earlier sparse cage with the eye, mouth and ear topology exposed"> <img src="images/clay.jpg" width="46%" alt="Final dense head in unpainted clay"></p>

*Left, an earlier fitting checkpoint. Right, the released head under studio light. These show different stages of construction. The sparse file is historical evidence and is not bundled as a second model.*

The wire revealed problems that painted views concealed. The two sides could drift independently. A long strip at the ear root could tug on the temple. Adding subdivisions made a flawed layout expensive to change. The next trials began from fresh topology and reused the instructions.

The workflow now starts with a small mirrored layout. Save the open paths around the eyes and mouth and trace the jaw border before filling the gaps. Place the ear roots against the skull in both front and side views. Build the shell with as few smooth spans as can carry the curve. Look at the back of the root before adding the inner fold.

The first sparse review of the documented fresh build flagged five problems, including a recessed ear root, a short underside, conflicting cheek and jaw widths, a lip gap and a floating lash root. At the fitting stage the head had 750 quads per side and each ear had 88. Keeping the loops sparse made it possible to trace the pull from one feature into its neighbor.

**Even the review drawing needed review.** A diagnostic marked a stray edge on the forehead. The overlay had used the face offset of 1,500 to label ear vertices whose offset was 1,540. Checking the mesh indices prevented a needless geometry edit. A corrected sheet went back to the reviewer.

The later fit passed 24 technical criteria. The far inner lid still missed its reference by 11.22 pixels against a 12-pixel tolerance in that drawing. The far cheek was full and the oblique neck alignment differed. A pass tells us what the check allowed. It says little about whether an artist would approve the portrait.

<p><img src="images/above.jpg" width="48%" alt="Top-down inspection of the final brow, nose and mouth"> <img src="images/below.jpg" width="48%" alt="Low view showing the chin, jaw border and attachment cut"></p>

*Inspect the brow and nose from above, then follow the chin toward each rear jaw corner from below. The mirrored ears overlap in exact profile, unlike the drawing.*

## 03 · A mouth has to open

The exterior got ahead of the inside in an earlier build. That made a late repair harder because the approved lip surface and the paint already existed. The current skill requires the lining, both arches, gums and tongue at cage review, before the UV and paint stage. A temporary clearance guide cannot substitute for the actual parts.

In one repair, closing the lip gap left dark corners in profile. A subsequent revision widened the upper dental arch around the canines and premolars by 14.4%. The visible upper teeth then spanned about 85% of the opening, up from 73%. The check sampled 49,976 tooth points across 25 positions and five cameras for the transition from rest to a small smile. It left a separate problem to judge in the laugh, where the tongue could disappear from below.

<p><img src="images/smile.jpg" width="48%" alt="Smile mouth shape"> <img src="images/laugh.jpg" width="48%" alt="Laugh shape showing teeth and tongue"></p>

*Two mouth keys on the released model. These presets isolate the mouth. An animator still has to coordinate the eyes and expression.*

## 04 · Prove that the eyes move

A gap behind the eyelid was visible from the temple. There was also a second pupil in the underlying eye texture and a blink control that failed to move the lids. A normal front portrait missed all three.

The repair extended the lid surface inward by four rows, separated the white of the eye from the moving iris and pupil, and sampled the curved surface across a five-by-five grid per eye. The gaze control now combines aim with convergence, lid follow and separate winks. Follow diminishes as the lids close. A remaining profile line came from UV coordinates crossing islands. Checking the same view in clay helped isolate that specific fault.

<p><img src="images/look.jpg" width="100%" alt="Gaze displaced to the side"><br><img src="images/wink.jpg" width="100%" alt="Independent wink"><br><img src="images/blink.jpg" width="100%" alt="Both lids shut"></p>

The [eye response record](eye-response.json) comes from the final gaze build before isolating the head. Across 13 poses the normal run reported zero errors. Deliberately disconnecting pupil motion caused 24 error messages. That second result matters. It showed that the test could catch a broken connection.

A first export also split the animation into clips so an iris could move without its pupil. The release combines the four tracks into one GLB animation. The exported file went back into Blender for checks at frames 1, 11, 22, 29, 40, 49, 55, 67, 80 and 96. The standalone Blender file was separately reopened and checked for lid closure, mouth response and invalid drivers.

## 05 · What the next run inherits

The published skill contains a main instruction file, 25 reference notes and 17 Python helpers. For a new head, start with the reference review, topology and multiview notes. Read the jaw, eye, mouth and ear instructions before laying out their paths. The later UV, paint and rigging notes depend on the earlier geometry decisions.

1. **Topology.** Save the sparse paths, then the connected cage. Require independent inspection of both sides and all reference views. Include the mouth interior.
2. **Form.** Fit the connected surface. Compare silhouettes, sections, clay and the wire again. Test temporary movements on a copy before committing to paint.
3. **UV and paint.** Inspect the unwrapped islands and check the painted face under changed lighting. Keep the shape legible with the paint disabled.
4. **Rig and delivery.** Exercise the actual controls, break a connection on a disposable copy to test detection, reopen the saved work and reimport any promised export.

The public copy removes a project-specific cleanup permission. A new user has to authorize cleanup for their own project. The [head guide](Head.md) explains how to inspect the result and play the four-second eye study.

## 06 · What it cost to get here

Every fresh start required another cage, matched views, inspection and corrections. Every change that broke a neighboring feature sent work back through review. Reviewers could agree on a passing score while the owner immediately saw the wrong jaw. The most expensive input was repeated human direction about things the workflow was meant to catch on its own.

The files preserve useful checks and a working demonstration. The final head is dense, the far eye and cheek still depend heavily on viewing angle, and the expression controls cover a limited range. There is no verified game-engine or dialogue performance. For a repeatable production workflow, the owner would still have to budget for substantial artist supervision.

**Inefficient with current models. The result is not worth the cost.** This is the project owner's verdict on this experiment. No complete, verified accounting of tokens, elapsed labor or dollars was available for the whole project. The study makes no cost claim about other models or workflows.
