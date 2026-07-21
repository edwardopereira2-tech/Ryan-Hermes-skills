#!/usr/bin/env python3
from pathlib import Path
from collections import defaultdict
import re
try:
    import yaml
except Exception:
    yaml = None

ROOT = Path(__file__).resolve().parents[1]
SKILLS_ROOT = ROOT / '.hermes' / 'profiles' / 'manutencao' / 'skills'

def parse_skill(path: Path):
    text = path.read_text(encoding='utf-8', errors='replace')
    name = path.parent.name
    desc = ''
    if text.startswith('---'):
        end = text.find('\n---', 3)
        if end != -1:
            fm_text = text[3:end]
            if yaml:
                try:
                    fm = yaml.safe_load(fm_text) or {}
                    name = fm.get('name') or name
                    desc = fm.get('description') or ''
                except Exception:
                    pass
            if not desc:
                m = re.search(r'^description:\s*["\']?(.*?)["\']?\s*$', fm_text, re.M)
                if m:
                    desc = m.group(1)
    return str(name), ' '.join(str(desc).split())

rows = []
for p in sorted(SKILLS_ROOT.rglob('SKILL.md')):
    rel = p.relative_to(SKILLS_ROOT)
    category = '/'.join(rel.parts[:-2]) if len(rel.parts) > 2 else rel.parts[0] if len(rel.parts) == 2 else ''
    name, desc = parse_skill(p)
    rows.append((category, name, desc, p.relative_to(ROOT).as_posix()))

by_cat = defaultdict(list)
for row in rows:
    by_cat[row[0]].append(row)

out = ['# Catálogo de Skills Hermes', '', 'Gerado automaticamente a partir dos `SKILL.md` deste repositório.', '', f'Total de skills: **{len(rows)}**', '', '## Categorias', '', '| Categoria | Quantidade |', '|---|---:|']
for cat in sorted(by_cat):
    out.append(f'| `{cat}` | {len(by_cat[cat])} |')
out += ['', '## Índice', '', '| Skill | Categoria | Para que serve |', '|---|---|---|']
for category, name, desc, rel in sorted(rows, key=lambda x: (x[0], x[1])):
    short = desc[:220] + ('...' if len(desc) > 220 else '')
    out.append(f'| [`{name}`]({rel}) | `{category}` | {short} |')
(ROOT / 'SKILLS-CATALOG.md').write_text('\n'.join(out) + '\n', encoding='utf-8')
print(f'generated {len(rows)} skills across {len(by_cat)} categories')
