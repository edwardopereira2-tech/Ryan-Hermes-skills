# Grafana SQLite dashboard bulk edits in Docker

Use this when modifying Grafana dashboards by editing the SQLite database inside a Docker container, especially Grafana 13+ resource-table dashboards.

## Durable lesson

Do **not** copy a modified `grafana.db` into a running Grafana container and assume the service is healthy just because `/api/health` returns `database: ok`. Grafana may still fail at login or datasource queries if the SQLite file or its directory is not writable by the Grafana process.

Common symptoms after a DB copy:

```text
Login failed: Internal Server Error
attempt to write a readonly database
unable to open database file: out of memory (14)
/session.token.rotate/ token needs to be rotated
status=500 on /api/user/auth-tokens/rotate
```

The phrase `out of memory (14)` can be misleading here: in this scenario it was SQLite failing to open/write the DB due to ownership/permissions, not necessarily real RAM exhaustion.

## Safe workflow

1. Create a backup before any mutation:

```bash
mkdir -p /home/cbmtech/grafana-backups
docker cp grafana:/var/lib/grafana/grafana.db /home/cbmtech/grafana-backups/grafana-$(date +%Y%m%d_%H%M%S).db
gzip /home/cbmtech/grafana-backups/grafana-*.db
chmod 600 /home/cbmtech/grafana-backups/grafana-*.db.gz
```

2. Prefer stopping Grafana before replacing the DB. If that is not acceptable, be prepared to restart after the copy.

3. After copying a DB into the container, set ownership and permissions for Grafana's runtime UID. Determine it dynamically instead of assuming a host UID. In the observed Grafana image, the process was `uid=472(grafana) gid=0(root)`:

```bash
GRAFANA_UID=$(docker exec grafana sh -lc 'id -u')
GRAFANA_GID=$(docker exec grafana sh -lc 'id -g')
docker exec -u 0 grafana sh -lc "
  chown -R ${GRAFANA_UID}:${GRAFANA_GID} /var/lib/grafana
  chmod 770 /var/lib/grafana
  find /var/lib/grafana -type d -exec chmod u+rwx,g+rx {} +
  find /var/lib/grafana -type f -exec chmod u+rw,g+r {} +
  chmod 660 /var/lib/grafana/grafana.db
"
```

If shell interpolation is inconvenient, using the observed `472:0` is valid for the standard Grafana container after confirming `docker exec grafana id` reports that UID/GID.

4. Restart Grafana so it reopens SQLite cleanly:

```bash
docker restart grafana
```

## Verification beyond health check

Run all of these before reporting success:

```bash
curl -fsS http://127.0.0.1:3000/api/health

docker exec grafana sh -lc '
  id
  ls -l /var/lib/grafana/grafana.db
  test -w /var/lib/grafana/grafana.db && echo db_writable || echo db_not_writable
'

# A wrong password should return 401, not 500. This validates the login write path without exposing a real password.
curl -sS -o /tmp/login-test.txt -w 'http_code=%{http_code}\n' \
  -H 'Content-Type: application/json' \
  -X POST http://127.0.0.1:3000/login \
  --data '{"user":"Admin","password":"definitely-wrong-password"}'
cat /tmp/login-test.txt

docker logs --since 30s grafana 2>&1 | grep -Ei 'readonly|out of memory|unable to open database|status=500' || true
```

Expected login-path result with intentionally wrong credentials:

```text
http_code=401
{"statusCode":401,"messageId":"password-auth.failed","message":"Invalid username or password"}
```

If the browser still shows `Internal Server Error` after the server-side fix, ask the user to refresh with `Ctrl+F5`, try an incognito window, or clear Grafana cookies for the host because stale session-token rotation can continue from the browser side.

## Dashboard bulk-edit notes

For Grafana 13 resource dashboards stored in SQLite, dashboards may live in the `resource` table with `resource='dashboards'`, `name=<uid>`, `folder=<folder_uid>`, and the dashboard JSON under `value`. When templating dashboards from a known-good example:

- preserve each target dashboard's UID/name/resource identity;
- update `metadata.name`, title, host filters, links, annotations, generation, and resource version;
- remove fixed absolute `http://IP:3000` dashboard links when possible and use relative `/d/<uid>/<slug>` links;
- validate each target has the expected panel count and no stale source-host references;
- validate HTTP route response (`302` to login is normal when unauthenticated).