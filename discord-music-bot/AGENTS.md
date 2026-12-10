# Repository working agreement

Before changing this bot, read root `Requirements.md`,
`docs/LOW_LEVEL_REQUIREMENTS.md`, `docs/REQUIREMENTS_GAPS.md`,
`docs/REQUIREMENTS.md`, `docs/ARCHITECTURE.md`,
`docs/AUDIT.md`, and the relevant checks in `docs/CHECKLIST.md`.

- Identify affected requirement IDs. Preserve existing gameplay rules, state scope,
  access/privacy policy and explicit user instructions. Flag unclear policy rather
  than inventing a new rule while fixing code.
- Maintain root high-level intent (`HLR-*`) -> detailed requirements (`LLR-*`) ->
  source/tests/acceptance evidence. Root intent takes precedence over the legacy
  implementation snapshot; record conflicts without silently implementing new rules.
  Keep legacy `REQ-*` IDs and the registered-command inventory until deliberately
  migrated. Log implemented behavior lacking a parent in `docs/REQUIREMENTS_GAPS.md`;
  suggested high-level additions remain proposals until accepted by the user.
- Inspect existing helpers and cross-feature callers before adding another helper,
  command, cache, voice connection, lock or persistent table. Prefer a small fix at
  the responsible boundary; no broad rewrite just to remove similar-looking code.
- Voice/music/timer changes must cover both coexistence directions and cancellation.
  Sheet/storage/Spotify changes must cover failure paths and persisted-state effects.
- Add meaningful regression coverage for defects. Known expected failures in
  `tests/test_audit_regressions.py` are unresolved findings; do not remove or bypass
  them to claim the suite is green. When fixed, remove the matching expectedFailure
  decorator, retain the test and update `docs/AUDIT.md`.
- Update the requirement and command inventory alongside intentional behavior or
  command changes. Update player-facing `/help` and setup docs when appropriate.
- Run relevant tests, then the complete offline suite and `git diff --check` before
  completing a behavior change. Report passed/skipped/expected-failure counts
  separately. Documentation-only changes need the contract/help checks when affected.
- Do not claim live Discord/Spotify/Sheet/Pi verification from mocks, logs showing
  "connected", or packet send attempts. Use the manual checklist and record evidence.
- Do not alter real campaign databases, credentials, live Sheets or running bots
  merely to test a code change. Use temporary state and mocks for offline checks.
- Never print `.env`, account tokens, authorization codes or signed stream URLs.
- Stop one host before starting another with the same token. Distinguish Windows
  PowerShell, WSL, direct Linux and Pi Docker commands. Verify committed/pushed code,
  actual deployed version and persistent mounts before recommending pull/rebuild.
- Source, requirements and checks must agree. Status counts are dated snapshots,
  not permanent promises. Record remaining live acceptance gaps and audit findings.
