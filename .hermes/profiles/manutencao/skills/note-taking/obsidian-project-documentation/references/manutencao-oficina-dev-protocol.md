# Manutenção Oficina — Protocolo de Desenvolvimento Assistido

Use esta referência quando Ryan pedir para desenvolver, configurar, implementar, testar, revisar ou documentar partes do sistema de manutenção/oficina.

## Direção do projeto

Stack alvo atual:

- Backend/API: FastAPI.
- Banco: PostgreSQL.
- Web: React/Next.js.
- Android: React Native/Expo.
- Servidor: Ubuntu + Docker Compose.
- Documentação: Obsidian, na pasta do projeto.
- Dashboards/BI: dashboard nativo no MVP, com possibilidade futura de Power BI.
- Exportação: PowerPoint/PPTX.

Requisitos técnicos relevantes:

- Arquitetura API-first: web, Android e integrações futuras consomem a mesma API.
- Não depender de Protheus no MVP, mas deixar campos/logs/módulos preparados para integração futura.
- Importar planilhas `.xlsx`, `.xls` e `.csv` como base inicial, histórico, análise temporária ou comparação de OS.
- Validar planilhas antes de gravar dados oficiais.
- Usar staging tables para importações e comparações.
- Gerar dashboards completos e exportar apresentações `.pptx`.

## Protocolo obrigatório por funcionalidade

Sempre trabalhar em fatias pequenas e verificáveis:

1. Entender e documentar o requisito no Obsidian.
2. Planejar uma fatia vertical pequena.
3. Definir testes/validações antes de implementar.
4. Implementar com TDD quando houver código de produção.
5. Rodar teste específico e suíte relevante.
6. Validar visualmente quando houver UI.
7. Revisar segurança quando houver API, autenticação, upload, anexos, planilhas ou integrações.
8. Atualizar a documentação do projeto no Obsidian.
9. Relatar para Ryan: feito, arquivos/módulos alterados, testes executados, resultado real, riscos e próximo passo.

## Skills locais principais por fase

Planejamento/documentação:

- `vibe-coding-starter`
- `agent-planner`
- `plan`
- `obsidian-project-documentation`
- `obsidian`
- `obsidian-artifact-workflows`

Backend/API:

- `fastapi-patterns`
- `backend-api-patterns`
- `api-design`
- `python-patterns`
- `python-testing`

Banco:

- `database-postgres-prisma`
- `postgres-patterns`
- `database-migrations`
- `agent-database-reviewer`

Frontend:

- `frontend-react-nextjs`
- `react-patterns`
- `react-performance`
- `react-testing`
- `design-system`
- `frontend-design-direction`
- `frontend-browser-qa`

Android:

- `React Native`

Testes/debug/revisão:

- `test-driven-development`
- `tdd-workflow`
- `testing-quality-gates`
- `systematic-debugging`
- `requesting-code-review`
- `agent-code-reviewer`
- `agent-security-reviewer`

Deploy/operação:

- `docker-deploy-basics`
- `docker-patterns`
- `deployment-patterns`

BI/PowerPoint:

- `powerbi-expert`
- `powerbi-modeling`
- `powerpoint`

## Skills externas instaladas nesta fase

Instaladas e verificadas como habilitadas:

- `fastapi`
- `fastapi-code-review`
- `fastapi-expert`
- `react-component-architecture`
- `react-component-performance`
- `react-data-fetching`
- `clawhub-mobile` / `react-native-clean-pattern`
- `react-native-logs-cli`
- `expo-mobile-dev`
- `postgres-best-practices`
- `wps-ppt-automation`

Observação: `fastapi-expert` exigiu `--force` por veredito `CAUTION` relacionado a exemplo de leitura de `SECRET_KEY` via ambiente. Não era `DANGEROUS`.

## Skills externas bloqueadas ou não instaladas

Não instalar/forçar estas sem nova análise explícita:

- `react-best-practices` — scanner marcou como `DANGEROUS`.
- `postgres-pro` — scanner marcou como `DANGEROUS` por referências com comandos destrutivos de replicação.
- `powerpoint-generator` — scanner marcou como `DANGEROUS`.
- `postgres-schema-design` — falha de fetch no hub.
- `postgres-db` / `postgresql-db` — apareciam como sugestão, mas o instalador não resolveu corretamente.

## Padrão de relatório para Ryan

Ao terminar uma etapa, responder de forma prática:

```text
Feito.

O que foi feito:
- ...

Validação executada:
- comando/teste: resultado real

Documentação atualizada:
- caminho/nota no Obsidian

Pendências/riscos:
- ...

Próximo passo recomendado:
- ...
```

Evitar relatórios longos quando não forem necessários, mas nunca omitir teste/validação real quando houve implementação.
