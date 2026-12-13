# Hermes Sources Footer

Append a bounded source list to Hermes answers based on successful page-opening tool calls.

## Purpose and use cases

Make web-grounded answers easier to trace when the response has no URLs. Track successful recognized extraction or navigation calls within the current turn and append a short Sources or Fontes section; this does not verify every claim.

Typical use cases:

- Add source links to a research answer that would otherwise contain none.
- Retain traceability when an extraction tool opens several documentation pages.
- Avoid duplicating citations in answers that already include a URL.

## Installation

Requires [Hermes Agent](https://github.com/NousResearch/hermes-agent) 1.0.0 or a compatible later 1.x release with the native plugin manager.

```bash
hermes plugins install isyuricunha/hermes-sources-footer --enable
hermes plugins doctor sources-footer --ci
```

## Update and removal

```bash
hermes plugins update sources-footer
hermes plugins disable sources-footer
```

Use the activation information printed by Hermes. Start a new session when required; restart an existing gateway only when idle if Hermes reports that it is necessary.

## Verification

Run `hermes --run-module unittest discover -s . -p test_compat.py` with Hermes 1.0 installed. Review the plugin and its permissions before enabling it.

## Releases

[![CI](https://github.com/isyuricunha/hermes-sources-footer/actions/workflows/test.yml/badge.svg?branch=main)](https://github.com/isyuricunha/hermes-sources-footer/actions/workflows/test.yml) [![Release](https://img.shields.io/github/v/release/isyuricunha/hermes-sources-footer)](https://github.com/isyuricunha/hermes-sources-footer/releases)

CI runs offline regression tests against a pinned Hermes runtime. Semantic Release maintains version stamps and the changelog after successful tests on `main`. Releases do not deploy to a running agent.

## Release automation

After the test jobs pass on `main`, the workflow runs `@semantic-release/core` with locked dependencies under `release/`. Conventional Commits determine the next stable version. A release updates the version stamps and changelog, then verifies the Git tag and GitHub release. CI and documentation changes alone do not require a version bump.

Run `node --test release/manifest.test.mjs` from the checkout root with Node.js 26 to check version handling without publishing. After a release, fast-forward a clean development checkout with `git pull --ff-only`. Update the installed plugin separately with `hermes plugins update sources-footer`.

If publication stops after a version commit, compare the tested commit, changelog, tag, Git notes and GitHub release before retrying. Restore only missing artifacts from the verified release commit. Never move a published tag.
