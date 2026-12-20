# Zod v3 → v4 migration table

| Zod v3 (WRONG)               | Zod v4 (CORRECT)                     |
| ---------------------------- | ------------------------------------ |
| `z.string().uuid()`          | `z.uuid()`                           |
| `z.string().email()`         | `z.email()`                          |
| `z.string().url()`           | `z.url()`                            |
| `z.string().ip()`            | `z.ipv4()` or `z.ipv6()`             |
| `z.string().datetime()`      | `z.iso.datetime()`                   |
| `z.string().date()`          | `z.iso.date()`                       |
| `z.string().cuid()`          | `z.cuid()`                           |
| `z.string().cuid2()`         | `z.cuid2()`                          |
| `z.string().ulid()`          | `z.ulid()`                           |
| `z.enum(["a", "b"])`         | `z.enum(["a", "b"])` _(unchanged)_   |
| `z.nativeEnum(MyEnum)`       | `z.enum(MyEnum)` _(accepts TS enum)_ |
| `z.object({}).passthrough()` | `z.looseObject({})`                  |
| `z.object({}).strict()`      | `z.strictObject({})`                 |
| `z.coerce.number()`          | `z.coerce.number()` _(unchanged)_    |
| `z.preprocess(fn, schema)`   | `schema.transform(fn)` with pipe     |
