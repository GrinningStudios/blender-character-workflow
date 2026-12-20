---
name: blender-character-workflow
description: Build, repair and review editable Blender characters with mandatory topology checkpoints, mirrored face and body loops, stylized hair and secondary motion, multiview mesh fitting, UVs and painting, then rigging and deformation checks. Use for anime, stylized or realistic 3D characters and existing rigs. 不用于二维人像或无关场景。
license: MIT
---

# Blender 人物制作工作流

以用户选定参考和用途为目标，交付实际可打开的工程及能够说明相似度和可用性的渲染证据。原型、静态角色、动画角色是不同完成范围。不能从脚本运行成功推断造型还原成功。

局部改善、文件重开和几何一致性检查不等于用户认可整体相似度。用户要求精细复刻时，只有主要识别特征的草模仍是中间结果；原图纹理带来的质感改善也不能证明隐藏结构正确。不要保证“完美复原”。

## Mandatory stage transitions

**Keep the review evidence.** Preserve rejected attempts until the final handoff. Follow [Project cleanup](references/reference-review.md#project-cleanup) for any authorized cleanup.

**Build the cage around the reference.** Before new head work read [Reference matching and independent reviews](references/reference-review.md). Commit the targets before bridging. Inspect the loose paths, then verify both topology and likeness on the sparse cage before fitting. If matching the reference breaks the wire, repair or rebuild the affected paths and repeat the checks. Never reduce a necessary correction solely to protect a pass or avoid effort. Honest failed reviews are expected. Log each one, anticipate neighboring failures and verify repairs across every view.

**Report the review outcome.** Identify the exact model and last verified stage, unresolved defects, evidence, and owner decision. Include the matched views and editable wire. Never infer approval from measurements. When a topology reference is supplied, study its loops before placing the first paths and show the comparison at both reviews. The character drawings govern likeness.

**Before head work read [Spacing and independent review](references/quality-review.md).** Audit the full unsubdivided mirrored cage at construction and again at final fit. Verify the bare skull before separate ear work. Never alter the skull in an ear-fitting operation. Repair stretched strips, oblique wedges, abrupt changes of quad area and pinches before advancing. Inspect the bare cage close up for continuous edge flow even after all numeric checks pass. Verify the direction of the lip, chin and underside turns. The builder supplies observations only. Each new bilateral cage and fitted head requires a separate reviewer and a revision-specific assessment. Automatic pass flags are forbidden. Never label a pending request as accepted. Preserve any owner approval requirement.

**Stylized hair.** Before designing or repairing anime or comic hair read [Hair form and topology](references/hair-form.md). For moving hair also read [Hair motion](references/hair-motion.md) at layout. Plan shared bends and contacts before surfacing. Review the sparse wire and flat-lit volume from matched views plus the rear. For animation, prove the bends on a disposable copy before UVs. Verify the finished rig in motion before claiming animation readiness. Preserve the approved head and ears.

**Eye design and animation.** Before layout, repair, joining or export read [Eye design](references/eye-form.md), [Gaze and eyelids](references/eye-rig.md) and [Deliver moving eyes](references/eye-delivery.md). Plan motion at topology, prove fit on copies, rig after paint. A reusable character requires keyable gaze, convergence, lid follow, full blinks and independent winks. Inspect bare and assembled eyes from all four views plus overhead and temple close-ups. Reopen the final file and measure evaluated control response with [eye_response.py](scripts/eye_response.py). Require a working playback example and verify any promised export. Report static or partial work explicitly.

**Required mouth geometry.** Read [Mouth geometry checkpoint](references/oral-checkpoint.md) before planning any humanlike head or advancing an existing one. A full head requires an oral lining, separate upper and lower dental arches and gums, and a tongue **before cage review**. Fit, show and validate the actual parts before geometry approval, UVs, painting or rigging. A pause for approval is part of a full build. Temporary clearance guides never satisfy these requirements. For an incomplete painted project preserve the approved exterior, stop stage advancement and follow the recovery instructions.

**Mouth construction and motion.** Before laying out a humanlike mouth or repairing it, read [Mouth and lips](references/mouth-form.md). For an opening mouth, teeth, dialogue or rig work also read [Mouth interior and controls](references/mouth-rig.md). Verify the visible corner turn independently of the inner seal at cage and fitted reviews. Show the dental clearance and movement evidence appropriate to the requested scope. Test actual controls before claiming a working rig.

**Nose construction.** Read [Building the nose](references/nose-form.md) before layout for new humanlike heads and relevant repairs. Plan the frontal width, profile projection, underside and oblique overlap together. Show the wing and rim sections with cage and fitted closeups. A single tip landmark cannot verify this region.

**Facial depth and likeness are required.** Read [Facial depth and likeness](references/facial-depth.md) and [Face checkpoints](references/face-checkpoints.md) before head work. For each new bilateral head record design-specific depth targets before filling, check the evaluated skin at the cage and fitted stages, then require an independent or owner review of the exact fitted revision before calling it verified or advancing to paint. When the user requested approval, only their acceptance authorizes the next stage. Missing evidence, flattening, a failed visual criterion or unresolved feedback stops dependent work. Never convert a topology pass into a likeness pass. Show incomplete studies as such. Legacy builds retain their original scope and require fresh evaluation before new claims.

Follow these requirements for every in-scope build, including scripted work, Blender MCP, resumed work and handoffs. They are acceptance criteria. Never downgrade a required step to advice. If a required check cannot run, name the blocker and the last verified stage. Keep dependent work blocked until the check passes. Examples, artist preferences and numerical starting values are optional. A local change request does not waive earlier checks. Respect explicit user scope and higher-priority instructions. Identify any explicit exception and its effect on verification.

**Topology → mesh form → UVs and painting → rigging.** Before editing read [Topology first](references/topology-first.md). Record the current stage, artifact and outstanding checks in the project. Advance only after the evidence for that specific revision is complete. Missing, failed or stale evidence blocks the next stage. Fix the earliest defect and repeat its checks. Never infer acceptance from symmetry, quad counts, a render, a successful script or a previous agent's summary.

1. **Plan and lay out paths.** For a new head use [Designing a sparse facial cage](references/facial-cage.md) before the first face. Map the sections, count shared patch edges and plan each change in density. Keep the patch sketch separate from the five primary paths. For a new bilateral face read [Head construction](references/head-planes.md) and [Face checkpoints](references/face-checkpoints.md) before creating geometry. Start with mirrored loose eye and mouth rings and the two chin-to-joint paths. Run checkpoint A and inspect the layout before filling any patches. A filled grid with openings for later feature loops fails this step. Never reconstruct earlier evidence by stripping faces from a finished grid.
2. **Build and prove the cage.** Bridge from the accepted loops one region at a time. Trace the actual exterior support strips and the jaw through the midline. Inspect the first redirects during motion. Justify added rows by a specific shape or movement need. For new bilateral heads, run checkpoint B, inspect its results and complete the recorded review before detailed shaping. Keep a separate execution boundary between layout, bridging, inspection and detailing. No single unattended pass through these stages. For all characters verify actual edge flow, mirror correspondence, poles, boundaries, spacing, normals and crossings. Compare unsmoothed wire and smoothed form in matched front, profile, below and oblique views. Test representative movement on a disposable copy. Report failures and unknowns honestly. A geometry check cannot judge likeness.
3. **Fit the form.** Work from silhouette to detail in the same views together. Preserve likeness on topology-only repairs. Repeat checks after changes. A connectivity change invalidates cage acceptance. A shape change requires new form and movement evidence. Lock topology and vertex identity before UVs.
4. **Paint, then rig.** Check UVs, distortion, seams, baking and textures before production rigging. Verify weights, motion, combinations, saved file and requested exports. Never paint away shape errors. Stop at the requested scope.

**Scope and recovery.** Read-only inspection, skill maintenance and review requests do not authorize model edits. For existing assets inspect the affected topology and dependencies in place. Preserve valid work, original files, vertex IDs, materials and rig data. For an intentionally partial or non-bilateral design apply the relevant checks to the actual region and document exclusions. Never classify a fresh full face as a repair, partial test or static exception to skip a checkpoint. A stopped study can be shown with its unresolved stage identified. Continue authorized repairs without seeking routine approval. Pause at the user's requested review boundary.

**Handoff.** Preserve the layout record, exact cage, report, reviewed evidence, remaining issues and next permitted step in the project. On resume, recompute the cage and evidence hashes and compare them with the saved review before relying on it. Do not backfill a missing review from a final render. Report the last verified stage, evidence links and anything untested. Use [Free lessons](references/character-lessons.md) for worked examples.


For head and facial work, read [Head construction](references/head-planes.md) before laying out topology or changing coordinates. Plan separate front width, far cheek, rear jaw, socket and mouth support in the sparse mirrored cage. Check them in front, profile, low and oblique views before detail. In a from-scratch skill evaluation, begin every post-update build with an empty mesh and a new layout based on the original references. Keep earlier geometry, control points, fitted parameters and shape generators out of the new construction. Reuse only the reference and inspection setup. Apply this to evaluation builds, preserving existing assets in repair work. When the user is reviewing each attempt, show one version, pause for their assessment and use that critique to research and revise the method before the next build.

For anime cat ears, nekomimi or feline ear repairs, read [Anime cat ears](references/anime-cat-ears.md) before planning the scalp and ear topology. Start with a few mirrored quads, check the smooth outline and attachment from all views, then add only the strips needed for individual folds.

## 开始工作

- 读取项目说明，检查原图、已批准参考、现有模型、贴图、脚本和实际 Blender 版本。先查看图像内容，不能只凭文件名或对话中的文字描述建模。
- 对话引用不含图片时，尝试读取原对话和已知项目资源。仍无法取得目标图时，请用户补发；不要自行换一个人物继续。
- 从请求判断范围。只修脸部时保留无关身体和头发；完整人物才进入全身阶段。用途不明确而影响拓扑、绑定或交付格式时，询问这一项，同时推进不依赖回答的资源检查。合理假定的范围要标明；未答复不等于用户确认删减原图可见部件。
- 后续反馈持续更新当前范围和待修项。“头部和头发”不自动包含脖子；用户明确不要的部件应移除。保留用户纠正过的脸型等约束，修好一项后继续处理其余已要求的问题。
- 默认在新版本中工作，保留用户手工修改。新参考若换了角色，建立独立版本链，不沿用旧人物特征。
- 仅记录操作、复盘或更新技能时，不重新生成、修改或切换 Blender 工程；将项目路径、参数与历史证据留在项目文档，将可复用判断写入技能。

## 参考准备与视图配准

优先使用已有参考，在需要并经用户要求或允许补图时使用下面的九视图方法。参考准备不是建模步骤。仅更新技能、审查拓扑或修复现有工程时不要生成整套图片。

- 水平每隔 45° 一张：正面 0°、左前 45°、左侧 90°、左后 135°、背面 180°、右后 225°、右侧 270°、右前 315°；另加正上方顶视图，共 9 张。默认不生成正下方图片。
- 左右以角色自身为准：左侧鼻尖朝画面右，右侧鼻尖朝画面左。顶视相机从正上方向下看，角色前方朝画面下；不能用低头正面图代替顶视。
- 先读取 imagegen 技能并查看原图，使用内置图像生成工具，每个视角单独调用。所有视角共同引用同一原图和人物特征约束，保持脸型、五官、发型、颜色、表情及当前制作范围；只做头部和头发时不添加脖子或身体。
- 统一白底、方形画幅、完整轮廓和留白；水平视图要求相同尺度、相机高度和正交投影。逐张检查实际方向、裁切与人物特征，再横向比较轮廓、关键点和发束结构；明显错误的视图先修正，不能只按文件名验收。
- 原图保留为主基准，侧后方和顶部的隐藏结构标明为设计补全。生成图未经几何标定，存在冲突时以原图为准并记录需要建模统一的部分，不能当成严格一致的三维投影。
- 将 9 张独立图片、原图、视角名称、提示词及来源保存到项目内独立版本目录，提供可逐张查看的索引。完成参考检查后继续建模，不因生成参考图完成而结束建模任务。

## 制作和验收

开始制作时读取 [制作与验收流程](references/production-workflow.md)，按当前阶段使用对应内容，不必执行所有阶段。
使用生成脚本、批量变形、自动取景或修改现有工程时，再读取 [Blender 执行与版本可靠性](references/blender-reliability.md)，其中也包括参数中线与周期接缝检查。
用户强调原图质感、丝滑发质、UV 对齐、光照、肤色灰白或腮红，或处理局部 UV、发片透明边缘时，读取 [静态插画质感与遮挡诊断](references/static-illustration-finish.md)，按需使用肤色灰白诊断、图片纹理 UV 验收、细丝发质与冠部长发衔接的方法。
精修眼神时使用该文的“眼面、虹膜与镜片”分层诊断；发根和后脑接口先隔离支撑面、内层与细丝。原生曲线检查、着色模式输入及实时视口异常的处理见执行可靠性文档。
连续修发质时，按该文的“发质修正闭环”先定位责任曲面与纹理，再决定修改；保留可用基线，并区分已采用、已否定和待验证的试验。
刘海出现规则缺口、鬓发混入肤色，或顶视出现中心破洞和放射拉伸时，重点检查该文中的边界采样、面内 UV 插值和极点结构。

1. 区分外形参考与布线参考。先检查对称面、拓扑、关节及五官环线，再开始具体塑形。
2. 配准参考和相机，保存单位、坐标轴、画幅、裁切、投影方式和关键点；不明视角按近似参考处理。
3. 只复用来源许可且通过拓扑验收的可编辑模板。先确定环线和极点，检查镜像后再从整体轮廓到局部体积塑形。
4. 做完整脸部时覆盖眼球/眼面、眼睑与眼角、眉睫、鼻部、唇缝与口周、下巴和耳部；颈部衔接仅在包含脖子时制作，口腔、牙齿、视线、闭眼和表情随用途决定。
5. 在投入完整发型与材质前，先用隐藏头发的正、侧、斜侧灰模检查脸部粗形，特别检查下巴底部收口与侧面深度。原图投射和烘焙阴影不能代替几何检查。
6. 全身、服装和配饰也先检查拓扑，再完成网格塑形。网格通过验收后再展开 UV 和绘制贴图，最后绑定并验证动作。
7. 局部关键视图复核后，再从明确保存的同一版本工程输出交付多视图，分别报告视觉相似度、网格/资源有效性和用途可用性。注明 UV 和穿插检查的对象、方法及未覆盖部分，只报告实际执行的检查。

如果一轮修形没有改善主要问题，定位是参考冲突、相机、模板结构还是修改方式的问题；更换必要的方法后再迭代。不要不断增加细分或微调参数却不比较实际渲染。没有可靠输入或工具能力不足时，说明具体缺口，保留可复用成果，不伪造完成状态。

## 工具选择

- 批量构建、参数修改、渲染、打包与检查可使用 Blender Python/CLI；交互观察、雕刻和最终打开检查可使用可用的 UI 工具或结构化接口。
- 先检查连接能力。MCP 未连接不代表 Blender 不可用；若本地 CLI 可用，可直接继续。不要把某台机器的安装路径或某次版本写成通用依赖。
- 需要补绘设定图或生成纹理时，使用当前可用的图像生成能力，并读取相应技能。保留来源和提示词，标明新增设计；补图不能当作隐藏几何的测量证据。
- 缺少参考图时，记录推断和不确定性。仅在需要进一步配准或补图的阶段请求必要信息。
- UI 粘贴超时后先查看输入是否已经出现，再决定重试，避免重复执行。将界面状态、CLI 退出码、输出存在与实际内容分别确认。

## 交付与清理

制作交付包含当前 `.blend`、实际渲染对比、必要检查结果及简短说明。打包后重新打开最终文件，确认贴图、相机、可编辑对象和修改器状态。只对已验证用途作承诺；没有测试动画就不称为可动画角色。

用户要求清理时停止相关写入任务，枚举当前授权项目的工程和备份，优先移入废纸篓并保留恢复清单，验证残留及当前打开场景。明确清理原生 `.blend`/数字备份还是整个生成目录；范围明确的请求直接执行，不重复确认。不要将清理一个项目扩大为删除其他项目、原始参考、软件或资源包。同步文档中已经失效的工程路径。

## Stylized head revisions

After topology review, inspect form with uniform diagnostic colors, real lights and cast shadows. Keep production textures unchanged during geometry review. Never paint shading or gradients to suggest a geometry correction. Read [Multi-view sculpting for stylized heads](references/multiview-face.md) before any geometry edits. Plan front, side and underside constraints together, recompute visible contours per view, smooth the combined 3D displacement, then verify the same mesh in clay and color with an additional oblique check. Keep the user's view and review requirements.

## Facial review after polygon reduction

Use [topology first](references/topology-first.md), [eye form](references/eye-form.md) and [eye rig](references/eye-rig.md) for a new facial cage, fitted globes and blink review. For expression work follow the studio-facetrace expression-transfer guide when available. Test both the full face and far-side silhouette.
Read [Facial cage checks](references/facial-cage-checks.md) before editing a reduced head. For a saved face, preserve existing expression keys and use the optional $studio-facetrace companion for motion comparisons and offline viewer packaging. Local review works without Tailscale.
