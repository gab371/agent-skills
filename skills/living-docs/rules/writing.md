---
title: Write documentation pages that stay true and read well everywhere
impact: HIGH
impactDescription: pages are trustworthy, findable and render the same in the repository browser and on a docs site
tags: docs, writing, markdown, mermaid
---

## Write documentation pages that stay true and read well everywhere

These rules apply to every page the `/living-docs` command writes or edits, and to
every page a person writes under `docs/`. Each rule has an incorrect and a
correct example.

### 1. Front-matter and title

`title` and `description` are mandatory. Other keys only when the site
generator needs them (for example `sidebar`) or when `docs-guide.md` declares
them as a project convention (for example ADR `status`, `date`, `deciders`).
One H1, identical to `title`.

**Incorrect:**

```markdown
# Search Endpoint (current state)

Some text.
```

**Correct:**

```markdown
---
title: Search endpoint
description: What the search endpoint accepts, returns and how it fails.
---

# Search endpoint
```

### 2. Audience first

The first paragraph says who the page is for and what they get. A reader
knows within ten seconds whether they are on the right page.

**Incorrect:** `This page contains information about the deployment.`

**Correct:** `For operators and release authors: how a merge reaches each environment, and how to tell which version runs where.`

### 3. Every fact has a source

A value, limit, default or behaviour names the file, setting or command it
comes from, so a reader can check it and `/living-docs update` can find it.

**Incorrect:** `Requests time out after a while.`

**Correct:** `` Upstream calls time out after 10 s (`UPSTREAM_TIMEOUT_MS`, `src/config/env.ts`). ``

### 4. Unknowns are marked, never guessed

When the code does not say and nobody confirmed it, write one marker, always
spelled the same way so it can be counted:

```markdown
> **TO CONFIRM:** <what is unknown> (ask: <role or team>).
```

Inside a table cell, where a blockquote cannot go, write the same words
without the quote: `TO CONFIRM: <what> (ask: <role>)`. Both forms are counted.

Never write an owner, contact, URL, SLO, retention, legal basis or target that
was not read from the repository or given by a person.

**Incorrect:** `Logs are kept for 30 days.` (nobody checked)

**Correct:** `> **TO CONFIRM:** log retention on the logging platform (ask: platform team).`

### 5. `None:` for a topic that does not apply

A section that does not apply stays and says why. A missing section and a
section that does not apply must look different.

**Incorrect:** deleting the "Backup and restore" section of the runbook.

**Correct:** `None: the service is stateless; recovery is a redeploy (see [Release and rollback](release.md)).`

### 6. One fact, one page

Each fact has one owning page (see `tree.md`). Other pages link to it.
Restating a table on two pages guarantees one of them goes stale.

**Incorrect:** the list of environment variables in the README, in the
environments page and in the configuration reference.

**Correct:** the configuration reference owns the list; the README links it,
the environments page says only where each environment gets its values.

### 7. Today and target are separate

Requirements and limits show what the code does today and the target, and
mark targets nobody agreed as _proposed_.

**Incorrect:** `Availability: 99.9%.`

**Correct:**

```markdown
| Requirement  | Today                                   | Target                  |
| ------------ | --------------------------------------- | ----------------------- |
| Availability | Not measured; liveness probe only       | Proposed: 99.9% / month |
```

### 8. Links

Relative, with the file extension, to the page that owns the fact. No
absolute links to the docs site, no links to generated build output.

**Incorrect:** `[ADR](https://<docs-site>/adr/0002/)`

**Correct:** `[ADR 0002](../adr/0002-markdown-docs-as-code.md)`

### 9. Diagrams

Mermaid in fenced `mermaid` blocks. Node ids without spaces, labels quoted
when they contain special characters, no colours or styles.

**Incorrect:**

````markdown
```mermaid
flowchart LR
  API Server --> Catalogue API
  style API fill:#f00
```
````

**Correct:**

````markdown
```mermaid
flowchart LR
  server[API server] --> catalogue["Catalogue API (GraphQL)"]
```
````

### 10. Code, commands and placeholders

Fenced with a language. Placeholders in angle brackets. Never a real secret,
token, internal credential, personal email or phone number, or a real user's
data. Internal hostnames only when the docs are not published outside the
organisation.

**Incorrect:** `curl -H "Authorization: Bearer eyJhbGciOi..." https://10.2.3.4/api`

**Correct:** `curl -H "Authorization: Bearer <your-token>" https://<host>/api`

### 11. No raw HTML and no framework components

Pages must read the same in the repository browser and on any docs site.
HTML comments are allowed only as template guidance and are removed when a
page is written.

**Incorrect:** `<div class="note">Requires a token</div>`

**Correct:** `> Requires a token.`

### 12. Headings

Sentence case, no numbers, no trailing punctuation. Numbers in headings force
renumbering on every insert and break anchors.

**Incorrect:** `## 8.1 Order Created:`

**Correct:** `` ## `order created` ``

### 13. Plain sentences

Short, active, present tense, second person for instructions. No marketing,
no "simply", "just", "easy". Spell an acronym out on first use and add it to
the glossary.

**Incorrect:** `Simply leverage the robust caching layer to seamlessly boost performance.`

**Correct:** `Prices are cached for 10 minutes. A cache miss calls the pricing API.`

### 14. Tables for enumerable facts, prose for reasoning

Use a table when the reader looks up a row. Use prose when the reader needs
to follow an argument. Keep explanations out of table cells.

**Incorrect:**

```markdown
| Option  | Notes                                                                                                   |
| ------- | ------------------------------------------------------------------------------------------------------- |
| Caching | We chose a 10-minute cache because the pricing API is slow at peak, and stale prices were judged acceptable by product after the March incident, although we may revisit it. |
```

**Correct:**

```markdown
| Setting         | Default | Source               |
| --------------- | ------- | -------------------- |
| `PRICE_TTL_MIN` | `10`    | `src/config/env.ts`  |

Prices are cached because the pricing API is slow at peak. Product accepted
prices up to 10 minutes old (see [ADR 0004](../adr/0004-price-cache.md)).
```

### 15. One language

One documentation language per project (declared in `docs-guide.md`). A
translated page carries a language suffix (`page.fr.md`) and is listed in
`docs-guide.md`; it is never the only version of a page.

**Incorrect:** `docs/operations/demo.md` written in French in an English documentation, with no English version.

**Correct:** `docs/operations/demo.md` in English, and `docs/operations/demo.fr.md` listed under Translations in `docs-guide.md`.

### 16. Generated pages

A generated page starts with a banner naming its source and the command that
regenerates it, and is never edited by hand.

**Incorrect:** a hand-edited table of settings in `reference/generated/configuration.md`, with a row added by hand for a new setting.

**Correct:**

```markdown
> Generated from `<source>`. Do not edit: run `<command>`.
```

The new setting is added to the source, and the page is regenerated in the
same pull request.
