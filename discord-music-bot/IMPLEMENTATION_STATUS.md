# Implementation status

Reviewed 2026-11-09 against working tree based on commit `3cfad58`.
This is a dated snapshot, not a statement about the version running on any host.

The bot registers **46 leaf slash commands** spanning campaign references, roster
and attendance, shared-party skill dice, custom dice/shinobi points, character and
enemy trackers, initiative, turn durations/timers, music and Spotify metadata export.
AI image commands remain disabled.

Authoritative descriptions and checks:

- [High-level overview](docs/OVERVIEW.md)
- [Internal architecture and duplication map](docs/ARCHITECTURE.md)
- [Requirements and complete command inventory](docs/REQUIREMENTS.md)
- [Offline/live/release checklist](docs/CHECKLIST.md)
- [Audit findings and repair order](docs/AUDIT.md)

Before the new audit checks, 158 tests were discovered: 153 passed and five archived
image-command tests were skipped. The audit adds three command-contract checks and
five known-defect regressions marked expected failures. These expected failures
remain open defects, not successful requirements. Run the full suite for current
counts; do not treat historical partial-suite counts as overall coverage.

Final audit run: 166 discovered, 156 passed, five skipped, five expected failures,
zero unexpected failures/errors/successes. Expected failures are the reproduced
open defects F01–F05, not passed acceptance checks.

Confirmed gaps include music/timer voice ownership collisions, a shinobi spend
before a failed Sheet lookup, saved Spotify authorization lost on temporary refresh
HTTP errors, and text-alert failure cancelling later timer sounds. Character-only
operations are unnecessarily coupled to ability data. See the audit for evidence,
priorities and fixes; no runtime repair was made during the documentation audit.

Spotify's bot session now saves its refresh token privately in the data folder and
sends a private browser authorization link. Standalone exporter sessions remain
memory-only. Audio comes from the approved local catalog or YouTube, not Spotify.

User-reported live evidence: the PC test chime was audible. Pi voice audibility
remains unresolved. Offline source/packet diagnostics, dependency presence and voice
connection success do not prove listener delivery. Cross-feature voice behavior and
external-account workflows still require the live acceptance checklist.

A GitHub Actions workflow was added for offline tests and whitespace checks. It is
not yet verified in hosted CI and does not test Discord audibility or configure
branch protection. Docker deployment files are absent from this checkout; existing
Pi Compose settings and data mounts must be inspected before claiming reproducible
deployment. Repository instructions are recorded in `AGENTS.md`.
