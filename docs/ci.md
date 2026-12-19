# CI pipelines

Generated from `.github/workflows/` on `main`; the workflow files are the source of truth. Standards: `~/projects/docs/standards/ci-pipelines.md` and `runners.md`.

## Workflows

| File | Triggers | Notes |
|---|---|---|
| `ci.yml` | push (main), pull_request |  |
| `release.yml` | push (main), workflow_dispatch | Every push to main (other than docs-only, or with [skip release] in a commit message) bumps the version, build |

## Jobs

| Workflow | Job | Runner | Timeout (min) |
|---|---|---|---|
| `ci.yml` | test | hosted (`ubuntu-latest`) | 10 |
| `release.yml` | version | hosted (`ubuntu-latest`) | 5 |
| `release.yml` | image | hosted (`ubuntu-latest`) | 45 |

## Runners

This repository is public: every job runs on GitHub-hosted runners. The homelab pools never run public repositories.

## Rules

- Every action is pinned by commit SHA (version in a comment); Dependabot keeps them current.
- Token permissions are restricted (workflow-level or per job).
- Every job has `timeout-minutes`.
- No `concurrency` in: `release.yml`

## Release

Every push to `main` other than docs-only changes bumps the version, builds and scans the forwarder image, signs it and creates the release. `[skip release]` in a commit message skips it.
