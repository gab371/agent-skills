# Report

Write `.bug-hunt/<KEY or slug>/report.md` and show it. Short, pasteable in the ticket as is.

```markdown
## /bug-hunt <KEY or topic> — <env> <mode> <source> — <revision or "base branch">

**Verdict:** <find: N bugs, M suspicions, K questions, Ready for QA yes/no> | <repro: reproduced / not reproduced / needs remote>

### Bugs
1. **<one line>** — spec: "<quote>" (<page or file>, <section>)   [source `code`: "code: <file:line>"]
   - Steps: <data / event / action>  ·  Mocks: <files>
   - Expected: <...>  ·  Observed: <...>  (`<command>` → `<output line>`)
   - Cause: <file:line> (if found)  ·  Introduced by the PR: yes / no / not checked
   - Test: <path> (failing)

### Suspicions (code read, not confirmed)
- **<one line>** — <file:line> — trigger: <input> — to confirm: <test or run>

### Questions (spec not explicit)
- <rule> — <what is missing or contradicts>

### Tested and passing
- <scenario> — <one line>
```

`find` with nothing failing: say so, list what was tested or read, and the Questions. `Ready for QA: yes` only for a
`ticket` source, and only when no bug is open and no question blocks an AC; for `code` and `docs` leave it out.
