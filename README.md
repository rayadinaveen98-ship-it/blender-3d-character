# Blender 3D Character — production bootstrap

Current stage: **G0 — environment verification**. Elio is a proposed character, not an approved design. No character has been modeled.

## Windows entry point

From the repository root:

```powershell
.\build.ps1
```

If Blender is not discovered, pass the real executable using `-BlenderPath`. Blender 4.5 LTS is preferred. The test accepts Blender 4.5 or newer but does not certify later versions for production. No downloads, paid services or third-party addons are needed. G0 produces a diagnostic scene (not character art), PNG, JSON and log in a unique local output folder.

## Desktop agent

Read AGENTS.md, DESKTOP_HANDOFF.md, docs/PRODUCTION_PLAN.md and config/project.json. Run G0, inspect the evidence and stop for owner approval. No full character build is implemented yet.

## Project policy

Keep versioned scripts, decisions, approved references, asset provenance and validation summaries here. Local build outputs are ignored; large binary storage requires explicit approval. Do not replace approved models without preserving their preceding version. This repository is public: do not commit personal files, secrets or unlicensed assets.
