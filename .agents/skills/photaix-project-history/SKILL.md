---
name: photaix-project-history
description: Preserve PhotoAIX photos, masks, project versions, batches and character assets. Use for lost edits after refresh, incorrect downloads, undo/redo, recovery after failure or character-media organization.
---

# Preserve work across edits and restarts

1. Model an immutable original asset plus versioned edits containing source/output IDs, parameters, mask, tool and optional model/workflow revision. Keep draft preview state separate from committed history.
2. Decode and validate a candidate before atomically committing its version. Keep the last valid version when a job fails. Use request/version IDs so stale responses cannot overwrite newer edits.
3. Keep delete-asset, remove-object and clear-selection as different actions. Undo/redo operates on committed versions and explicit stroke history.
4. Use SQLite metadata + filesystem blobs for local Python, or IndexedDB blobs for browser-only mode. Do not put full image strings into localStorage. Surface quota, write and migration errors.
5. Persist each completed batch item and its error/status independently. Support cancel-after-current and retry-failed without losing successes. Report interrupted jobs honestly after restart.
6. Store assets under stable IDs, not expiring object URLs. Revoke temporary URLs only after consumers are done. Export processed output and parameters with deterministic collision-safe names.
7. Keep characters, approved references, prompts, ideas and output versions separate by character ID. Support at least six profiles without inventing their identities.
8. Implement a versioned backup manifest plus media, hash/dimension checks and restore validation. Resolve missing assets explicitly.
9. Keep private data and models out of Git. Export only approved content for a social handoff; saving an image must not publish it.

Verify: edit -> save -> refresh -> reopen -> compare/download; undo/redo after chained edits; failed job; duplicate click; expired blob URL; mixed batch; quota failure; backup restore into an empty workspace. Do not claim account/cloud persistence for browser-local storage.
