# Local expression review

Offer the editable Blender file and local review first. Treat Tailscale as optional. Keep installation and local use working when it is absent or signed out. Give the user a direct file path and simple instructions. Keep private character data separate from release files.

## Offline review

For the current FaceTrace viewer format, produce a self-contained HTML file. The recipient opens the file in a WebGL-capable desktop browser. No server, account, Python, Node or Tailscale is needed to view it. The snapshot contains the head and all exported motion, so handle it as private data. It does not automatically track edits. A phone file preview may block scripts. Verify the actual device before claiming support.

For the builder, use trusted project-generated input only. Put the version-matched index HTML beside its local Three.js and orbit modules. Use the matching compressed binary from the same export. Run the bundled script with Node and an existing node_modules folder containing esbuild and three, including the matching Three.js license. The builder refuses to replace the output. It assumes the FaceTrace head.bin loader and does not convert arbitrary Blender files.

    node offline_viewer.cjs indexNN.html headNN.bin.gz NewReview.html PATH_TO_NODE_MODULES

Open the resulting file with networking disabled. Check a real rendered frame, five expression controls when present, half and full strength, reset, blink, profile, rotation, zoom and loop. Check both desktop and phone-size layouts. Record what ran on actual hardware versus emulation. Confirm no remote requests. If the format changes, adapt the exporter first. Keep local Blender review available when an HTML build cannot run.

## Optional private phone access

When requested, check for an existing authorized private route and running viewer. Preserve its identity checks and unrelated services. Do not assume the user's machine, account, port or hostname. Never weaken an existing private endpoint for convenience. If Tailscale is unavailable, explain that live remote review is optional. Do not open a public tunnel or expose a listener on every interface. An offline file on the computer is not itself a phone link.

## Version consistency

Record mesh order, morph names, per-object counts, blink stages, corrective driver formula, camera controls and binary layout together. Existing keys must keep their indices unless the reader and writer change together. Make the loop, direct links, slider and reset agree. On narrow screens keep controls reachable, using separate rows for expressions and navigation. Test all old controls after adding one. Stage and verify the matched page and binary locally before switching the live pair. Preserve the last working pair for rollback. Check the actual served version, asset responses and console. A title alone can load even when the binary is incompatible.
