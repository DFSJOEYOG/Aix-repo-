# AIX virtual creator studio — second workstream

## Business objective

Create and operate an original virtual influencer with a consistent appearance, repeatable visual quality, and a sustainable content-production process. Monetization paths under consideration are brand campaigns, affiliate/product sales, and subscriptions. Specific revenue claims about other creators are unverified and are not forecasts for this project.

This is the creator-business workstream alongside the full modular editor described in `PRODUCT_ROADMAP.md`. Start this workstream with private production for one persona while preserving the general editor and its future commercial use. The final character's name, appearance, personality and niche will be chosen after the production pipeline works. Use a clearly labeled temporary original adult test character for technical evaluation.

## Build priorities

1. **Identity consistency:** reuse an approved reference set so face, body proportions and distinctive details persist across scenes, poses, lighting and clothing changes. Record seeds for reproducibility; do not treat a fixed seed as an identity-control method.
2. **Repeatable production:** reusable generation recipes, batches, saved inputs and parameters, recoverable jobs, reference versions and selected results.
3. **Precise editing:** hair color, expressions, background/object edits, pose/proportion changes and enhancement, while preserving unrelated parts of the image.
4. **Content delivery:** contact sheets for selecting results; high-resolution masters; exports for portrait posts and vertical video; captions and asset metadata for later social workflows.
5. **Distribution and measurement:** export approved content bundles to the social team, track source assets and versions, then connect publishing and performance data in a separate milestone.

The shared first milestone remains one real edited photo returned through the AIX UI. The creator workstream then demonstrates a consistent test character across the benchmark below. The editor workstream continues the requested general tools and future product readiness in parallel; this benchmark does not replace those requirements.

## Technical ownership

- Codex/Astra: architecture, task coordination via GitHub handoffs, editor/API, persona/reference storage design, batch jobs, comparison/review UI, exports and integration tests.
- Claude: Kaggle runtime, model/workflow evaluation, GPU measurements, reproducible setup and actual image-output evidence.
- Grok automation agents: later bounded implementation tasks with explicit files and acceptance criteria, assigned after the runtime contract is stable.
- Grok social / Meta-side workflow: later platform-specific content adaptation and publishing integrations. Account access and callable integrations have not been established by this plan.
- Joe: chooses the creative direction, reviews visual output, and tests the actual user flow.

Continue using `codex/runtime-connection` and `claude/kaggle-worker`; file ownership in `HANDOFF_CLAUDE_RUNTIME.md` still applies.

## Model selection and references

Evaluate models on observed identity retention, edit accuracy, artifacts, runtime fit, latency and usable-output rate. HiDream E1.1 remains a sample workflow, not a mandated winner. Qwen-Image-Edit-2511 is a candidate because its official model card describes improved character consistency and demonstrates multiple image references. Those are publisher claims to test, not evidence that it works on the assigned Kaggle GPU.

Primary source: https://huggingface.co/Qwen/Qwen-Image-Edit-2511

Record exact model, encoder, adapter and quantization identifiers, revisions and their license sources. Do not assume that a repository's code license covers every weight loaded by its workflow.

Current application contract accepts **one input image**, a prompt and seed. Multiple reference images, persona records, LoRA selection and generation recipes are **planned, not implemented**. Claude should report the tested graph's input nodes and required parameters; Codex owns backward-compatible API extensions. Do not add a parallel app API in the Kaggle notebook.

## Small identity benchmark

After a successful end-to-end photo edit, use one approved temporary reference set for eight test cases. Start each case from the reference set, avoiding compounded edits from earlier generated outputs.

| Case | Requested change | Preserve |
| --- | --- | --- |
| 1 | Outdoor background | Identity, clothes, pose |
| 2 | Casual jacket/outfit | Face, hair, body proportions |
| 3 | Seated pose | Identity, outfit, scene |
| 4 | Natural smiling expression | Identity, hair, scene |
| 5 | Warm evening lighting | Identity, outfit, composition |
| 6 | Three-quarter camera angle | Identity and distinctive details |
| 7 | Red hair | Face, expression, clothing, scene |
| 8 | Remove a phone from a suitable prepared test photo | Identity, hand plausibility, surrounding scene |

Return the source references, outputs, contact sheet and a run manifest. Include failed/rejected images and retries rather than only the best samples. Review each for recognizable identity, correct requested change, unintended changes, hands/face artifacts and export integrity. Joe's visual acceptance is required before treating the result as usable content. First run one feasible model; compare another only to address a demonstrated quality or runtime problem.

The manifest should record model/version, workflow/config hash, prompt, seed, reference hashes, input/output dimensions, GPU/VRAM, generation time, number of attempts and review notes. A proposed generation recipe is not a guaranteed deterministic result across different hardware/library versions.

## Decisions still needed from Joe

- Launch with photos first, or require short video/Reels at launch?
- First income priority: brand deals, affiliate/product sales, or subscriptions?
- Monthly tooling/runtime budget ceiling?

Until answered: start the creator workstream with one private persona and a still-image benchmark, continue the broader modular-editor roadmap, and use the current Kaggle plan without buying additional services.
