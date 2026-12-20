# `/living-docs update`: bring the docs in line with a change

Goal: every page that follows the changed code says what the code now does,
in the same change, and the author gets a ready-to-paste `## Documentation`
section.

## 1. Find the change

| Argument      | Range                                                                            |
| ------------- | -------------------------------------------------------------------------------- |
| none          | Committed and uncommitted changes since the merge-base with the base branch (the branch the current one was created from, usually `develop` or `main`) |
| `<ref>`       | Changes since that commit, tag or branch                                         |
| `<path>`      | Only files under that path, same default range                                   |

List the changed files and read the diff, not only the file names.

## 2. Find the pages

- Read the code-to-doc map from `docs/docs-guide.md` (or the file it points
  to). For each changed file, collect every row whose glob matches.
- A changed file that no row matches: decide whether it has a documentation
  impact (see below). If it does, propose a new map row. If no page covers it
  yet, say which template page is missing; do not create it silently.
- Check the structural triggers even if the map matched nothing: a new
  package, upstream system, public contract, auth mechanism or cross-cutting
  convention needs `architecture/` changes and probably an ADR.

### No documentation impact

Only these: refactors with no behaviour, contract or configuration change;
test-only changes; internal renames not visible in names, schemas, events,
settings or docs; dependency bumps with no configuration or behaviour change;
formatting and comments. Anything visible to a consumer, a model, an operator,
a reviewer of the architecture or a developer setting up the repository has
an impact.

## 3. Update

- Edit only what the change makes untrue or incomplete. Keep the page's
  existing structure and voice.
- Follow `rules/writing.md`. Cite the source file for new facts.
- Regenerate generated pages with their command (listed in `docs-guide.md`);
  never edit them by hand.
- A new gap or risk found: a row in `risks.md`.
- A breaking change to a public contract: a `**Breaking**` line under
  `[Unreleased]` in `CHANGELOG.md`, and `reference/compatibility.md` if the
  rules themselves changed.
- Any notable user-facing change: a line under `[Unreleased]`.
- A new page (only if the user agreed): `docs/index.md`, the docs site
  navigation and the map.
- A resolved `TO CONFIRM` (the change answers it): replace the marker with the
  fact.

## 4. Verify

- Links: build the docs site or run its link check if there is one.
- Generated pages: their drift check passes.
- The project's formatter on the edited files.

## 5. Report

End with the section the author pastes into the pull request:

```markdown
## Documentation

Updated: `docs/<page>.md` (<what changed>), `CHANGELOG.md`.
```

or

```markdown
## Documentation

No documentation impact: <reason from the list above>.
```

Add, outside that section: files that matched no map row, map rows proposed,
template pages missing, `TO CONFIRM` markers added or resolved.
