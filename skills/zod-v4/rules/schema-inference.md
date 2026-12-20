---
title: Use z.infer for type inference from schemas
impact: MEDIUM
impactDescription: correct TypeScript types derived from schemas
tags: zod, typescript, inference, v4
---

## Use z.infer for type inference from schemas

Always derive TypeScript types from schemas — never duplicate them manually.
This ensures the type and runtime validation stay in sync.

**Incorrect (manual type that can drift from schema):**

```ts
import { z } from "zod";

const OrderSchema = z.object({
  id: z.uuid(),
  total: z.number(),
});

// WRONG: manual type duplicates the schema — will drift
interface Order {
  id: string;
  total: number;
}
```

**Correct (inferred type, always in sync):**

```ts
import { z } from "zod";

export const OrderSchema = z.object({
  id: z.uuid(),
  total: z.number(),
});

export type Order = z.infer<typeof OrderSchema>;
```

### Input vs Output types

When a schema has transforms (`.transform()`, `.default()`, `.preprocess()`),
the input and output types differ:

```ts
const CreateOrderSchema = z.object({
  total: z.number(),
  createdAt: z.iso.datetime().default(() => new Date().toISOString()),
});

// What the caller provides (createdAt is optional)
type CreateOrderInput = z.input<typeof CreateOrderSchema>;

// What you get after parsing (createdAt is always string)
type CreateOrderOutput = z.infer<typeof CreateOrderSchema>;
```

### Notes

- Export both the schema AND the inferred type from shared — consumers import
  the type for annotations and the schema for validation.
- Use `z.infer` (output type) by default. Use `z.input` only when you need to
  type what goes INTO `.parse()`.
- Co-locate type and schema in the same file — never split them across packages.
