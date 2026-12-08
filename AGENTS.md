# Keystone Agent Guide

Operational and development rules for working in this repository.

## Development workflow

- **Work on branches/PRs targeting `main`.** Do not commit unreviewed work directly to production.
- **Simplify before committing:** after writing code and before every commit, run the `simplify` skill (`.agents/skills/simplify/SKILL.md`, which Claude Code also loads as `/simplify`) on your changes. It covers reuse, simplification, efficiency, and altitude. Then run the checks below.
- **Run local checks before pushing:**
  - Python: `ruff check src tests` and `pytest -q`
  - Dashboard (`web/`): whenever files under `web/` change, run `npm run typecheck && npm run lint && npm test && npm run build` inside `web/` and commit the updated `src/keystone/ui/index.html` bundle.
- **Keep `ram_tags.txt` mappings valid:** every tag emitted into Protect `ramTags` or `keyTags` must exist verbatim in `src/keystone/data/ram_tags.txt` (enforced by `tests/test_search.py`).
- **Keep this repo open-source-safe:** never commit private LAN/VLAN IPs, hostnames, MAC addresses, credentials, keys, tokens, or personal environment details into tracked files. Use RFC 5737 documentation IPs (`192.0.2.x`) in examples.

## Releasing

- **Prepare releases with `scripts/release.py X.Y.Z`** on a branch from `origin/main`. `APP_VERSION` in `src/keystone/brand.py` is the only copy of the version that `pyproject.toml` and the workflows read; the script also writes the copies that must be committed (the README installer tags, the Home Assistant app's `config.yaml` and `CHANGELOG.md`, and the dashboard test fixture), and tests fail when they drift. Don't edit version strings by hand.
- **Write the release notes in the new `CHANGELOG.md` section** (or pass `--notes FILE`). CI fails until the section is filled in.
- **Merging the `Release X.Y.Z` pull request publishes the release.** After CI passes on `main`, the Release workflow tags the commit, publishes the GitHub release from `CHANGELOG.md`, and starts the Docker and Homebrew builds for the tag. Don't push release tags or create releases by hand.

## Deploying to production (mandatory)

Deploy only validated releases from GitHub `origin/main` after CI passes for the selected revision, including `lint-and-test` and `dashboard`. Use the deployment method already established for the host.

- **Locked deployer:** Where `keystone-deploy` is configured, use its serialized, fast-forward deployment from `origin/main` and its immutable releases, health checks, and rollback.
- **Existing native installation:** Install the validated wheel when its SHA-256 and source revision have been verified against the release on `origin/main`, a verified backup is available, and restoration of the previous native installation is possible. With Keystone stopped, use the existing venv's `python -m pip install --no-index --no-deps` with that exact wheel. Preserve the venv, OpenVINO runtime, configuration, adoption, certificates, and databases. Start the existing unit, verify its health, and restore the prior native release if the upgrade fails.

Use the host's established coordinates and rollback procedure. Keep local working trees, source tarballs, and direct file edits out of the production application installation.
