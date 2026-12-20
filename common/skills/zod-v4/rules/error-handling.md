---
title: Use safeParse and structured errors for user-facing validation
impact: MEDIUM
impactDescription: clean error messages without try/catch
tags: zod, validation, errors, v4
---

## Use safeParse and structured errors for user-facing validation

Use `.safeParse()` when invalid input is expected (user input, external APIs).
Use `.parse()` only when failure is a bug (internal contracts, already-validated
data).

**Incorrect (try/catch around parse — verbose and loses structure):**

```ts
try {
  const order = OrderSchema.parse(input);
} catch (e) {
  if (e instanceof z.ZodError) {
    return { error: e.message }; // unstructured string
  }
}
```

**Correct (safeParse with structured error access):**

```ts
const result = OrderSchema.safeParse(input);

if (!result.success) {
  // Zod v4: flatten gives field-level errors
  const fieldErrors = result.error.flatten().fieldErrors;
  return {
    content: [{ type: "text", text: JSON.stringify({ errors: fieldErrors }) }],
  };
}

// result.data is fully typed here
const order = result.data;
```

### In MCP tool handlers

```ts
handler: async (input) => {
  const result = GetOrderSchema.safeParse(input);
  if (!result.success) {
    return {
      isError: true,
      content: [{ type: "text", text: `Invalid input: ${result.error.message}` }],
    };
  }
  const { orderId } = result.data;
  // proceed with validated data...
},
```

### Notes

- `.parse()` throws — use it for internal contracts where failure means a bug.
- `.safeParse()` returns `{ success, data?, error? }` — use it at boundaries.
- In MCP tools, return `isError: true` with a text explanation rather than
  letting the error propagate — the host needs a clean error message.
- `error.flatten()` groups errors by field path — ideal for form-like UIs.
- `error.format()` gives nested structure matching the schema shape.
