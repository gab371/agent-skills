---
title: API reference
description: Every endpoint or operation <project name> exposes, with authentication, inputs, outputs, errors and limits.
---

<!-- template
path: docs/reference/api.md
type: reference
tier: module api
readers: consumer developers, testers, security reviewers, support
sources: route declarations, controllers, OpenAPI, proto or GraphQL schemas, validation schemas, error handlers, rate limit and CORS configuration, request collections (Postman, Bruno)
done when:
  - Every route the server registers is listed, including health and diagnostics
  - If an OpenAPI, proto or GraphQL schema exists, this page links it as the source and only adds what it lacks
  - Examples use placeholders, never real tokens, hosts or personal data
  - Error format and codes are documented once, in Shared rules
-->

# API reference

<!-- For: a consumer developer. Answers: how do I call it? One paragraph: base URLs per environment (link operations/environments.md), the machine-readable contract if any, request collections, how to get credentials. -->

## At a glance

<!-- For: a consumer, a reviewer. Answers: what is exposed and what protects it? -->

| Method and path or operation | Purpose    | Authentication | Public |
| ---------------------------- | ---------- | -------------- | ------ |
| `GET /<path>`                | <one line> | <scheme>       | Yes / No |

## `<METHOD> /<path>`

<!-- For: a consumer developer. Answers: what does this operation take and return? One section per operation, unless the generated contract already covers it. -->

- **Purpose:**
- **Authentication:**
- **Request:**
- **Response:**
- **Errors:**
- **Limits and idempotency:**

```bash
curl -H "Authorization: Bearer <your-token>" https://<host>/<path>
```

## Shared rules

<!-- For: a consumer developer. Answers: what applies to every operation? Error format and codes, pagination, rate limits, required headers, correlation id, CORS, content types, versioning (link compatibility.md). -->

### Errors

| Code or status | Meaning | What the caller should do |
| -------------- | ------- | ------------------------- |
