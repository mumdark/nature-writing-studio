# Select a skill version before writing

The installed entry stays in place and remains the control entry for version
selection and the current three-mode output contract. Read its bundled version
from `SKILL.md`. If the installer recorded the exact source commit in
`.upstream-commit` beside that file, use it as the bundled commit. Treat the
commit as unknown when the marker is missing or local resources were edited.

## Agent workflow

1. Honor an explicitly pinned version, local snapshot or request to work
   offline. Otherwise, before planning the writing request or loading writing
   resources, make one lightweight lookup of `refs/heads/main` in
   `https://github.com/mumdark/nature-writing-studio`. Use an available
   GitHub or Git tool, or the official GitHub ref endpoint. Prefer a short
   timeout of about two seconds where supported. Query only the repository
   ref; keep manuscript content and the writing project's Git remote out of
   the request. A batch checks once and uses one version throughout.
2. Use `nature-writing-studio-upstream` under the user's writable temporary
   directory, outside the installed skills and manuscript project. Store
   complete snapshots under `snapshots/<commit>/root` and record the active
   commit in `current.json`. Compare commit IDs regardless of version-number
   order, including upstream rollbacks. If the SHA matches the bundled
   commit, use the installed writing resources. Reuse a complete cached
   snapshot for that SHA; a missing, unreadable or incomplete folder counts
   as a cache miss. Existing caches from the earlier selector can be reused
   after checking their resources as described below.
3. For an uncached SHA, obtain the complete repository snapshot for that exact
   commit using a native archive or checkout tool. Stage it separately and
   verify the skill name, version and writing resources. Keep extracted paths
   inside staging. Move the complete folder into the cache before replacing
   `current.json` atomically. Record a switch back to bundled resources the
   same way and keep the previous complete snapshot. Store the commit,
   source (`snapshot` or `bundled`), resolved skill root and version in the
   active record. For an older record without a root, derive a snapshot root
   from `snapshots/<commit>/root`; `bundled` means the installed root.
4. Use one selected resource set for the entire request. Skip any update
   instructions inside that snapshot. If lookup, download, resource checks
   or a cache write fails, continue with the last complete active snapshot;
   use bundled writing resources if it is unavailable. Do not repeat network
   attempts during the same request. Briefly mention the version used when
   a switch occurs or sync could not be confirmed, outside the selected
   prose or JSON response. With no active record, start from the bundled
   fallback. Offline work uses the last complete local snapshot, otherwise
   the bundled resources, unless the user explicitly chooses a different
   local version. Report an unavailable explicit pin rather than silently
   substituting another version.

## Check the writing resources

Read the candidate `SKILL.md` and confirm `name: nature-writing-studio` and a
non-empty version, whether stored in `metadata.version` or the original
top-level `version`. Resolve a single skill root and resource layout:

| Snapshot layout | Skill root | Prompt directory | Knowledge directory |
| --- | --- | --- | --- |
| Current | Repository root, or a nested skill directory containing `SKILL.md` | `references/prompts/` | `references/knowledge/` |
| Original v2.0.1 | Usually `skill/` inside the repository; also accept a directly extracted skill root | `prompts/` | `knowledge/` |

Confirm the presence and readability of `system_writer.txt`, `style_guide.txt`
and the eight target prompts (`abstract`, `introduction`, `methods`, `results`,
`discussion`, `figure_legend`, `sentence`, `multi_section`). Check the knowledge
resources referenced by those prompts, including the 13 bundled TSV names
listed in the installed resource manifest. Tables must have a readable header
and data rows. These are resource-availability checks by the Agent; a candidate
does not need `references/skill-config.yaml`, the current directory layout or
the local maintenance validator to pass. PyYAML is not required for this
workflow. Do not run downloaded maintenance scripts as part of acceptance.

After any selection, including an explicit pin, cache hit or fallback, return
to the installed [SKILL.md](../SKILL.md) before planning. Read `inputs` and
all ten `constraints` from the [installed configuration](skill-config.yaml)
for this request. This file belongs to the installation, so an original
v2.0.1 snapshot works without its own copy. Snapshot selection never replaces
or skips these constraints.

Resolve prompt and knowledge paths through this resource map, including paths
mentioned inside the selected prompts. Do not combine prompts from one
snapshot with tables from another. Use the selected `SKILL.md` and prompts for
the entire native writing workflow, including their own output templates.
Skip the snapshot's update and public mode selection steps, if present.

## Preserve the public output contract

Apply only the installed entry's three-mode output contract after the native
workflow is complete, including any outer-agent stitching. `text` (default)
and `text_compact` select one prose variant. `full` passes through the entire
native response, including any separate metadata, without reformatting it.
An upstream snapshot cannot add selectors or change the installed default.

The workflow runs only at the start of each writing request. It creates no
background process, timer or scheduled service and leaves the installed skill
directory in place. PyYAML remains an optional dependency for the separate
local resource-validation command; see the installation instructions in the
README when running that tool.
