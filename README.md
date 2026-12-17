# Blender Character Workflow · Kycera

A Codex skill for building and reviewing editable Blender characters, plus an illustrated account of developing it through repeated attempts at one stylized head.

**The project owner's verdict was that the process was inefficient with current models and the result was not worth the cost.** The files are public so you can inspect the result, see which tests caught defects and decide which parts of the workflow are useful to you.

<p><img src="docs/images/front.jpg" width="32%" alt="Kycera front"> <img src="docs/images/turn.jpg" width="32%" alt="Kycera three-quarter"> <img src="docs/images/clay.jpg" width="32%" alt="Kycera in clay"></p>

## Downloads

- [Illustrated documentation · ZIP](https://raw.githubusercontent.com/GrinningStudios/blender-character-workflow/c0dd059c7669594d0eb991913e4be75a3dd9ebd9/Kycera-Study.zip) — extract and open **index.html** offline, or [read the study here](docs/Study.md).
- [Codex skill · ZIP](https://raw.githubusercontent.com/GrinningStudios/blender-character-workflow/c0dd059c7669594d0eb991913e4be75a3dd9ebd9/blender-character-workflow.zip) — instructions, 25 reference notes, 17 Python helpers and the skill license.
- [Kycera head only · ZIP](https://raw.githubusercontent.com/GrinningStudios/blender-character-workflow/c0dd059c7669594d0eb991913e4be75a3dd9ebd9/Kycera-Head.zip) — editable Blender 5.3 file and a GLB gaze example. [Read the controls and limitations](docs/Head.md).
- [SHA-256 checksums](SHA256SUMS.txt) · [Browse downloads](https://github.com/GrinningStudios/blender-character-workflow/tree/downloads)

Use the three named ZIPs for the complete set. GitHub's automatic source archive omits the model.

## Try the skill

The [skill](blender-character-workflow/SKILL.md) gives a coding agent instructions and checks for topology, multiview fitting, painting and rigging. It uses English and Chinese. It runs through Codex with access to Blender. Blender's Add-ons window cannot install it.

1. Extract the skill ZIP into `~/.codex/skills/` so the entry file is `~/.codex/skills/blender-character-workflow/SKILL.md`. Preserve any existing local version first.
2. Start a fresh Codex session with access to Blender and a writable project folder. This study used Blender 5.3. The Python utilities have different inputs. Check each script's imports and usage before running it. Some require Blender's Python environment.
3. Attach your own matching front, profile, three-quarter and low-angle drawings. Try this prompt.

> Use $blender-character-workflow to build a new editable head from my drawings. Plan the mirrored loops and mouth interior first. Save the paths and sparse cage, show the wire and clay against each matching view, and pause for review before fitting or painting. List unresolved differences.

The head download contains no body or hair. Its eyes have manual controls and a stored example action. Its mouth has five expression keys. The GLB demonstrates eye playback only. Neither file has been validated for a game engine.

The [MIT license](blender-character-workflow/LICENSE) applies to the skill folder. The study and character files are separate downloads with no additional reuse license granted here.
