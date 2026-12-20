---
name: update-dependencies
description: "Update Maven dependencies and plugins of a Java service, keep the build green (tests and any build gate: Enforcer, ArchUnit, JaCoCo...) and open a PR/MR. Run it with /update-dependencies."
disable-model-invocation: true
metadata:
  author: Gabriel Bénétoux
  version: "1.0.0"
---
# update-dependencies

Usage: `/update-dependencies`

### 0. Preconditions

- The Java version the project requires (`java -version`), Maven wrapper if present (`./mvnw`), branch `chore/{TICKET}-update-dependencies` (drop `{TICKET}-` when the work has no ticket).
- Baseline: `mvn -q verify` must pass before changing anything; report if it does not.

### 1. Inventory

- `mvn versions:display-parent-updates versions:display-property-updates versions:display-plugin-updates -DprocessDependencyManagement=true`
- If the project has a parent POM or a BOM that drives the framework versions (Spring Boot, Spring Cloud...): update it first (check the repository it is published to), then only override versions it does not manage.

### 2. Update

- Update version **properties** in the parent `pom.xml` (`mvn versions:update-properties -DallowMajorUpdates=false` by default).
- Majors (Spring Boot, Spring Cloud, MapStruct, Testcontainers…) one at a time, with their migration guide.
- Keep Lombok + MapStruct + `lombok-mapstruct-binding` aligned.

### 3. Verify

- `mvn -q verify` (unit tests, Failsafe ITs if configured, and every build gate the project has: Enforcer, ArchUnit, JaCoCo...).
- `mvn dependency:tree -Dverbose | grep -i conflict` for convergence issues.

### 4. Fix

- Fix compilation/test failures caused by API changes inside the module or layer they belong to, keeping
  the project layout. Never weaken a build gate (Enforcer, ArchUnit, JaCoCo...) to pass.
- If a dependency requires a large refactoring, revert that one and report it.

### 5. Report and MR

Version table (from → to), reverted updates with reason, code changes, build result; then `/open-pr`
with "How to check": `mvn clean verify`.
