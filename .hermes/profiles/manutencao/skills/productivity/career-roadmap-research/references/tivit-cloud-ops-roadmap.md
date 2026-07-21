# TIVIT Cloud Operations / Middleware — requisitos e roteiro

Fonte analisada: `https://web.tivit.com/talent/job-search` em 2026-07-20.

## Vagas analisadas

1. `Engenheiro Cloud Operations Pleno`
   - Modelo: remoto
   - Tipo: indeterminado
   - Publicada em: 01/07/2026
   - Inscrições até: 03/08/2026

2. `ENGENHEIRO CLOUD OPERATIONS II`
   - Modelo: remoto
   - Tipo: efetivo
   - Publicada em: 23/06/2026
   - Inscrições até: 23/07/2026

3. `ANALISTA DE MIDDLEWARE PL`
   - Modelo: remoto
   - Tipo: efetivo
   - Publicada em: 17/06/2026
   - Inscrições até: 17/07/2026

## Requisitos extraídos

### Engenheiro Cloud Operations Pleno

Responsabilidades:
- sustentação e operação de ambientes críticos em nuvem;
- monitoramento proativo;
- tratamento de incidentes, problemas, mudanças e workorders;
- atuação em crises/degradações;
- checklists preventivos, validação de novos ambientes e indicadores;
- documentação operacional;
- melhoria contínua e automação;
- apoio técnico a profissionais menos seniores;
- práticas ITIL.

Requisitos:
- ensino superior em TI completo ou em andamento;
- certificação foundation desejável em AWS, Azure, GCP ou OCI;
- Kubernetes: provisionamento, upgrades, workloads, services, storage, security, ingress, Rancher e troubleshooting;
- Cloud: Azure/AWS/GCP/OCI, VMs, App Services, Virtual Networks, Redis e RDS;
- IaC: Terraform, Ansible, CloudFormation, Azure DevOps;
- automação: PowerShell, Shell Script e/ou Python;
- ITIL, governança, incidentes, mudanças e troubleshooting cloud;
- observabilidade/logs: Application Insights, CloudWatch, CloudTrail;
- inglês intermediário;
- diferencial: banco de dados, middleware ou sistemas operacionais.

### Engenheiro Cloud Operations II

Responsabilidades:
- administração, sustentação e evolução de ambientes Microsoft Azure;
- gestão de Azure VMs, Networking, NSG, VPN, ExpressRoute, Storage, Load Balancer, Application Gateway, Backup, Monitor, ASR, App Services, Azure SQL e Key Vault;
- segurança, governança e FinOps;
- ambientes híbridos e multi-cloud;
- troubleshooting de incidentes complexos;
- migração para cloud;
- automação e IaC;
- disponibilidade, performance e capacidade;
- DR, contingência e alta disponibilidade;
- documentação técnica e runbooks;
- war rooms e suporte a Infra/Dev/Sec.

Obrigatórios:
- experiência forte em Microsoft Azure;
- Azure VMs, Networking, NSG, VPN, ExpressRoute, Storage, Backup, Monitor, ASR, Entra ID, App Services e Policies;
- Windows Server e Linux;
- segurança cloud e hardening;
- PowerShell, Azure CLI, Terraform, ARM Templates e/ou Bicep;
- alta disponibilidade;
- observabilidade/performance;
- ITIL: incidentes, problemas e mudanças.

Diferenciais:
- AZ-104;
- AZ-305;
- AZ-500;
- Kubernetes/AKS;
- Containers;
- DevOps e CI/CD;
- FinOps;
- AWS/GCP;
- inglês/espanhol intermediário ou avançado.

### Analista de Middleware PL

Observação: apesar do título, a descrição é fortemente de monitoramento/observabilidade.

Responsabilidades:
- monitorar infraestrutura, aplicações e serviços críticos;
- administrar plataformas de monitoração e observabilidade;
- configurar alertas, triggers, dashboards e métricas;
- desenvolver painéis executivos e operacionais em Grafana;
- acompanhar disponibilidade, performance e capacidade;
- identificar, mitigar e escalar incidentes;
- análise inicial de RCA e troubleshooting;
- integrar monitoramento com Windows, Linux, banco, middleware e cloud;
- participar de war rooms;
- relatórios operacionais e indicadores;
- suporte técnico a infra, operações e aplicações.

Requisitos:
- ensino superior completo;
- Dynatrace;
- Zabbix;
- Grafana;
- Windows Server;
- Linux;
- redes;
- banco de dados;
- middleware;
- Azure e/ou AWS;
- logs, métricas e eventos;
- SNMP e ICMP;
- integrações de ferramentas de monitoração;
- ITIL básico/intermediário e gestão de incidentes.

## Roteiro recomendado para Ryan

### Prioridade alta

1. `AZ-104 — Microsoft Azure Administrator`
   - principal certificação para Cloud Operations;
   - cobre VMs, rede, storage, identidade, backup e monitoramento.

2. `Azure Networking / AZ-700 fundamentals`
   - VPN, ExpressRoute, NSG, Load Balancer, Application Gateway e Virtual Networks.

3. `Kubernetes + AKS + Rancher`
   - requisito direto para Cloud Operations Pleno.

4. `Terraform / IaC`
   - aparece nas duas vagas Cloud.

5. `PowerShell + Azure CLI`
   - automação diária em Azure.

### Prioridade média

6. `Dynatrace Associate`
   - principal lacuna para Middleware/Observabilidade.

7. `Zabbix avançado + Grafana avançado`
   - Ryan já tem prática, mas deve elevar para nível corporativo: templates, triggers, discovery, preprocessing, dashboards executivos, alerting, variables e transformations.

8. `ITIL Foundation`
   - recorrente nas três vagas.

9. `Azure Monitor + Log Analytics + KQL`
   - essencial para operação e troubleshooting em Azure.

10. `Linux + Windows Server troubleshooting`
   - base das três posições.

### Diferenciais

- `AZ-500 — Azure Security Engineer`
- `AZ-305 — Azure Solutions Architect`
- `CKA` ou `CKAD`
- FinOps
- Inglês técnico/intermediário para entrevista e operação

## Melhor alinhamento atual

Mais alinhada ao histórico atual do Ryan:
- `ANALISTA DE MIDDLEWARE PL`

Mais estratégica para crescimento:
- `Engenheiro Cloud Operations Pleno`
- `ENGENHEIRO CLOUD OPERATIONS II`

## Resposta curta padrão

Quando responder a Ryan sobre essas vagas, priorizar:

```text
1. AZ-104
2. Kubernetes + AKS
3. Terraform
4. Dynatrace Associate
5. ITIL Foundation
```

Depois:

```text
6. AZ-700 / Azure Networking
7. Azure Monitor + KQL
8. PowerShell + Azure CLI
9. Zabbix/Grafana avançado
10. Inglês técnico
```
