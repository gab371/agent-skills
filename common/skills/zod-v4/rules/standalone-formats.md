---
title: Use standalone format validators, not z.string().format()
impact: HIGH
impactDescription: z.string().uuid() is deprecated and emits warnings in v4
tags: zod, schema, validation, v4
---

## Use standalone format validators, not z.string().format()

In Zod v4, format validators (uuid, email, url, etc.) are **standalone
functions**, not methods on `z.string()`. The old chained form still works but
emits deprecation warnings and will be removed.

**Incorrect (Zod v3 patterns — deprecated):**

```ts
import { z } from "zod";

const UserSchema = z.object({
  id: z.string().uuid(),
  email: z.string().email(),
  website: z.string().url(),
  createdAt: z.string().datetime(),
});
```

**Correct (Zod v4 standalone validators):**

```ts
import { z } from "zod";

const UserSchema = z.object({
  id: z.uuid(),
  email: z.email(),
  website: z.url(),
  createdAt: z.iso.datetime(),
});
```

### Full list of standalone validators

```ts
z.uuid()          // replaces z.string().uuid()
z.email()         // replaces z.string().email()
z.url()           // replaces z.string().url()
z.ipv4()          // replaces z.string().ip({ version: "v4" })
z.ipv6()          // replaces z.string().ip({ version: "v6" })
z.cuid()          // replaces z.string().cuid()
z.cuid2()         // replaces z.string().cuid2()
z.ulid()          // replaces z.string().ulid()
z.iso.datetime()  // replaces z.string().datetime()
z.iso.date()      // replaces z.string().date()
z.iso.time()      // replaces z.string().time()
z.iso.duration()  // replaces z.string().duration()
z.base64()        // replaces z.string().base64()
z.jwt()           // new in v4
z.nanoid()        // replaces z.string().nanoid()
```

### Notes

- These standalone validators return a `ZodString` subtype — you can still
  chain `.min()`, `.max()`, `.optional()` on them.
- `z.string()` is still valid for plain strings without format constraints.
- If you see `z.string().uuid()` in existing code, replace it during the same
  edit — don't leave deprecation warnings.
