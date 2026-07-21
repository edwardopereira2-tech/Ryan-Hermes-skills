# Session pattern: FastAPI dashboard bind-mounted into Docker

Condensed reusable detail from a remote dashboard maintenance session.

## Situation

- Remote host accessed via an SSH alias.
- Docker container served a FastAPI dashboard on a host port.
- `docker inspect` showed a bind mount from the host app directory into `/app`, so source edits on the host affected the container after restart.
- The requested change combined copy editing, icon removal, and a small UI/API addition.

## Useful commands

```bash
ssh <alias> 'docker ps --format "table {{.Names}}\t{{.Image}}\t{{.Ports}}\t{{.Status}}"'
ssh <alias> 'docker inspect <container> --format "{{json .Mounts}}"'
ssh <alias> 'curl -fsS http://127.0.0.1:<port>/<page> -o /tmp/page.html'
ssh <alias> 'docker logs --tail 30 <container>'
```

If host-side `python3 -m py_compile` fails writing `__pycache__` because Docker created root-owned cache files, use:

```bash
ssh <alias> 'PYTHONPYCACHEPREFIX=/tmp/pycache-check python3 -m py_compile /path/app/main.py'
```

If a JSON data file was created by the container as root on a bind mount, clean or edit it through the container:

```bash
ssh <alias> 'docker exec <container> python -c "..."'
```

## Implementation pattern

For “add new equipment” on a dashboard backed by live monitoring data:

1. Add `manual_<domain>.json` under the app data directory.
2. Add a Pydantic request model.
3. Add `POST /api/<domain>-equipments`.
4. Normalize tags/types/fronts/server-side.
5. Add a tag-to-live-host resolver so manual equipment can become dynamic when a matching monitoring host exists. For example, user-facing `CA-20` may need candidates like `TMU_CA_20`, `TMU_CA_020`, `TMU-CA-20`, `CA_20`, and `CA-20`.
6. Query the same live monitoring items for resolved manual hosts as for native equipment, then let the live/dynamic row win on tag collisions. Keep the manual JSON record as fallback until the host appears.
7. Add the UI as an embedded dashboard modal/form, not a `prompt()` sequence. Include field labels, basic validation/status text, and refresh the dashboard after save.
8. Verify POST, GET, page text, absence of `prompt(` when replacing prompts, and logs; remove any temporary test record.

For “add new base” on a dynamic-front dashboard:

1. Add a second JSON file such as `manual_<domain>_bases.json`.
2. Add base endpoints such as `GET/POST /api/<domain>-bases`.
3. Normalize base payloads as code/name/front, e.g. SNMP code `17` → `TW-17` in `BSS` or `CAVA`.
4. Build base maps by starting with defaults and applying manual overrides. A code should belong to only one front; newest manual assignment should remove it from other front maps.
5. In the live data endpoint, interpret `radwin.tmu.connected.tbs.code` (or equivalent) through the merged base maps so equipment moves dynamically to newly-added bases without code changes.

## UI removal pitfall

When removing visible alert controls, also disable or remove the behavior behind them. For sound controls specifically, hiding the button but leaving `isMuted` controlled by old localStorage may let hidden sound alerts still play. Set the default muted state or remove sound calls.
