# Manutencao Oficina — technical requirements documentation patterns

Use this reference when Ryan discusses the maintenance/workshop system's technical direction, integrations, data import, dashboards, or presentation/reporting requirements.

## What to capture as durable project documentation

When Ryan adds architecture or reporting requirements, document them as requirements and implications, not as final implementation until the stack is truly chosen.

Good note sections:

- Context / why the requirement exists
- Functional requirements
- Non-functional requirements
- Suggested architecture impact
- MVP scope
- Future evolution
- Risks / safeguards
- Pending decisions
- Links to the project map and related notes

## Common requirement clusters from this project

### API-first architecture

Capture that the web system, Android app, dashboards, and future integrations should consume a central API.

Document implications:

- API versioning, e.g. `/api/v1`
- shared business rules in backend/API, not duplicated in web/mobile
- clean separation: frontend, controllers/routes, services/use-cases, repositories, database
- future integration modules kept separate from core OS workflow

### PostgreSQL as default database direction

Capture PostgreSQL as the recommended database unless Ryan chooses otherwise.

Document why:

- reliable on Ubuntu/Linux
- strong relational modeling for OS, equipment, users, purchases, parts, checklists, history
- good for reporting/dashboard queries
- supports audit trails and integration logs

### Spreadsheet import and comparison

When Ryan mentions planilhas, document import as a first-class module.

Requirements to include:

- upload `.xlsx`, `.xls`, `.csv`
- choose import purpose: initial base, update, historical import, comparison, analysis-only
- map spreadsheet columns to system fields
- validate before official write
- preview rows imported/rejected/divergent
- compare spreadsheet OS against system OS
- never overwrite official data without permission and confirmation
- maintain import logs/auditing
- use staging tables before committing to official tables

Suggested staging tables:

- `importacoes`
- `importacao_linhas`
- `importacao_erros`
- `importacao_mapeamentos`
- `comparacao_os_resultados`

### Dashboards and PowerPoint export

Document dashboards as part of the product, not a later cosmetic add-on.

Requirements to include:

- operational dashboards: open OS, delayed OS, backlog, priority, sector, equipment, technician, preventive compliance, purchases, critical parts
- data-quality dashboards: spreadsheet vs system divergences, rejected imports, invalid rows, differences by status/sector/equipment
- filters: period, sector, equipment, status, priority, technician, maintenance type, data origin
- TV/gestao-a-vista mode: clean visual, large indicators, auto-refresh
- export `.pptx` from applied dashboard filters
- deck templates: daily/weekly/monthly maintenance, PCM meeting, management meeting, backlog analysis, preventive analysis, spreadsheet divergence analysis

PowerPoint content pattern:

1. cover with period/filter
2. executive summary
3. main KPIs
4. charts
5. critical OS/ranking
6. pending purchases/parts
7. comparison with previous period
8. divergences, when applicable
9. next actions

## Practical stack implications

If the stack is still open, present as evaluation guidance:

- FastAPI/Python gains value when spreadsheet import, data comparison, analytics, and PowerPoint generation are important, because Python has strong libraries such as `openpyxl`, `pandas`/`polars`, and `python-pptx`.
- NestJS/Node remains viable with `exceljs`/`xlsx` and `pptxgenjs`, especially if the team wants TypeScript end-to-end.
- Keep the decision tied to who will develop/maintain, offline Android needs, Protheus integration scope, and reporting complexity.

## Documentation workflow reminder

For substantial new technical topics in this project:

1. create a numbered note in `/home/ryan/Área de trabalho/Base Linux/07 - Projetos/Manutencao Oficina`;
2. link it from `00 - Mapa do Projeto Manutencao Oficina.md`;
3. append a short evolution entry to `10 - Registro de Ideias e Evolucao do Projeto.md`;
4. answer Ryan with the practical summary and paths updated.
