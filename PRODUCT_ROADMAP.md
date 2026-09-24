# AIX: two connected projects

## 1. Modular photo/video editor

Build the strongest practical editor we can test and maintain. It must work as a complete studio and as smaller purpose-built sites assembled from selected tools. The editor remains its own product with future commercial distribution; it is not limited to producing one virtual character.

Requested capability roadmap:

- Single and bulk enhancement: HD/4K exports, adjustable sharpening, and separately identified model-based restoration/upscaling.
- Image generation and reference-based editing.
- Masked editing/inpainting, background object removal, hair color changes, background removal/replacement, expressions, and controlled proportion/refinement tools.
- Comparison, undo/version history, repeatable settings, downloads and batch processing.
- Phone-friendly controls and private access; later commercial deployment requirements when a live model workflow has been proven.
- Video creation and enhancement through separately validated workers and workflows.

Not every item above is implemented. CPU resizing/sharpening and manual adjustments exist. Model adapters and protocol tests exist. Real GPU model quality, new identity/reference features, full inpainting, model-based restoration and video still require implementation and/or real execution evidence.

## 2. Virtual-influencer production business

Use the editor to create and operate an original virtual creator with consistent identity, a content pipeline, and later social/monetization workflows. Persona/reference sets, identity benchmarks, reusable shoot recipes and content exports extend the editor. The final persona is chosen later.

See `CREATOR_STUDIO_BRIEF.md` for the creator-specific requirements. This workstream adds requirements; it does not replace or narrow the general editor.

## Shared foundation and near-term order

1. Complete one real editor-to-worker round trip with a visually reviewed model output.
2. Make the requested photo tools reliable individually, tracking each tool's actual implementation and test status.
3. Add the creator-specific reference/identity workflow alongside those tools.
4. Extend batch production, export/review and phone usability.
5. Add video and commercial operations as separate, tested capabilities.

GPU/model decisions should support both workstreams. Do not let a provider-specific API or one influencer model become a mandatory dependency for every tool.

## Tool and model upgrades

Maintain an upgrade backlog and a replaceable worker/workflow interface. New models/tools should be integrated through versioned configurations or adapters with documented inputs, outputs and resource requirements.

For each proposed upgrade:

1. Record its exact model/tool version, source, weights/adapter license information, hardware requirements and intended improvement.
2. Implement on a separate branch, preserving the current working version/configuration.
3. Run relevant API/interaction tests and the real image/video test set for that tool. Record failures, quality changes, latency, memory and usable-output rate.
4. Promote a demonstrated improvement, update tool status and keep a rollback path.

Track candidate, integrated, runtime-tested and user-accepted states separately. A release date or passing fake-server test is not proof that a tool improves the product. Updates are part of ongoing repository work; no scheduled background monitoring or automatic model replacement has been configured.

## Coordination

Codex/Astra owns architecture, editor/API, modular tool contracts, integration review and this roadmap. Claude owns Kaggle/model execution under the runtime handoff. Additional agents get bounded tasks with explicit files and acceptance criteria. Social/media workflows follow their own interfaces and access setup. See `HANDOFF_CLAUDE_RUNTIME.md`.
