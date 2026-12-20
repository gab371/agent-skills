---
title: Privacy and data protection
description: Every category of data <project name> handles, whether it is personal, why it is kept, where and for how long.
---

<!-- template
path: docs/security/privacy.md
type: reference
tier: core
readers: privacy officers, security reviewers, developers adding a field or a log, support handling a deletion request
sources: data models, request and response schemas, log fields, analytics properties, caches, log platform retention, backups; legal basis and retention from the privacy owner, never assumed
done when:
  - Logs, caches, analytics and backups are in the inventory, not only databases
  - Every personal data category has a purpose, a legal basis (or TO CONFIRM with the privacy owner) and a retention
  - "None: no personal data" is only written when the inventory proves it, and says how it is kept that way
  - Each rule has a test or a manual check that proves it holds
-->

# Privacy and data protection

<!-- For: a privacy reviewer. Answers: what data passes through here, and is any of it personal? One paragraph, and the privacy contact (link overview/ownership.md). -->

## Data inventory

<!-- For: a privacy reviewer. Answers: what data is handled, why, where, and for how long? Include transient data (requests, logs) and copies (caches, analytics, backups). -->

| Data category | Personal | Source   | Purpose    | Stored in        | Retention  | Access    |
| ------------- | -------- | -------- | ---------- | ---------------- | ---------- | --------- |
| <category>    | Yes / No | <origin> | <one line> | <store or none>  | <duration> | <who>     |

## Personal data

<!-- For: a privacy officer. Answers: which personal data, on what basis, and how are the rules enforced? Legal basis, minimisation, where it must never go (logs, upstream calls, analytics) and how that is prevented. -->

## Cookies, storage and consent

<!-- For: a privacy officer, a frontend developer. Answers: what does the product store on the user's device, and which consent category allows it? Table: cookie or storage key, set by (first or third party, script), purpose, consent category, lifetime. "None: sets no cookies or browser storage" for a backend. -->

| Cookie or key | Set by | Purpose | Consent category | Lifetime |
| ------------- | ------ | ------- | ---------------- | -------- |

## Data subject requests

<!-- For: support. Answers: how is an access or deletion request honoured? Steps per store, or "None: no personal data is kept". -->

## Retention per store

<!-- For: a privacy officer, an operator. Answers: how long does each store keep data, and who sets it? Include the log platform and backups. -->

| Store   | Retention  | Set by                 |
| ------- | ---------- | ---------------------- |

## Checks

<!-- For: a reviewer. Answers: what proves these rules hold? Automated tests, manual checks, audits, with when they run. -->
