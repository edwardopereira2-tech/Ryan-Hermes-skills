# Local-network dashboard deploy and verification pattern

Use this when a Dockerized dashboard was previously accessed through a tunnel/SSH alias but the user says the machine is reachable on the local network.

## Workflow

1. Try direct SSH to the LAN IP with the known service user before falling back to the tunnel.
   - Example: `ssh cbmtech@10.x.x.x 'hostname; docker ps ...'`.
   - Do not treat a failed tunnel/ngrok port as the dashboard being unreachable if a LAN path exists.

2. Confirm the live source of truth before editing.
   - Inspect the app container mounts, especially bind mounts into `/app`.
   - Pull/read the current remote files first; do not blindly deploy local working copies that may be older than the live server.
   - Preserve any live additions in the template, such as fullscreen buttons/scripts or TX-power controls.

3. Patch local copies of the current remote files, then syntax-check them.
   - Extract/check each `<script>...</script>` block separately if a template has multiple script tags; a greedy extraction can include `</script>` and cause a false JS syntax error.
   - Python: `PYTHONPYCACHEPREFIX=/tmp/pycache-hermes python3 -m py_compile /path/app/main.py`.

4. Back up and deploy.
   - Make timestamped backups on the server immediately before copying patched files.
   - Copy patched files over the bind-mounted source tree.
   - Restart only the app container.

5. Verify authenticated dashboards with real cookies.
   - If protected routes redirect to `/login`, inspect the container environment for `DASHBOARD_USER` / `DASHBOARD_PASSWORD` existence and use them in a local-on-server curl flow without printing the password.
   - `curl -c cookie -d username=...&password=... http://127.0.0.1:<port>/login`
   - Reuse the cookie with `curl -b cookie` to fetch the protected page and APIs.
   - Verify both presence of new markers and absence of removed strings.

## Pitfalls

- Do not verify protected pages unauthenticated and conclude the template did not deploy; a `303 /login?next=...` proves auth is working, not that the page lacks the patch.
- Redact secrets when showing container environment. Report that auth was used, not the credential values.
- Old browser tabs can keep generating `401 Unauthorized` API calls after auth changes; distinguish those from new 500/tracebacks on the changed routes.
