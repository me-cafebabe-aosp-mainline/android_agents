# AI agent resources for working in an AOSP source tree

## Snippet for repo manifest

```
<project path="agents" name="android_agents" remote="..." revision="master">
  <linkfile src="AGENTS.md" dest="AGENTS.md" />
  <linkfile src="AGENTS.md" dest="CLAUDE.md" />
  <linkfile src="AGENTS.md" dest="GEMINI.md" />

  <linkfile src="skills" dest=".agents/skills" />
  <linkfile src="skills" dest=".claude/skills" />
  <linkfile src="skills" dest=".github/skills" />
</project>
```
