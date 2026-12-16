# AI agent resources for working in an AOSP source tree

## Recommended AI agent setup

- Disable crawling on files, which causes unnecessary extremely high disk I/O. For example, OpenCode's `watcher`.
- Disable global or workspace wide memory that's shared across different sessions. Most of these aren't useful in each session, and might be misleading in some cases.
- List `AGENTS.md` as agent instructions if it loads none by default, or symlink `AGENTS.md` to the name it reads.
- Select 0.5M ~ 1M context window. Usually, nearly 200K of tokens is used after finishing source code investigation and starting to do actual work.

## Snippet for repo manifest

Use that repo manifest snippet for syncing this repository:

```xml
  <remote name="Mainline"
          fetch="https://github.com/me-cafebabe-aosp-mainline" />

  <project path="agents" name="android_agents" remote="Mainline" revision="master" >
    <linkfile src="AGENTS.md" dest="AGENTS.md" />
    <linkfile src="AGENTS.md" dest="CLAUDE.md" />
    <linkfile src="AGENTS.md" dest="GEMINI.md" />

    <linkfile src="skills" dest=".agents/skills" />
    <linkfile src="skills" dest=".claude/skills" />
  </project>
```
