# UP01 | Backup and rollback runbook

## Production prerequisites

The actual 0.1.10 installation was backed up with production inactive. The LXC lacked headroom for a second copy, so the permitted Proxmox route streamed backups to its local root-only storage. Both checksum manifests, archive integrity and required archive entries were verified. The private backup location is recorded in the operator handoff. Keep all artifacts outside Git. Refresh the backup or verify its age at the next deployment review.

Record the source commit, the service's running Python path and exact wheel when available, full package metadata and dependency hashes, any system-level Intel packages and device mappings. Inventory the actual unit and drop-ins, service account, environment file paths and owners, state and data mounts, symlinks, ACLs and modes. Preserve protected files directly without printing their contents. Record hashes for config, device-state, certs and keys in the private manifest. Preserve model caches and the effective CLIP and vision configuration. Copy native state with metadata preservation using the site's archive procedure, including external mounts identified in inventory. Keep the existing venv at its original path or validate that the deployer preserves an immutable restorable version. A venv can contain absolute paths.

## Database capture and proof

- Capture a consistent PostgreSQL custom-format dump locally using the matching cluster client and approved socket/role. Record database server/client versions, extensions (especially pgvector), schema, search row and index counts, index validity, and owner/grants. Preserve roles, grants, tablespaces and authentication settings through the site's protected backup. Lock the rollback scope with the operator if other databases share the cluster. Key shutdown alone does not guarantee that Protect has stopped writes to PostgreSQL. Record snapshot time and any remaining client sessions.
- Capture each SQLite DB using the SQLite online backup API (includes committed WAL changes). Verify the snapshot with `PRAGMA integrity_check`. Capture consistent application state and caches while app writers are stopped. Keep config, adoption, certificate and password state aligned to the backup snapshot.
- Verify protected checksums and test-read the PostgreSQL TOC. Restore a target backup into a new isolated PostgreSQL instance of the same major and extension version, with the original roles available. Verify sample vector search, index validity, protected row counts and local permissions. Verify a separate SQLite restore and compare the fixture row and database integrity. Capture baseline and restored application startup against a dummy controller only. See [pg_dump](https://www.postgresql.org/docs/17/app-pgdump.html) and [pg_restore](https://www.postgresql.org/docs/17/app-pgrestore.html).

The following example assumes the conforming local cluster client, peer-capable approved backup account, preverified directory, and confirmed database name. Export the context locally without embedding a secret in command arguments. The restore destination must be an empty database from staging's isolated connection context.

```bash
set -euo pipefail
umask 077
: "${UP01_BACKUP_DIR:?Set the verified local protected backup directory}"
: "${UP01_SEARCH_DB:?Set the confirmed production database name}"
df -hP "$UP01_BACKUP_DIR"
df -iP "$UP01_BACKUP_DIR"
pg_dump --format=custom --lock-wait-timeout=5s \
  --file="$UP01_BACKUP_DIR/search.dump" --dbname="$UP01_SEARCH_DB"
pg_restore --list "$UP01_BACKUP_DIR/search.dump" >"$UP01_BACKUP_DIR/search.toc"
(cd "$UP01_BACKUP_DIR" && sha256sum search.dump > search.sha256 && sha256sum -c search.sha256)
# Use staging-specific libpq connection selection here. Roles and extensions are verified first.
pg_restore --single-transaction --exit-on-error \
  --dbname="$UP01_RESTORE_DB" "$UP01_BACKUP_DIR/search.dump"
```

## Target-equivalent recovery tested

The file archive contains the native venv, installed package, source tree, configuration, service unit, adoption identity, certificates, PostgreSQL configuration and Keystone model cache with ownership and ACL/xattr metadata. A second verified archive contains the configured local Ollama model manifest and all referenced blobs. A custom PostgreSQL dump includes the search schema and indexes. Protected globals include role material. SQLite was backed up through its online backup API and recovered separately from the native-file archive.

The actual PostgreSQL dump was restored as a single transaction in PostgreSQL 17 on Debian 13 with the production socket and data paths hidden. The original public table count, row count and deterministic row fingerprint, extension set, valid indexes and the Protect role's read access matched. The actual SQLite snapshot passed integrity checking. Production unit, native package inventory, config and adoption hashes matched the protected backup after staging.

Rollback of the staged executable was an atomic pointer switch back to the untouched 0.1.10 venv extracted from the archive, followed by a clean start and SIGTERM shutdown under a separate network-isolated systemd unit:

```bash
ln -s versions/prior "$UP01_ISOLATED_STAGE/.current-rollback"
mv -Tf "$UP01_ISOLATED_STAGE/.current-rollback" "$UP01_ISOLATED_STAGE/current"
"$UP01_ISOLATED_STAGE/current/bin/python" -I -m keystone.cli --version
```

The live native installation has no such release pointer. Production activation and rollback commands are gated on a verified locked deployer for that layout. Keep the recovered application artifacts and existing PostgreSQL available while validating that path.

## Rollback during the approved change window

1. Halt smoke tests and any extra workloads. Capture bounded Protect and LXC telemetry. If the recorder is already under pressure, decide together when a disconnect is safer than continuing. Keep the recorder and its storage untouched.
2. Use the confirmed locked deployer's automatic or operator-invoked rollback to the recorded previous immutable release. Compare the symlink, effective config, original venv, service state and wheel hashes. If the deployed layout lacks that rollback, resolve and rehearse the supported restoration before approval.
3. Preserve the running database and index where the verified schema and auth are unchanged. Where auth or state changed, compare hashes and restore only the coordinated pre-change application state and verified credentials from the protected archive. Protect adoption/certificates belong to that same state. Keep newer data and the failed release available for investigation.
4. Escalate an incompatible schema, data loss or repair to a separate manual recovery decision. The tested backup path restores into a separate instance and proves query access first. Reconcile any post-snapshot events before an approved cutover. No destructive operation is part of UP01.
5. Verify the previous package, provider, certificates and identity. Verify adoption without re-adoption, control/search connectivity, search database health, and a retained indexed event. Capture post-rollback recorder metrics through the same low-rate monitor. Record the operation and latest disposition in [MONITORING_RESULTS.md](MONITORING_RESULTS.md).
