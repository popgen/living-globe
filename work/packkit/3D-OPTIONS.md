# 3D creature options for Living globe

Research date: 2026-12-24 (Lima) / 2026-12-25 UTC. Question: are there free connectors, plugins or tools (Hugging Face or elsewhere) that can turn openly licensed photos of a species, and possibly videos, into a standalone 3D creature that can be lit, shadowed and animated in a browser (three.js / glTF)?

## How to read this

- Every factual statement carries the URL of the page it came from. Web pages were read through a fetch service that often returned a stored copy; where it gave the copy date it is shown as "(copy YYYY-MM-DD)".
- "(HF live)" means the fact was read on 2026-12-25 UTC through the Hugging Face connector that is attached to this session (Space status, model cards, licences, paper abstracts, the tool lists of Spaces). The URL given is the matching huggingface.co page.
- "Judgement" marks my own reasoning from the sourced facts. It is not a sourced claim.
- "NOT CONFIRMED" means I could not read a page that states it. Section 9 lists these in one place.
- Comparison articles written by vendors or affiliate sites are marked "secondary" and used only where no primary page was read.
- Nothing was generated. I inspected tools and their parameters but did not run any Space, so no GPU quota was spent and **no claim here about output quality on animals is tested**.

## Bottom line

1. **Yes, and the connector is already attached.** A Hugging Face connector is live in this session, and two MCP-enabled Spaces cover the whole chain without any paid service: a public image URL becomes a textured GLB (`trellis-community/TRELLIS`, MIT), and that GLB's URL becomes a rigged GLB with a skeleton and skin weights (`townbox/character-animation-for-agents`, tool `rig`, SkinTokens, MIT). The same Space can then add a two-second motion from a sentence such as "An object walks forward." (UniMate).
2. **The catch on motion is the licence, not the technology.** UniMate was trained on two-legged, four-legged, bird, marine, insect-like and snake-like skeletons, which is exactly the coverage this project needs, but its weights are CC BY-NC 4.0 ("non-commercial research use") and its authors say the provenance of part of its training data is unclear. The rig itself (SkinTokens) is MIT and safe to keep.
3. **The free quota is small.** A free Hugging Face account gets 5 GPU-minutes a day on ZeroGPU Spaces; PRO gets 40. One creature (generate, rig, animate) is a few GPU calls of roughly 20 to 60 seconds each, so expect a handful a day on the free tier (estimate, not measured).
4. **No tool found merges photos of different individuals into one model.** A photo set helps only by letting you pick the single best photo. The research that learns a species from web photo collections (3D-Fauna, MagicPony) covers four-legged mammals only and its demo is down.
5. **Video is useful for motion, not shape.** Meta's ActionMeshV2 (December 2026) animates a mesh you already have so that it follows a video, and returns an animated GLB; it has a free running demo but a non-commercial research licence. iNaturalist hosts no video and Macaulay Library is permission-only.
6. **Butterflies, dragonflies and flying birds should not be generated.** Build them from flat photo-textured parts on a small hand-made skeleton, as the 2.5D motion library already does.
7. **One practical blocker was seen in this session:** the cloud workspace's shell could not reach `*.hf.space` hosts (rejected by the session's network settings). The connector can still call the Spaces, but downloading the resulting files may need those hosts allowed (section 8).

---

## 1. Connectors usable from Claude (MCP servers and connectors)

### 1a. What the Hugging Face connector can do (verified live)

| Capability | Finding | Source |
|---|---|---|
| What it is | The official Hugging Face MCP server connects an MCP client (Claude Desktop, Cursor, VS Code, ChatGPT and others are named) to the Hub: search models, datasets, Spaces and papers, search the docs, run Jobs and sandboxes, and "run community tools via MCP-compatible Gradio apps hosted on Spaces". Set-up is at huggingface.co/settings/mcp. A "Dynamic Spaces" option lets the assistant call MCP-compatible Spaces at run time without adding each by hand | https://huggingface.co/docs/hub/agents-mcp.md (copy 2026-12-24) |
| Cost | Free. Needs a token with READ permission. Calling a ZeroGPU Space spends the account's daily GPU quota: unauthenticated 2 min, free account 5 min, PRO 40 min, Team 40 min, Enterprise 60 min; it "resets exactly 24 hours after your first GPU usage"; paid tiers can buy more at $1 per 10 GPU-minutes | https://huggingface.co/docs/hub/en/spaces-mcp-servers (copy 2026-12-22), https://huggingface.co/docs/hub/en/spaces-zerogpu (copy 2026-12-19) |
| Which Spaces qualify | "Any public Space with a visible MCP badge". A Gradio Space without it can be duplicated and launched with `mcp_server=True` | https://huggingface.co/docs/hub/en/spaces-mcp-servers |
| In this session | The connector exposes a Spaces tool with three operations: discover, view parameters, invoke. Its built-in "discover" list has 19 Spaces (image generation and editing, background removal, speech, video generation, OCR, segmentation) and **no 3D task**. Any MCP-enabled Space can still be called by name | (HF live) |
| How files go in and out | File inputs are given as a "publicly accessible URL (http:// or https://)"; results come back as URLs. The project's cutouts are already on public URLs | (HF live) parameter listings of `trellis-community/TRELLIS` and `AlayaLab/meshaxiom` |
| Official TRELLIS.2 Space | `microsoft/TRELLIS.2` is running on ZeroGPU but is **not MCP-enabled**: the connector answered "404 ... Confirm that the Space is running and MCP is enabled", and the Space carries no `mcp-server` tag. It can be used by hand in a browser, or duplicated with MCP switched on | (HF live) https://huggingface.co/spaces/microsoft/TRELLIS.2 |
| Hosting your own copy | The ability to "host up to 10 ZeroGPU Spaces" is listed as a PRO benefit, so a private MCP-enabled duplicate of a ZeroGPU Space needs a PRO account (judgement from that list; a free account would have to pay for other hardware) | (HF live) https://huggingface.co/docs/hub/pro |

### 1b. MCP-enabled 3D Spaces the connector can call today (HF live, 2026-12-25 UTC)

| Space | Status | Tool(s) | Input | Output | Licence |
|---|---|---|---|---|---|
| **`trellis-community/TRELLIS`** (921 likes, updated 2026-05-24) | Running, ZeroGPU | `TRELLIS_generate_and_extract_glb`, plus `start_session`, `preprocess_image(s)`, `get_seed`, `extract_gaussian` | Image URL; optional multi-image mode ("stochastic" or "multidiffusion"); texture size default 1024; mesh simplification default 0.95 | GLB file path and a preview video | Space MIT. This is TRELLIS v1, not TRELLIS.2 |
| **`prithivMLmods/TRELLIS.2-Text-to-3D`** (70 likes, updated 2026-10-14) | Running, ZeroGPU | `generate_3d`, plus `start_session`, `generate_txt2img`, `preprocess_image`, `get_seed` | Image URL; resolution 512, 1024 or 1536; texture size default 1024; decimation target default 150,000 faces | 3D asset ("Text-to-Image → 3D or Image-to-3D") | Space licence not read. Built on TRELLIS.2 (model MIT). A community Space by one author, not Microsoft's |
| `AlayaLab/meshaxiom` (7 likes, updated 2026-12-08) | Running, ZeroGPU | `meshaxiom_generate` | Image URL; face budget 2,000 to 16,000 | mesh.glb, mesh.obj ("native 3D mesh"; texture not stated) | Not read |
| `mrboost/image-to-3d-studio` (0 likes, created 2026-11-05) | Running, ZeroGPU | `image_to_3d_studio_generate_3d_glb` | Image URL; engine "Hunyuan3D-2 / TRELLIS" or a depth relief | .glb | Not read. Unknown author: treat with caution |
| **`townbox/character-animation-for-agents`** (updated 2026-11-06) | Running, ZeroGPU | `rig`, `animate_mesh`, `prepare_asset`, `animate`, `inbetween`, `edit_joints`, `expand`, `list_assets`, `view_rig`, `view_animation` and others | `mesh_url`: http(s) URL of a .glb, .gltf, .obj or .fbx up to 60 MB; a text prompt for motion | Rigged GLB (mesh, armature, weights), rig.json, previews; animated GLB | Space CC BY-NC 4.0 because of the UniMate weights. The rigging model and weights (SkinTokens) are MIT. "GPU time is billed to the caller" |
| `townbox/skintokens-for-agents` (rig only) | Paused | | | | |
| `hugging-apps/4danything` (updated 2026-12-16) | Running, ZeroGPU | video to 4D | A video | Deforming Gaussians and renders, not a mesh; about 2.5 to 3 GPU-minutes for 16 frames | Code MIT; weights under the SAM License |
| `hysts-mcp/TRELLIS` | Config error | | | | |

Sources: https://huggingface.co/spaces/trellis-community/TRELLIS , https://huggingface.co/spaces/prithivMLmods/TRELLIS.2-Text-to-3D , https://huggingface.co/spaces/AlayaLab/meshaxiom , https://huggingface.co/spaces/mrboost/image-to-3d-studio , https://huggingface.co/spaces/townbox/character-animation-for-agents , https://huggingface.co/spaces/hugging-apps/4danything , https://huggingface.co/spaces/hysts-mcp/TRELLIS

Running but not MCP-enabled (usable by hand in a browser, or after duplicating with MCP on): `microsoft/TRELLIS.2`, `tencent/Hunyuan3D-2.1`, `kirikir13/image-to-rigged-3d` (TRELLIS.2 then SkinTokens in one page, "Image to 3D to auto-rigged GLB/FBX", MIT), `VAST-AI/SkinTokens`, `facebook/ActionMeshV2`, `facebook/ActionMesh`, `stabilityai/stable-fast-3d`, `TencentARC/InstantMesh`, `VAST-AI/TripoSG`, `Faisal786U/unirig-api`. Not working: `Kyle-Liz/3DFauna_demo` (runtime error), `stabilityai/TripoSR` (runtime error), `facebook/cotracker` (runtime error), `TencentARC/Pixal3D` (paused). (HF live)

### 1c. Other connectors

| Connector | What it does | Free? | Licence | Driven by an assistant? | Animals |
|---|---|---|---|---|---|
| **Blender connector for Claude** (official) | Announced 2026-04-28 as one of nine creative-tool connectors (with Autodesk Fusion, SketchUp, Adobe, Affinity, Ableton, Splice, Resolume Arena and Wire). It "offers a natural-language interface to its Python API": inspect and debug scenes, write scripts, batch-apply changes. Source: https://9to5mac.com/2026/04/28/anthropic-releases-9-new-claude-connectors-for-creative-tools-including-blender-and-adobe/ . A guide says it is a toggle under Settings, Connectors; recommends Blender 4.5 LTS (3.0+ works); "core bpy only". Source (secondary, 2026-04-29): https://mcp.directory/blog/claude-blender-connector-guide | Blender is free. Connector price NOT CONFIRMED (neither page states one) | Blender is open source | Yes, but Blender must be installed and open on the owner's computer | Neutral: clean-up, rig repair, export. Not generation |
| **mcp-for-blender** (community, formerly blender-mcp) | Blender add-on plus MCP server with asset and generator integrations: Poly Haven (about 2,400 CC0 HDRIs, textures, models, no key), Sketchfab (API key), Poly Pizza (about 10,600 low-poly models, free key, many CC-BY), Hyper3D Rodin, Hunyuan3D (Tencent Cloud), Tripo, Meshy, fal.ai. Source: https://github.com/ahujasid/blender-mcp (copy 2026-12-15) | Add-on free; each generator needs its own key or credits. Hyper3D trial key "available only in main-site mode", limit not stated | GPL-3.0-or-later from v2.4.0; MIT up to v2.3.4 | Yes. Needs Blender 3.0+, Python 3.10+, `uv`. The page warns it can run arbitrary Python in Blender, has "no authentication or encryption" on its socket, and allows one MCP client at a time | Depends on the generator |
| **Meshy MCP** (official, remote) | `https://mcp.meshy.ai/mcp`, OAuth. Tools: `image_to_3d`, `multi_image_to_3d` ("from 2 to 4 pictures"), `rig_model`, `animate_model`, `text_to_motion`, `remesh_model`, `texture_model`, `download_model` (GLB, FBX, OBJ, USDZ, STL, 3MF, .blend). Source: https://docs.meshy.ai/en/api/remote-mcp | Conflicting. The MCP page says sign in "on any plan". The pricing page says Free (100 credits a month, 10 downloads a month, one task at a time) has no API access and no multi-view image-to-3D, and lists "API and MCP" under Pro ($20 a month, on sale at $12). Source: https://www.meshy.ai/pricing . Whether a free account can generate through MCP is NOT CONFIRMED | Free-plan output is "CC BY 4.0 license (commercial use with attribution)"; paid is private | Yes | **Rigging is useless for animals**: "works well only with standard humanoid (bipedal) characters"; non-humanoid assets are listed as unsuitable. Source: https://docs.meshy.ai/en/api/rigging (copy 2026-10-27) |
| **Tripo MCP** (official, `tripo-mcp`) | Bridges an assistant to Tripo and imports into Blender. "This project is in alpha." Needs Blender and the Tripo Blender add-on. Source: https://github.com/VAST-AI-Research/tripo-mcp (copy 2026-12-23) | Free plan: 200 credits a month ("approximately 13 models"), one task at a time, 15 downloads a month, and "Models created on Free are public and cannot be used commercially". Source: https://www.tripo3d.ai/help/billing/free-plan-features-and-trial-information . API credits ¥0.07 each from 2026-12-01. Source: https://developers.tripo3d.com/en/docs/billing | MCP server MIT; output rights depend on plan | Yes, with Blender open | **Widest animal rig coverage of the commercial services** (section 5), but paid for commercial use |
| **Rodin3D Skills** (Hyper3D, official) | Claude Code plugin and scripts for the Rodin Gen-2 API: one image, up to 5 multi-view images, or text; output GLB, USDZ, FBX, OBJ, STL. Source: https://mcpservers.org/servers/deemostech/rodin3d-skills (copy 2026-12-21) | Needs an API key and "sufficient API credits"; no free allowance stated. A secondary article says the full API starts on the Business plan: https://agentpedia.codes/blog/best-ai-3d-model-generators-meshy-tripo-hunyuan3d-2026 (updated 2026-12-01) | Plugin MIT; output terms NOT CONFIRMED | Yes | Rodin is the generator the Kirin animal-motion paper used (section 3) |
| **Sketchfab MCP** (community, gregkop) | Three tools: search (keywords, tags, categories, downloadable only), model details, download (gltf, glb, usdz, source). Source: https://mcpservers.org/servers/gregkop/sketchfab-mcp-server (copy 2026-12-21) | Free; needs a Sketchfab API key and Node.js 18+; cloned and built by hand | ISC; each model keeps its own Creative Commons licence | Yes | For finding existing animal models |
| 3D AI Studio connector | Listed in a secondary article as having an MCP connector, rigging at 20 credits, and commercial use on every plan: https://agentpedia.codes/blog/best-ai-3d-model-generators-meshy-tripo-hunyuan3d-2026 | NOT CONFIRMED on a primary page | | | |

---

## 2. Image-to-3D models with free hosted demos

| Model | Date / version | Input | Output | Licence | Self-run hardware | Free hosted demo (HF live) | Source |
|---|---|---|---|---|---|---|---|
| **TRELLIS.2-4B** (Microsoft) | Paper 2025-12-16 | Single image, "preferably with a clear foreground" | Mesh with PBR materials, GLB; 512³ to 1536³ voxels | **MIT** | NVIDIA GPU, at least 24 GB | `microsoft/TRELLIS.2` running, not MCP | https://huggingface.co/microsoft/TRELLIS.2-4B (copy 2026-12-18) |
| **TRELLIS v1** | December 2024 | Single image, or several | Mesh and Gaussian splats; baked lighting, "less PBR-clean than TRELLIS.2" (secondary) | MIT | 6 to 16 GB (secondary) | **`trellis-community/TRELLIS` running, MCP-enabled** | https://huggingface.co/spaces/trellis-community/TRELLIS ; secondary: https://trellis3.app/blog/best-open-source-image-to-3d-models (2026-12-07) |
| **Hunyuan3D-2.1** (Tencent) | 2025-06-13 | Single image | Mesh, then PBR texture | Tencent Hunyuan 3D 2.1 Community License: territory is worldwide "excluding the territory of the European Union, United Kingdom and South Korea"; over 1 million monthly active users needs a separate licence; "Tencent claims no rights in Outputs" | 10 GB shape, 21 GB texture, 29 GB both | `tencent/Hunyuan3D-2.1` running, not MCP | https://github.com/Tencent-Hunyuan/Hunyuan3D-2.1 (copy 2026-11-11), https://huggingface.co/tencent/Hunyuan3D-2.1/blob/main/LICENSE (copy 2026-12-20) |
| Hunyuan hosted "Hy3D 3.6" | Late November 2026 | not read | not read | Not open weights | n/a | "5 free generations a day" on the consumer service (secondary, quoting TechNode) | https://agentpedia.codes/blog/best-ai-3d-model-generators-meshy-tripo-hunyuan3d-2026 |
| **SAM 3D Objects** (Meta) | 2025-11-19 | One image plus a mask of the object | "pose, shape, texture, and layout"; the code example saves a Gaussian splat. Built to be "robust in challenging natural images, handling small objects and occlusions" | "SAM License" (listed as "other", gated); commercial terms NOT CONFIRMED | not stated | Meta's own demo page; community Spaces | https://github.com/facebookresearch/sam-3d-objects (copy 2026-11-19), https://huggingface.co/facebook/sam-3d-objects |
| **FLiTo** (Apple) | ICLR 2027 paper, arXiv 2612.29504; updated 2026-12-21 | Single image (518 x 518) | 3D Gaussians with view-dependent appearance, and meshes; one-step, 0.2 s on a B200 GPU, 3.2 s on a MacBook M5 Max | Apple Machine Learning Research Model licence: "exclusively for Research Purposes", which "does not include any commercial exploitation, product development or use in any commercial product or service" | Mac or NVIDIA GPU | Community Spaces (for example `townbox/FLiTo`), status not read | https://huggingface.co/apple/FLiTo |
| idol (speridlabs) | Updated 2026-10-29; 1,940 likes | Single image | Gaussian splat | Apache-2.0 | not read | `speridlabs/idol` and several MCP-tagged community Spaces | https://huggingface.co/speridlabs/idol |
| Direct3D-v3 | Updated 2026-12-22 | Image | not read | MIT (Comfy-Org repackaging) | not read | not read | https://huggingface.co/Comfy-Org/Direct3D-v3 |
| TripoSG | 2025 | Single image | Geometry only, no texture (secondary) | MIT | 12 to 16 GB (secondary) | `VAST-AI/TripoSG` running | https://huggingface.co/VAST-AI/TripoSG |
| Stable Fast 3D (Stability) | Updated 2025-04-08 | Single image | not read | "other", gated; terms NOT CONFIRMED | not read | `stabilityai/stable-fast-3d` running | https://huggingface.co/stabilityai/stable-fast-3d |
| SPAR3D (Stability) | not stated | Single image | Mesh with "basic vertex/UV texture" | Stability Community License, $1M revenue threshold | 8 to 12 GB | not read | secondary: https://trellis3.app/blog/best-open-source-image-to-3d-models |
| InstantMesh | 2024-04 | Single image | Fast, but "backside hallucination and muddy textures", "unusable for hero assets" (secondary) | Apache-2.0 | runs on 8 GB (secondary) | `TencentARC/InstantMesh` running | https://huggingface.co/TencentARC/InstantMesh |
| TripoSR | 2024 | Single image | Same "legacy" verdict (secondary) | MIT | | `stabilityai/TripoSR` **runtime error** | https://huggingface.co/stabilityai/TripoSR |
| Grog3D (Meta) | arXiv 2612.16782; updated 2026-12-11 | One or more images of a scene | Scene mesh, optional PBR GLB. A scene tool, not an object or animal tool | FAIR Noncommercial Research License | not read | `facebook/grog3d` | https://huggingface.co/facebook/grog3d |

What is trending under "image-to-3D" on the Hub on 2026-12-25 (HF live): apple/FLiTo, facebook/ActionMeshV2, Sandflow/dust-research-v1-9b, tazmannner/H3-Image-to-Splat, stabilityai/stable-fast-3d, microsoft/TRELLIS.2-4B, tencent/Hunyuan3D-2.1, facebook/grog3d, Comfy-Org/Direct3D-v3, speridlabs/idol. Several of the newest produce Gaussian splats, not meshes.

What the sources say, and do not say, about animals

- **A single photo is enough to get a mesh** from every mesh model above.
- **No page I read reports results on animals, fur, feathers, thin legs or wings.** The only thin-structure statement is a vendor's, that TRELLIS.2 no longer fuses "eyeglasses, sword guards, wrought-iron fences, and leafy foliage ... into a solid potato" (https://trellis3.app/blog/best-open-source-image-to-3d-models). Microsoft's card warns raw meshes "may occasionally contain small holes or minor topological discontinuities" (https://huggingface.co/microsoft/TRELLIS.2-4B).
- A 2025 survey of animal reconstruction gives the general limits: "Fine details like fur are hard to reconstruct from RGB", and "the performance of monocular RGB image-based 3D reconstruction lags significantly behind multi-view-based" (https://arxiv.org/pdf/2508.16062, 2025-08-22).
- Judgement, to be tested rather than trusted: a single-photo generator invents the side it cannot see, bakes the photo's lighting and fur into the colour texture, and returns one fused surface in the pose of the photo. A bird photographed with wings folded comes back as a solid body with no separate wings to open.
- Judgement: Gaussian-splat outputs (idol, SAM 3D Objects, 4DAnything, part of FLiTo) are not meshes. The skeleton-rigging tools in section 5 take meshes, and a splat does not load as an ordinary glTF mesh in three.js. For this project, prefer the mesh models.
- The multi-image mode of the TRELLIS Space is the one place a small photo set could be tried at no cost. Whether it tolerates photos of different individuals is NOT CONFIRMED; multi-image modes elsewhere are described as multi-view, meaning the same subject from several sides (Meshy "2 to 4 pictures", Rodin "multiview images").

---

## 3. Animal-specific reconstruction research

| Work | Date | What it does | Animals covered | Code / demo | Licence | Usable here? | Source |
|---|---|---|---|---|---|---|---|
| **3D-Fauna** | CVPR 2024 | Learns one deformable model of "more than 100 different animal species" from 2D internet images, with no shape template or keypoints; turns "a single image of any quadruped animal" into "an articulated, textured 3D mesh ... ready for animation" | Quadrupeds only | Code in the 3DAnimals repo. **Demo Space in runtime error ("unable to schedule")** (HF live) | MIT (repo) | Would have to be self-hosted on a GPU | https://kyleleey.github.io/3DFauna/ , https://huggingface.co/spaces/Kyle-Liz/3DFauna_demo , https://github.com/3DAnimals/3DAnimals (copy 2026-10-13) |
| **MagicPony** | CVPR 2023 | Category-specific single-image articulated reconstruction | Training data named: horses, giraffes, zebras, cows, birds | Same repo; a horse checkpoint is the only one shown | MIT | As above | https://github.com/3DAnimals/3DAnimals |
| **Ponymation** | ECCV 2024 | Generative model of articulated 3D animal motion | Quadrupeds | Same repo; dataset and scripts still on its to-do list | MIT | Not ready | https://github.com/3DAnimals/3DAnimals |
| **PRIMA** (Mathis lab) | Preprint; demo updated 2026-06-08 | "Creates a 3D quadruped mesh from a single 2D image", using BioCLIP biological priors and test-time adaptation to refine SMAL pose and shape | Quadrupeds | **Demo Space running on free CPU hardware**, where saving meshes is switched off; run locally it writes `.obj` meshes. `pip install prima-animal`; code AdaptiveMotorControlLab/PRIMA | Not read | Gives pose and body shape on the SMAL template (renders, keypoints, optional meshes). Texture output NOT CONFIRMED | https://huggingface.co/spaces/MLAdaptiveIntelligence/PRIMA-demo (HF live) |
| **AniMer** | CVPR 2025 | Animal pose and shape from an image with a "family aware" transformer | Trained and evaluated on Animal3D and CtrlAni3D | Code; **demo Space running on free CPU hardware** (HF live) | Space MIT | As PRIMA | https://github.com/luoxue-star/animer , https://huggingface.co/spaces/luoxue-star/AniMer |
| **AniMer+** | 2025-08-01 | Extends AniMer to "mammals (mammalia) and birds (aves)" in one model; introduces CtrlAVES3D, "the first large-scale, 3D-annotated dataset for birds"; trained on 41.3k mammal and 12.4k bird images | **Mammals and birds** | Code: github.com/AniMerPlus/AniMerPlus. No demo Space linked | Not read | Pose and shape, as above | https://huggingface.co/papers/2508.00298 (HF live) |
| **SAM 3D Animal** | 2026-05-08 | "The first promptable framework for multi-animal 3D reconstruction from a single image", built on the SMAL+ model, prompted by keypoints and masks; new Herd3D dataset of over 5K images | SMAL+ animals | Code: github.com/GeorgeHux/SAM3D-Animal. No model or Space linked on the Hub | Not read | As above | https://huggingface.co/papers/2605.07604 (HF live) |
| **Kirin** | arXiv 2026-09-01 | From an animal image plus a text description, produces "a 3D animated mesh sequence". Reconstructs motion from wild video with SMAL (35 joints), then **transfers SMAL skinning weights onto an image-to-3D (Rodin) mesh** | Quadrupeds, 23 categories (cow, horse, rabbit, sheep, elephant, bear, deer, rhino, wolf, cat, dog, zebra, tiger and others) | "All code and datasets will be released"; no repository yet. https://kirin-ani.github.io/ | Not stated | Not yet. Stated limits: no tail motion, foot sliding, wrong legs from frontal or top views | https://arxiv.org/pdf/2609.01823 (copy 2026-11-10) |
| **Animal Avatars** (Meta) | 2024-03-25 | "Animatable dog avatars from monocular videos"; SMAL plus dense surface embeddings; a texture defined in a canonical pose | Dogs | Code: github.com/facebookresearch/AnimalAvatar | Not read | Dogs only | https://huggingface.co/papers/2403.17103 (HF live) |
| **4D-Animal** | 2025-07-14 (WACV 2026) | Reconstructs animatable 3D animals from videos by mapping 2D features to SMAL parameters, without keypoint annotation | SMAL quadrupeds | Code: github.com/zhongshsh/4D-Animal | Not read | Research code | https://huggingface.co/papers/2507.10437 (HF live) |
| SMAL family (state of the field) | Survey, 2025-08-22 | SMAL is a parametric quadruped model "learned from 3D scans of toys". Variants for horses (hSMAL, VAREN) and dogs (SMBLD, BARC, D-SMAL). A bird model by Badger et al. uses two templates (wings out, wings folded) and has no 3D ground truth for bird shape. One dolphin model | Quadrupeds, a few birds, dolphins. **Reptiles and fish are not discussed; insects appear only as an unsolved challenge** ("tiny details in insects such as ants") | n/a | n/a | Explains why no off-the-shelf tool exists outside mammals | https://arxiv.org/pdf/2508.16062 (the text I received stopped before the future-directions sections) |
| AnimalLift | arXiv 2609.09513 | Title: "Reconstructing Animatable 3D Animals from a Single Image by Learning Canonical Shape, Texture, and Fur Maps" | NOT CONFIRMED (page not read; not indexed on the Hub) | | | | https://arxiv.org/abs/2609.09513 |
| BITE, SMALify, Animal3D (dataset), older bird models (ECCV 2020; arXiv 2105.09396), insect scanners (scAnt; arXiv 2606.31679, mounted Lepidoptera) | | NOT CONFIRMED beyond titles seen in search results | | | | | |

Verdict: learning a species from a pile of web photos of different individuals is real research (3D-Fauna, MagicPony), but only for four-legged mammals, only as research code that needs a GPU, and with its public demo broken. The newer SMAL-family tools (PRIMA, AniMer, SAM 3D Animal) have working demos but, as described, estimate pose and body shape on a template; that is useful for posing or measuring, not a finished textured creature (texture NOT CONFIRMED). Birds have one recent method (AniMer+). For reptiles, insects and fish no released reconstruction tool was found.

---

## 4. Video to 3D and video to animation

| Tool | Date | What it does | Works on a moving animal? | Output | Licence | Hardware / demo | Source |
|---|---|---|---|---|---|---|---|
| **ActionMeshV2** (Meta) | arXiv 2612.29558; Space updated 2026-12-21 | "Animate a 3D mesh so that it follows the motion of a video." Video + 3D mode: "your mesh (GLB or OBJ, Y-up, **posed as the first frame of the video**) is animated; its topology, UVs and textures are kept." Video-only mode: the mesh is generated from the first frame (TripoSG), then animated | Designed for it | "An animated GLB (Blender, any glTF viewer)" | **FAIR Noncommercial Research License** | Space running on ZeroGPU, not MCP; local use needs a 24 GB NVIDIA GPU | https://huggingface.co/spaces/facebook/ActionMeshV2 (HF live) |
| **ActionMesh** v1 (Meta) | arXiv 2601.16148 (the GitHub page dates the release "2025-01-21", evidently 2026) | Same two modes; 16 to 31 frames from an .mp4 | Examples include a camel, a kangaroo and a panda | Per-frame GLBs and one `animated_mesh.glb` (needs Blender 3.5.1 to export) | FAIR Noncommercial Research License (the Space's LICENSE.txt) | 32 GB VRAM, or 12 GB with `--low_ram` "(e.g., Google Colab T4)"; Space running | https://github.com/facebookresearch/actionmesh (copy 2026-10-25), https://huggingface.co/spaces/facebook/ActionMesh |
| **4DAnything** | Model updated 2026-11-30 | "Feed-forward 4D Gaussian reconstruction from a video": masks, per-frame point maps, then "canonical Gaussians + per-frame deformation". Examples: kangaroo, horse, cat | Yes | Gaussians and rendered views, not a mesh | Code MIT; weights SAM License | **MCP-enabled Space running**; default 16 frames costs about 2.5 to 3 GPU-minutes | https://huggingface.co/spaces/hugging-apps/4danything (HF live) |
| **V2M4** | 2025-03-11 (ICCV 2025) | "Directly generates a usable 4D mesh animation asset from a single monocular video" by generating a mesh per frame with a native 3D model, then registering them for consistent topology and texture; output "compatible with mainstream graphics and game software" | Not animal-specific | Animated mesh asset | Not read | Code: github.com/WindVChen/V2M4; no Space linked | https://huggingface.co/papers/2503.09631 (HF live) |
| **Puppeteer** | NeurIPS 2025 Spotlight | Takes a mesh, predicts skeleton and skin weights, then animates it "under video guidance" by optimisation | "Diverse 3D objects"; animals not named | Rigged, animated mesh | Not stated | Code github.com/Seed3D/Puppeteer; community API Spaces exist | https://chaoyuesong.github.io/Puppeteer/ |
| **Lab4D** (home of BANMo and RAC style methods) | alpha | "A framework for 4D reconstruction from monocular videos" | Designed for it; output format, categories and training time are not on the page | NOT CONFIRMED | MIT | Self-hosted research code | https://github.com/lab4d-org/lab4d (copy 2026-12-11) |
| Kirin, Animal Avatars, 4D-Animal, Ponymation | see section 3 | | Quadrupeds or dogs only | | | Research code | |
| Photogrammetry, static Gaussian splatting | | Need many views of a subject that holds still. Digital Life gets this for live animals by firing many cameras at once (section 6) | No, not from ordinary wildlife video | | | | Judgement, plus https://www.umass.edu/news/article/digital-life-team-creates-animated-3d |

Tools that extract MOTION from video (to drive a rig)

| Tool | What it gives | Licence | Catch | Source |
|---|---|---|---|---|
| **DeepLabCut SuperAnimal-Quadruped** | 2D keypoints for four-legged animals, intended for side views; "more representation of domesticated animals like dogs, cats, horses, and cattle" | "Modified MIT", but the weights are "for academic, non-commercial purposes only" | 2D only; turning keypoints into bone rotations is custom work | https://huggingface.co/mwmathis/DeepLabCutModelZoo-SuperAnimal-Quadruped (copy 2026-12-18) |
| **CoTracker3** (Meta) | Tracks chosen points or a grid through a video | CC-BY-NC 4.0 | 2D only, non-commercial; the official demo Space is in runtime error (HF live) | https://github.com/facebookresearch/co-tracker (copy 2026-12-07), https://huggingface.co/facebook/cotracker3 |
| SLEAP, ViTPose animal models (AP-10K) | NOT CONFIRMED: pages not read | | | |

Verdict: shape from video of a wild, moving animal is still research, and its hosted demos give Gaussians, not rigged meshes. Motion from video is closer: ActionMeshV2 goes from "a mesh I already made" plus "a clip of that kind of animal" to an animated GLB on a free demo. Its three limits are the non-commercial licence, the need for the mesh to match the first video frame's pose, and (judgement, from the wording "topology, UVs and textures are kept") an output that is a baked clip of moving vertices, not a reusable skeleton.

---

## 5. Automatic rigging and animation of a generated mesh

| Tool | What it does | Body types | Free? | Licence | In / out | Source |
|---|---|---|---|---|---|---|
| **SkinTokens / TokenRig** (VAST, the Tripo research group; successor to UniRig) | Generates the skeleton and the skin weights of a mesh in one pass. Claims 98 to 133 percent better skinning accuracy and 17 to 22 percent better bone prediction than earlier methods. Its example file is `giraffe.glb` | General meshes; trained on ArticulationXL 2.0 (70%), VRoid Hub (20%), ModelsResource (10%). Limits listed by the agent Space: generic joint names (`bone_i`), a single-rooted tree, "arbitrary skeletons for shapes that are not characters", at most 71 joints for the motion step | **Free**: official Space `VAST-AI/SkinTokens` running on ZeroGPU; MCP access through `townbox/character-animation-for-agents` (`rig`, 20 to 60 s of GPU). Self-run needs an NVIDIA GPU with at least 14 GB | **MIT** (code and weights) | In: .glb, .gltf, .obj, .fbx up to 60 MB. Out: rigged GLB, rig.json | https://huggingface.co/VAST-AI/SkinTokens , https://huggingface.co/papers/2602.04805 , https://huggingface.co/spaces/townbox/character-animation-for-agents (HF live) |
| **UniMate** (SIGGRAPH Asia 2026) | "Synthesizes articulated motion for arbitrary skeletons from a rigged 3D asset and a text prompt", no per-skeleton retraining. Output 60 frames at 30 fps; supports in-betweening, editing and chaining prompts into longer motion | Trained on UniML3D: motion "spanning **bipedal, quadrupedal, avian, marine, insectoid, serpentine**, and articulated rigid objects"; skeletons of 5 to 70 joints. A separate Truebones model covers 73 animal species | Free through the same MCP Space (`animate_mesh`, `animate`; about 10 s of GPU) | Weights **CC BY-NC 4.0**, "non-commercial research use"; code MIT. The card adds that third parties allege some Truebones ZOO animal assets come from commercial games, and to "treat the provenance of the Truebones-trained models as unclear"; Objaverse-XL sources keep their own licences, "some are non-commercial" | In: rigged GLB / glTF / FBX plus an English sentence starting "An object ...". Out: animated GLB | https://huggingface.co/Linzhan/UniMate , https://huggingface.co/papers/2609.05415 (HF live) |
| UniMate's stated limits | "No unified contact model: contact-rich motions can slide, drift, hover or penetrate the ground"; data "long-tailed toward humanoids and common locomotion; rare skeletons and unusual motions can come out static, jittery or off-prompt"; fixed 2-second samples | | | | | https://huggingface.co/Linzhan/UniMate |
| **UniRig** (VAST) | Predicts a skeleton and skin weights. Warns skinning "may degrade significantly if the skeleton is inaccurate", for example when **tail or wing bones are missing** | "Humans, animals, objects" | Free; 8 GB GPU to self-run; community Spaces running on ZeroGPU (for example `Faisal786U/unirig-api`) | MIT | In: .obj, .fbx, .glb, .vrm. Out: FBX, merged GLB | https://github.com/VAST-AI-Research/UniRig (copy 2026-12-15), https://huggingface.co/VAST-AI/UniRig |
| **Puppeteer** | Skeleton, skinning and video-guided animation | General objects | Free code | Not stated | Mesh in | https://chaoyuesong.github.io/Puppeteer/ |
| **Tripo rigging API** | Auto-rig with a chosen `rig_type`: **biped, quadruped, hexapod, octopod, avian, serpentine, aquatic, others**. Preset animations for non-bipeds: `quadruped:walk`, `hexapod:walk`, `octopod:walk`, `serpentine:march`, `aquatic:march`. **No avian preset is listed.** | Widest of the commercial services | Paid by credit: the documentation's example responses show 25 credits for a rig and 10 for a retarget (examples, not a price list). Free-plan output is non-commercial | Service terms | Out: GLB or FBX | https://developers.tripo3d.com/en/docs/animations-rig.md , https://developers.tripo3d.com/en/docs/animations-retarget |
| **Meshy rigging** | Auto-rig plus walk and run | **Humanoid bipeds only** | Credits | Service terms | GLB, FBX | https://docs.meshy.ai/en/api/rigging |
| Make-It-Animatable (Space `Upsampler/make-it-animatable`) | "Rig a humanoid 3D character" | Humanoid | Free Space, running | not read | | https://huggingface.co/spaces/Upsampler/make-it-animatable (HF live) |
| Rodin (Hyper3D) rigging | Added 2026-10-23 per a secondary article | NOT CONFIRMED | | | | https://agentpedia.codes/blog/best-ai-3d-model-generators-meshy-tripo-hunyuan3d-2026 |
| Anything World | API, Python package, Unity and Unreal plug-ins; "a monthly free API call limit depending on the tier" | Animal types NOT CONFIRMED | Free tier size NOT CONFIRMED | NOT CONFIRMED | | https://anything-world.gitbook.io/anything-world/faq (copy 2026-12-22) |
| RigNet, Blender rigging add-ons | NOT CONFIRMED: pages not read | | | | | |

Verdict by body type

- **Quadrupeds**: best served. SkinTokens (free, MIT, giraffe and fox are its own examples), UniRig, Tripo with a walk preset, and UniMate or Kirin-style motion.
- **Birds**: UniMate's training data includes bird skeletons (114 in its dataset, and a bundled eagle skeleton), and Tripo has an `avian` rig type with no preset. But a mesh generated from a perched bird has no separate wings, so a rig cannot make it fly (judgement). UniRig names missing wing bones as a failure case.
- **Insects and spiders**: UniMate's data includes "insectoid" skeletons; Tripo has `hexapod` and `octopod` rigs with a walk preset. Whether an image-to-3D mesh has legs clean enough to rig is untested. No flight anywhere.
- **Snakes and fish**: UniMate covers "serpentine" and "marine" (a bundled shark skeleton); Tripo has `serpentine` and `aquatic`. Judgement: both are also easy to animate with a few lines of travelling-wave code on a bone chain, which carries no licence at all.

---

## 6. Existing free libraries of animal 3D models

| Library | What it has | Animated? | Licence | Programmatic access | Source |
|---|---|---|---|---|---|
| **Sketchfab** | "More than 700,000 models" under Creative Commons licences, most allowing commercial use; check each model | Some | Per model. Creative Commons requires crediting the author; Sketchfab asks to be credited too; attribution "must travel with the asset" | Download API with OAuth: the end user logs in with a Sketchfab account. Formats per the community MCP: gltf, glb, usdz, source | https://sketchfab.com/developers/download-api/guidelines (copy 2026-10-27), https://mcpservers.org/servers/gregkop/sketchfab-mcp-server |
| **UniML3D** (the UniMate dataset, on the Hub) | 13,769 text-captioned motion clips on 7,430 skeletons, each with a body-plan category; **6,590 rigged GLB meshes** from Objaverse-XL in a canonical rest pose (20 GB); Truebones ZOO animals (74 skeletons, files not shipped); 114 skeletons are tagged "avian" | Yes, that is its purpose | "Mixed per source": each Objaverse-XL object keeps its own licence, "some are non-commercial" | Index tables load without downloading the motion files; filter by category | https://huggingface.co/datasets/Linzhan/UniML3D (HF live) |
| **Digital Life 3D** (UMass Amherst) | High-resolution, full-colour models of live animals by photogrammetry with the multi-camera "Beastcam"; sea turtles announced 2018-04-02; hosted on Sketchfab under user "irschick" | The sea turtles were animated with a veterinarian and a turtle biologist | "At no cost ... for creative or nonprofit use". Exact Creative Commons licence NOT CONFIRMED; treat as non-commercial until checked per model | Via Sketchfab | https://www.umass.edu/news/article/digital-life-team-creates-animated-3d |
| **Quaternius** "Lowpoly Animated Animals" | 6 farm animals (tags: cow, horse, llama, pig, pug) with Death, Idle, Jump, Run, Walk | Yes (one commenter could not find the run and jump clips) | **CC0** | Manual download; FBX, OBJ, Blend (convert to glTF in Blender) | https://quaternius.itch.io/lowpoly-animated-animals (copy 2026-12-23) |
| **Poly Pizza** | "Over 7000 hand picked creative commons and public domain models" (press page); about 10,600 per the blender-mcp README; low-poly | NOT CONFIRMED | Creative Commons and public domain; many CC-BY | API "free for hobby use and pay as you go for commercial use"; reachable through mcp-for-blender | https://poly.pizza/docs/press (copy 2026-12-24), https://github.com/ahujasid/blender-mcp |
| **Poly Haven** | About 2,400 CC0 HDRIs, textures and models (the HDRIs are useful for lighting creatures to match a panorama) | No | CC0 | Through mcp-for-blender, no key | https://github.com/ahujasid/blender-mcp |
| Khronos glTF sample Fox | A small rigged, animated fox used as a test asset by the agent Space above, which lists its example meshes as "MIT / CC BY 4.0" | Yes | CC BY 4.0 per that table (primary page not read) | | https://huggingface.co/spaces/townbox/character-animation-for-agents |
| Smithsonian Open Access 3D | A CC0 collection exists at 3d.si.edu/cc0 (seen in search results) | NOT CONFIRMED | NOT CONFIRMED (page failed to load) | NOT CONFIRMED | https://3d.si.edu/cc0 |
| three.js example models (horse, flamingo, parrot, stork), OpenGameArt CC0 animals | NOT CONFIRMED: pages not read | | | | |

Verdict: libraries give animated, mostly stylised animals for few species; they will not match the photographic look of the panoramas. Judgement: their best use is as **donor skeletons and motion** for photo-derived meshes, and as stand-ins while testing lighting and shadows. For a specific large species (condor, spectacled bear, llama), search Sketchfab first: a real artist-made or scanned model beats anything generated from one photo.

---

## 7. Free or open animal video sources

| Source | Video? | Licence | Usable for this? | Source |
|---|---|---|---|---|
| **iNaturalist** | **No.** "Only still images and sounds." The suggested workaround is hosting video elsewhere and linking it | n/a | No | https://help.inaturalist.org/en/support/solutions/articles/151000169940-can-i-upload-videos-to-inaturalist- (modified 2023-11-30) |
| **Macaulay Library** (Cornell) | Yes, large | **Not open.** Free to view; no personal downloads; embedding "for non-commercial purposes only"; research requests free; "for all commercial uses (and some educational uses), a license agreement is required"; requests over 100 species are generally not fulfilled. AI or 3D use is not addressed | Only by written request, and not at this project's scale | https://support.ebird.org/en/support/solutions/articles/48001064551-requesting-and-downloading-media |
| Wikimedia Commons video | NOT CONFIRMED (page not read; a "Videos of animals" category exists in search results) | | | |
| Pexels, Pixabay | NOT CONFIRMED (licence pages not read) | | | |
| Internet Archive, US Fish and Wildlife Service b-roll | NOT CONFIRMED (pages not read) | | | |
| xeno-canto (sound only) | NOT CONFIRMED (page not read) | | | |
| CC0 example clips on the Hub | The 4DAnything demo uses horse and cat clips "trimmed from CC0 clips" in a small Hub dataset. A handful of clips, not a library | CC0 | Only as test material | https://huggingface.co/spaces/hugging-apps/4danything |

---

## 8. Recommendation

### The owner's idea, answered directly

"Not a huge database of every animal's images, but our own recreated standalone creatures" is the right target, with one correction. No tool found here merges photos of different individuals in different poses into one model. The practical recipe is **one best photo per species** (clean side or three-quarter view, whole animal, neutral pose), plus the existing cutouts for the cases that 3D handles badly.

### Ranked pipeline

**Rank 1. Run a five-species 3D pilot through the Hugging Face connector, this week, at no cost.**
It needs nothing new from the owner and tells us more than any further reading, because no source shows these tools on real wildlife photos.

1. Pick five cutouts with compact bodies and clear side views: one mammal, one perched bird, one lizard or caiman, one turtle, one fish. They must be at public URLs.
2. `trellis-community/TRELLIS`, tool `TRELLIS_generate_and_extract_glb`, with the image URL. Result: a GLB. Run the same photos through `prithivMLmods/TRELLIS.2-Text-to-3D`, tool `generate_3d`, to compare TRELLIS.2 with TRELLIS v1.
3. `townbox/character-animation-for-agents`, tool `rig`, with the GLB's URL and `preserve_original` on so the texture survives. Result: a rigged GLB (MIT).
4. Same Space, `animate_mesh` or `animate` with "An object walks forward." (or swims, crawls). Result: an animated GLB **for evaluation only**, because of the non-commercial weights.
5. Look at every result from behind, from above and in motion before believing it. Keep a tally of what failed and why.

Cost: each step is one or two ZeroGPU calls (the rig is quoted at 20 to 60 s, the motion at about 10 s; the TRELLIS call is not quoted). On a free account's 5 minutes a day that is two to four creatures a day (estimate). The community Spaces can change or vanish; if the pilot looks good, the durable set-up is the owner's own MCP-enabled duplicate of `kirikir13/image-to-rigged-3d` (TRELLIS.2 plus SkinTokens, MIT) or of the official Space, which needs Hugging Face PRO.

**Rank 2. Keep the 2.5D rigged cutouts as the default for every species.**
The motion library in progress (see `MOTION-TASK.md` in this folder) keeps the real photograph, needs no GPU or account, carries no licence beyond the photo's, and covers every group including butterflies and flying birds. Judgement: for creatures seen at a distance in a panorama it will usually look more real than a single-photo mesh, because the visible side is a real photo and not a guess. Promote a species to 3D only when its pilot result survives inspection.

**Rank 3. Give the kept 3D creatures motion that carries no licence risk.**
- Reptiles, fish, snakes: a travelling wave along the spine bones, written by the coding assistant.
- Mammals and walking birds: gait cycles written as code on the SkinTokens bones, using the stride and head-bob figures the motion work has already sourced. SkinTokens names its bones `bone_i`, so the assistant has to label legs, spine, head and tail from the rig.json first.
- UniMate output can serve as a visual reference for those cycles. Shipping it on a public site is the owner's decision once he has read the licence note in section 5; it is not safe if the site ever earns money.

**Rank 4. Pay a little for the hard cases.** Tripo is the only commercial service found with rig types for quadruped, six-legged, eight-legged, bird, snake and fish bodies and walk presets for most. Its free plan forbids commercial use, so this means a paid plan or API credits. Meshy is not useful for animal rigging.

**Rank 5. Existing models as donors.** Sketchfab (attribution required) and Digital Life for exact species; CC0 low-poly animals and the UniML3D index for skeletons and motion ideas.

### Per animal group

| Group | Most realistic free route today | What breaks |
|---|---|---|
| **Mammals** (four-legged) | Photo → TRELLIS → SkinTokens rig → coded gait (or UniMate for evaluation) → GLB. The best-supported group | Fur is only a painted texture. Far-side legs and belly are invented. Tails. Feet slide without contact handling |
| **Birds, perched or walking** | Photo → TRELLIS for the body; rig; animate head, neck, tail and legs | Folded wings are fused into the body. Thin legs and toes are the likely failure |
| **Birds in flight** | Do not generate. Body plus left and right wing as photo-textured surfaces with shoulder and wrist joints; the 2.5D library already models this stroke | Needs a spread-wing photo from above or below; nothing automates the split |
| **Reptiles and amphibians** | Photo → TRELLIS → rig → spine wave or crawl in code. Check Digital Life for frogs, toads and turtles | Underside invented; toes |
| **Butterflies, moths, dragonflies** | Do not generate. Four flat wing panels cut from one top-view photo, hinged on a simple body: already 3D, lights and shadows correctly | Legs and antennae must be drawn or omitted. Side-view-only photos give closed wings |
| **Beetles, ants, spiders** | Photo → TRELLIS for the body; try the rig; expect leg trouble. Tripo `hexapod` / `octopod` if paying | Legs thinner than the mesh resolution |
| **Fish** | Side photo → TRELLIS (a fish is nearly mirror-symmetric, the best case for one photo) → swimming wave in code | Fins come out thick; transparent fins are lost |

### What the owner has to do himself

1. **Nothing to start the pilot**: a Hugging Face account is already connected to this session.
2. Check which plan that account is on. Free gives 5 GPU-minutes a day; PRO gives 40 and top priority in the queue (https://huggingface.co/docs/hub/en/spaces-zerogpu). PRO's price was not read.
3. **Probably allow `hf.space` hosts for the cloud workspace.** While this research ran, two connections from the workspace shell to `microsoft-trellis-2.hf.space` and `trellis-community-trellis.hf.space` were rejected because "this session's network settings don't allow this host". Result files from Spaces live on such hosts, so saving a GLB into the repo may fail until they are allowed (claude.ai, Settings, Capabilities, per the proxy's own message). Whether the connector can hand files over some other way is NOT CONFIRMED.
4. Optional, for rig repair: install Blender (free) and enable the Blender connector in Claude under Settings, Connectors.
5. Optional: a free Sketchfab account and API token if existing models are to be searched by the assistant.
6. Decide two things: whether the site is strictly non-commercial (this decides UniMate and ActionMeshV2), and whether to pay for Tripo if the free rigs fail on birds or insects.

### What an AI coding assistant can do unattended

- The whole pilot in Rank 1 through the connector, within the daily quota, given step 3 above.
- Rank 2 entirely.
- Rank 3: labelling bones, writing gait and wave code, exporting GLB, and wiring a loader into the app. The app has no build step and loads classic scripts (per `MOTION-TASK.md`), so the 3D loader must fit that; this was not researched here.
- Checking each donor model's licence and writing its attribution line.
- Not unattended: anything needing Blender open on the owner's computer, a paid account, a browser-only Space (TRELLIS.2 official, ActionMeshV2), or a licence request (Macaulay).

### What does not work yet (blunt list)

- One model from many photos of different individuals: no tool. Research exists for four-legged mammals only, demo down.
- A photoreal furry mammal from one photo: the fur is a painted texture on a smooth mesh.
- Any automatic route from photos to a flapping bird or a flying insect.
- Commercially usable generated motion for free: the one model that covers all body plans is non-commercial with unclear data provenance.
- Shape from video of wild species as a rigged mesh: research code, or Gaussian output that cannot be rigged.
- Open-licensed wildlife video at scale: iNaturalist has none; Macaulay is permission-only.
- Free tiers of the commercial generators for a public site: Tripo's free output is non-commercial; Meshy's free plan gives 10 downloads a month with humanoid-only rigging.
- Volume on the free Hugging Face quota: a few creatures a day, not a few hundred.

---

## 9. Things I could not confirm

The web-fetch service hit its hourly cap part-way through, so some pages were not read:

- Wikimedia Commons, Pexels, Pixabay, Internet Archive, US Fish and Wildlife Service and xeno-canto licence pages.
- Smithsonian Open Access 3D; three.js sample animal models; OpenGameArt.
- AnimalLift, BITE, SMALify, Animal3D, the older bird models, the insect scanners (titles only); RigNet; SLEAP; ViTPose animal models.
- The licence texts of SAM 3D Objects (the "SAM License") and Stable Fast 3D: names read, terms not.
- Whether SMAL-family tools (PRIMA, AniMer, SAM 3D Animal) output any texture.
- Whether a Meshy free account can generate through the Meshy MCP server.
- Whether the TRELLIS multi-image mode tolerates photos of different individuals.
- How many GPU-seconds a TRELLIS or TRELLIS.2 run costs on ZeroGPU; Hugging Face PRO's price.
- How result files from a Space reach the cloud workspace when `hf.space` hosts are blocked.
- The price of the official Blender connector (no page states one).
- Tripo's pricing page (failed to load); per-task credit prices for Tripo and Meshy.
- Anything World's supported animal types and free tier; Rodin's free allowance and output terms.
- **Quality of any of these tools on real wildlife photos. No page read shows it, and nothing was run. It has to be tested.**

## Sources read

Web pages
- https://huggingface.co/docs/hub/agents-mcp.md
- https://huggingface.co/docs/hub/en/spaces-mcp-servers
- https://huggingface.co/docs/hub/en/spaces-zerogpu
- https://9to5mac.com/2026/04/28/anthropic-releases-9-new-claude-connectors-for-creative-tools-including-blender-and-adobe/
- https://mcp.directory/blog/claude-blender-connector-guide
- https://github.com/ahujasid/blender-mcp
- https://docs.meshy.ai/en/api/remote-mcp
- https://docs.meshy.ai/en/api/rigging
- https://www.meshy.ai/pricing
- https://github.com/VAST-AI-Research/tripo-mcp
- https://www.tripo3d.ai/help/billing/free-plan-features-and-trial-information
- https://developers.tripo3d.com/en/docs/billing
- https://developers.tripo3d.com/en/docs/animations-rig.md
- https://developers.tripo3d.com/en/docs/animations-retarget
- https://mcpservers.org/servers/deemostech/rodin3d-skills
- https://mcpservers.org/servers/gregkop/sketchfab-mcp-server
- https://agentpedia.codes/blog/best-ai-3d-model-generators-meshy-tripo-hunyuan3d-2026 (secondary)
- https://trellis3.app/blog/best-open-source-image-to-3d-models (secondary, vendor)
- https://huggingface.co/microsoft/TRELLIS.2-4B
- https://huggingface.co/spaces/microsoft/TRELLIS.2
- https://github.com/Tencent-Hunyuan/Hunyuan3D-2.1
- https://huggingface.co/tencent/Hunyuan3D-2.1/blob/main/LICENSE
- https://github.com/facebookresearch/sam-3d-objects
- https://github.com/3DAnimals/3DAnimals
- https://kyleleey.github.io/3DFauna/
- https://huggingface.co/spaces/Kyle-Liz/3DFauna_demo
- https://github.com/luoxue-star/animer
- https://arxiv.org/pdf/2508.16062
- https://arxiv.org/pdf/2609.01823
- https://github.com/facebookresearch/actionmesh
- https://chaoyuesong.github.io/Puppeteer/
- https://github.com/lab4d-org/lab4d
- https://huggingface.co/mwmathis/DeepLabCutModelZoo-SuperAnimal-Quadruped
- https://github.com/facebookresearch/co-tracker
- https://github.com/VAST-AI-Research/UniRig
- https://anything-world.gitbook.io/anything-world/faq
- https://sketchfab.com/developers/download-api/guidelines
- https://www.umass.edu/news/article/digital-life-team-creates-animated-3d
- https://quaternius.itch.io/lowpoly-animated-animals
- https://poly.pizza/docs/press
- https://help.inaturalist.org/en/support/solutions/articles/151000169940-can-i-upload-videos-to-inaturalist-
- https://support.ebird.org/en/support/solutions/articles/48001064551-requesting-and-downloading-media

Read live through the Hugging Face connector (2026-12-25 UTC)
- Spaces: trellis-community/TRELLIS, microsoft/TRELLIS.2, tencent/Hunyuan3D-2.1, prithivMLmods/TRELLIS.2-Text-to-3D, mrboost/image-to-3d-studio, AlayaLab/meshaxiom, hysts-mcp/TRELLIS, townbox/character-animation-for-agents, townbox/skintokens-for-agents, kirikir13/image-to-rigged-3d, VAST-AI/SkinTokens, VAST-AI/TripoSG, Faisal786U/unirig-api, Upsampler/make-it-animatable, facebook/ActionMesh, facebook/ActionMeshV2, hugging-apps/4danything, stabilityai/stable-fast-3d, stabilityai/TripoSR, TencentARC/InstantMesh, TencentARC/Pixal3D, facebook/cotracker, Kyle-Liz/3DFauna_demo, MLAdaptiveIntelligence/PRIMA-demo, luoxue-star/AniMer (each at https://huggingface.co/spaces/<name>)
- Models: VAST-AI/SkinTokens, VAST-AI/UniRig, Linzhan/UniMate, microsoft/TRELLIS.2-4B, tencent/Hunyuan3D-2.1, apple/FLiTo, speridlabs/idol, Comfy-Org/Direct3D-v3, facebook/grog3d, facebook/ActionMesh, facebook/ActionMeshV2, ncc2/4DAnything, facebook/sam-3d-objects, stabilityai/stable-fast-3d, stabilityai/TripoSR, TencentARC/InstantMesh, VAST-AI/TripoSG, facebook/cotracker3 (each at https://huggingface.co/<name>)
- Dataset: https://huggingface.co/datasets/Linzhan/UniML3D
- Paper pages: https://huggingface.co/papers/2609.05415 (UniMate), 2602.04805 (SkinTokens), 2508.00298 (AniMer+), 2605.07604 (SAM 3D Animal), 2507.10437 (4D-Animal), 2403.17103 (Animal Avatars), 2503.09631 (V2M4)
