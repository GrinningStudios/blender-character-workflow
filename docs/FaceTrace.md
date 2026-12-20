# FaceTrace and Blender Character Workflow

Choose the starting point that matches your file. You can review a head on your computer without Tailscale, an account for remote access or a running web server.

## Install or update

1. Download the **Codex skills ZIP** from the [project page](https://github.com/GrinningStudios/blender-character-workflow#downloads). Back up any local changes outside the skills directory.
2. Extract one or both folders into `~/.codex/skills/`. On Windows, open `%USERPROFILE%\.codex\skills` in Explorer. Each folder should contain its own `SKILL.md` directly inside it. Avoid an extra nested folder.
3. Start a new Codex session with access to Blender and a writable project folder. The skills are instructions and helpers for Codex. Blender's add-on installer cannot load them.
4. Keep the original sculpt, references and rig together in your private project. Work on a versioned copy. To roll back, close the session and restore the previous skill folders from your backup.

| Your goal | What to use |
| --- | --- |
| Build or review a whole character | `$blender-character-workflow` |
| Lay out a facial cage after polygon reduction | `$studio-facetrace` |
| Add a facial expression to an approved head | `$studio-facetrace` with the editable Blender file |
| Inspect an existing offline review | Open its HTML file in a WebGL browser |

## Start with a reduced sculpt

Supply one upright uncompressed GLB and matched views of that character. Try this prompt.

> Use $studio-facetrace on my reduced head. Preserve the source and build mirrored loops fitted to this character. Show the editable wire and shaded surface from the front, three-quarter, profile and below. Stop for review before rigging or painting.

For the experimental Windows tracer, copy `studio-facetrace/assets/FaceTrace-08` to a writable working folder. Read `START HERE.txt` and `README.txt`. Calibrate the profile for your head before dragging the GLB onto `Trace Head.cmd`. The included profile is a beast-ear example. New anatomy needs new landmarks and may need custom construction. Blender 5.3 was used for testing. The tracer uses Blender's Python. Interactive MCP work requires a separately configured Blender connection.

## Continue an existing head

> Use $studio-facetrace to add Frown and Scowl to my approved head. Keep the neutral mesh, blink and existing expressions unchanged. Save a new Blender file. Show both expressions at half and full strength with the eyes open and closed. Report new intersections separately from existing contacts.

Check the whole face. Smile is the smaller expression. Happy opens the jaw slightly. Grin keeps the broad smile and closes the bite. Frown lifts the inner brow and drops the mouth corners. Scowl draws the brows down and inward and tightens the lids and lips. These are targets for the artist or agent. Installing the skills does not add controls to a model.

The [revision guide](../studio-facetrace/references/revision-review.md) explains the Blender comparison tool, including its input assumptions. It compares matching topology and old shape keys, samples motion and checks for new self-intersections. Inspect eye clearance, separate dental meshes and shading as well. A retopology changes vertex order, so review it against the sculpt visually instead of using an exact vertex comparison.

The [expression guide](../studio-facetrace/references/expression-transfer.md) covers coordinated cheek, eye, lip and jaw movement. Optional donor transfer uses independently obtained [ICT FaceKit](https://github.com/USC-ICT/ICT-FaceKit) and [Mesh Expression Retargeter](https://github.com/Vidyut/mesh-expression-retargeter). Review their terms before use. Rebuild the correspondence for each character. The download excludes donor data, personal models, fitted maps and third-party applications.

## Review offline or on a phone

Blender is the default review option. For an existing compatible FaceTrace viewer export, the [offline guide](../studio-facetrace/references/viewer-delivery.md) explains how to bundle the matched page, model and local modules. Building the HTML requires Node, esbuild and Three.js. Opening the finished snapshot only requires a compatible browser. The snapshot contains the model, so treat it like the original file. Rebuild it after edits.

The builder expects the FaceTrace viewer format. It cannot convert a raw GLB or Blender file by itself. A mobile file preview may block scripts. Test the actual device before relying on it. Tailscale is optional for a live private connection. No public hosting or phone connection is needed to use the skills.

## What changed

The main workflow adds checks for facial edge flow, outer eyelid corners, globe clearance and smiling through a blink. The companion includes the 0.5 construction references, 0.8 experimental tracer, expression guidance, revision checker and offline bundler. The Kycera study and head are unchanged historical examples. Their available controls are listed in [Head.md](Head.md).

