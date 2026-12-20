<!-- template
path: CHANGELOG.md
type: reference
tier: core
readers: consumers deciding whether to upgrade, operators checking what a deployment changed, support
sources: git tags, merged pull requests, release notes; never invented
done when:
  - Follows Keep a Changelog 1.1.0 with an [Unreleased] section at the top
  - Every version has a date (YYYY-MM-DD) and links to its tag or compare URL
  - Breaking changes to a public contract are marked and link to docs/reference/compatibility.md; a major version links its migration guide
  - One file per published package, or one for the repository when nothing is published separately
  - When every deployment is a build number rather than a semantic version, entries are grouped by release date or deployment to production, and the build number is given in the entry
  - At init, history is only backfilled from tags or release notes that exist; otherwise the file starts at [Unreleased] and says so
-->

# Changelog

All notable changes to this project are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and the project uses
<versioning scheme, for example Semantic Versioning, or "a build number per deployment">.

<!-- For: a consumer. Answers: which versioning applies and what does a version number promise? Name the scheme in the sentence above and link docs/reference/compatibility.md when the project has a public contract. -->

## [Unreleased]

<!-- For: the next release author. Answers: what is merged but not released? Group by Added, Changed, Deprecated, Removed, Fixed, Security. Prefix contract breaks with **Breaking**. -->

### Added

### Changed

### Fixed

<!-- Repeat per version, newest first:

## [X.Y.Z] - YYYY-MM-DD

### Added
- One line per change, written for the consumer, with the pull request link.

[X.Y.Z]: <compare URL from the previous tag>
-->
