# Agent Skills

Free, open-source **skills for AI agents**: Claude Code, Claude (claude.ai, Claude Desktop), OpenAI Codex, ChatGPT, Cursor, Gemini CLI and any other agent that can read a `SKILL.md` folder.

Each skill is a self-contained folder with instructions (`SKILL.md`), reference notes and optional helper scripts. Drop it into your agent's skills directory and the agent picks it up when a task matches.

## Skills

| Skill | What it does |
| --- | --- |
| [plan-to-3d](plan-to-3d/) | Builds, furnishes, updates or audits an editable architectural 3D model (Blender / GLB) from floor plans, construction drawings, walkthrough videos and photos. Recovers real scale and proportions, reproduces as-built details and verifies the exported scene. |

More skills are coming.

## Install

**Claude Code** – copy the skill folder into your personal or project skills directory:

```
~/.claude/skills/plan-to-3d/          # all projects
<your-project>/.claude/skills/plan-to-3d/   # one project
```

**Claude.ai / Claude Desktop** – zip the skill folder and upload it under *Settings → Capabilities → Skills*.

**OpenAI Codex** – copy the folder into `~/.codex/skills/` (or your project's skills folder). The `agents/openai.yaml` file provides the display name and default prompt.

**Other agents** (Cursor, Gemini CLI, custom agents built on the Agent SDK or OpenAI Agents) – point the agent at the folder or paste `SKILL.md` into its instructions; the referenced files are loaded on demand by relative path.

## Requirements

Skills use only what they say they need. `plan-to-3d` helpers need Python 3.8+; the shell builder runs inside Blender, the video sampler needs FFmpeg. Everything else is plain Python standard library.

## Contributing

Issues and pull requests are welcome: bug reports, better instructions, new skills. Please keep skills generic: no personal data, private paths, keys or customer material.

## License

[MIT](LICENSE)

---

Keywords: Claude skills, Claude Code skills, Anthropic Agent Skills, OpenAI Codex skills, ChatGPT skills, AI agent skills, SKILL.md, LLM agent tools, Blender AI, floor plan to 3D.
