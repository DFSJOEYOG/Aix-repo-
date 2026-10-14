# PhotoAIX project skills

Use these task-specific instructions in Genspark or Codex. They are portable Markdown workflows; no claim is made that Genspark automatically discovers or installs this skill format. If it does not, read the SKILL.md files explicitly and follow the relevant procedure.

| Task | Skill | Repository path |
|---|---|---|
| Reproduce the actual failure | photaix-debug-editor | .agents/skills/photaix-debug-editor/SKILL.md |
| Repair removal and hair brushes | photaix-brush-masks | .agents/skills/photaix-brush-masks/SKILL.md |
| Enhance, upscale and export | photaix-enhance-export | .agents/skills/photaix-enhance-export/SKILL.md |
| Connect free models | photaix-model-worker | .agents/skills/photaix-model-worker/SKILL.md |
| Persist versions and character assets | photaix-project-history | .agents/skills/photaix-project-history/SKILL.md |
| Verify the actual user flow | photaix-browser-qa | .agents/skills/photaix-browser-qa/SKILL.md |

Suggested sequence: debug the observed symptom; load the relevant implementation skill; apply project-history rules to mutations; finish with browser QA. Load model-worker only when the task actually needs inference.

The six SKILL.md files have format validation. They do not themselves install weights, connect a worker, fix source code or prove the app works. Any OpenAI UI metadata in agents/openai.yaml is optional for consumers outside Codex.
