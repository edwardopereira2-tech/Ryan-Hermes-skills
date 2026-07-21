# Forum Telecom Skill Pack Import Example

This reference captures a successful import pattern for a public GitHub repo that already exposes Hermes-compatible skills.

## Source

```text
https://github.com/clfigueiredo/hermes-infra-skills
```

Relevant tree:

```text
.hermes/skills/forumtelecom/
  active-directory-ops/
  agenda-ops/
  atendimento-isp-n1-n2/
  blockbit-firewall-ops/
  cisco-catalyst-switch-ops/
  cisco-ops/
  dashboard-noc-diagnostico-cliente/
  datacom-dmos-ops/
  docker-ops/
  eve-ng-ops/
  financeiro-ops/
  fortigate-fortios/
  huawei-ne-ops/
  huawei-s67xx-switch-ops/
  hyper-v-ops/
  mikrotik-ops/
  mimosa-wireless-ops/
  olt-fiberhome-ops/
  olt-huawei-ops/
  olt-intelbras-epon-ops/
  olt-vsol-ops/
  olt-zte-c300-ops/
  opnsense-ops/
  pfsense-ops/
  proxmox-ops/
  sgp-api-integration-ops/
  sophos-firewall-ops/
  tr069-acs-ops/
  trendnet-switch-ops/
  ubiquiti-airmax-ops/
  vmware-ops/
  web-development-design-ops/
  zabbix-ops/
```

## Commands Used

```bash
export PATH="$HOME/.local/bin:$PATH"
mkdir -p "$HOME/github"

gh repo clone clfigueiredo/hermes-infra-skills "$HOME/github/hermes-infra-skills"

src="$HOME/github/hermes-infra-skills/.hermes/skills/forumtelecom"
dst="$HOME/.hermes/skills/forumtelecom"
ts=$(date +%Y%m%d_%H%M%S)
if [ -e "$dst" ]; then
  mv "$dst" "$HOME/.hermes/skills/forumtelecom.bak.$ts"
fi
mkdir -p "$HOME/.hermes/skills"
cp -a "$src" "$dst"
```

Validation pattern:

```bash
python3 - <<'PY'
from pathlib import Path
import re, sys, yaml
root=Path.home()/'.hermes/skills/forumtelecom'
errors=[]; count=0
for p in sorted(root.glob('*/SKILL.md')):
    count += 1
    content=p.read_text(encoding='utf-8')
    rel=p.relative_to(root)
    if not content.startswith('---'):
        errors.append(f'{rel}: missing opening frontmatter')
        continue
    m=re.search(r'\n---\s*\n', content[3:])
    if not m:
        errors.append(f'{rel}: missing closing frontmatter')
        continue
    fm=yaml.safe_load(content[3:m.start()+3])
    if not isinstance(fm, dict):
        errors.append(f'{rel}: frontmatter is not a mapping')
        continue
    for key in ('name','description'):
        if not fm.get(key):
            errors.append(f'{rel}: missing {key}')
    if len(str(fm.get('description',''))) > 1024:
        errors.append(f'{rel}: description too long')
    if len(content) > 100000:
        errors.append(f'{rel}: skill file too large')
print(f'validated {count} skills')
if errors:
    print('\n'.join(errors)); sys.exit(1)
print('OK')
PY
```

Runtime checks:

```bash
hermes skills list | grep forumtelecom
# and/or
# skill_view(name='trendnet-switch-ops')
```

Successful result: 33 skills validated and visible, including `trendnet-switch-ops`.

## Notes

- Preserve the `forumtelecom` category instead of copying each skill to the top level.
- Use a timestamped backup when replacing an existing local category.
- `trendnet-switch-ops` is a good representative load test because it has a clear description and telecom-specific trigger.
