# Kycera head · Blender field guide

Open **Kycera-Head.blend** in Blender 5.3. The head opens at rest with the gaze control selected. All six facial and ear images are packed. The open lower edge is the attachment boundary. There is no body, body rig or hairstyle.

## Move the eyes

1. Select **LOOK** in the Outliner. In the saved front view, press **G**, move the ring a little sideways and up, then click. Watch the pupils and the upper lids together. **Alt G** recenters the ring.
2. In **Object Properties → Custom Properties**, raise **Converge** to test near focus. Try **Blink** from 0 to 1. Reset it before testing **Wink.L** and **Wink.R** individually.
3. Use **Horizontal** and **Vertical** for each eye's aim offset. **Lift** and **Narrow** adjust the lids on that side. Restore **Lid follow** to 1 and the other sliders to 0 for neutral.

## Play the example

Select **LOOK**. Switch an editor to **Dope Sheet → Action Editor** and choose **Gaze study** from the action list. Start at frame 1 and press **Space**. The action is stored unassigned so you can pose the eyes without playback overriding your changes.

At 24 fps the 96 frames cover side glances, a blink, upward and downward gaze, convergence and two winks. Pause at frame 29 for the blink. Return to frame 96 for neutral and unlink the action with the **X** beside its name before manual posing.

## Try the mouth

Select **Head → Object Data Properties → Shape Keys**. Raise just one of **Parted**, **Open**, **Laugh in progress**, **Laugh** or **Smile** from 0 to 1. Inspect from the side and underneath. Reset the value before trying the next key. The lower dental arch, gums and tongue have corresponding driven shapes. Pose the eyes separately. The mouth presets do not supply an entire facial performance.

## Choose a file

- **Kycera-Head.blend** contains 12 meshes and two control curves. The head surface has 23,123 vertices and 22,960 quads. The complete set has 60,591 vertices and 59,664 quads, including the two ears, eyes, brows, lashes, dental arches, gums and tongue. This is dense editable geometry with no live Mirror modifier.
- **Kycera-Gaze.glb** is a playback sample with seven exterior meshes, six embedded images and one baked gaze clip. Choose that animation in a compatible viewer, or import the file through Blender's glTF importer and play the timeline. The GLB omits the mouth interior and interactive controls. Use the Blender file for editing.

The study was checked in Blender. Engine compatibility, extreme combinations of poses, speech and production deformation remain unverified. Public download of this model carries no additional reuse license. The workflow skill has its own MIT license.
