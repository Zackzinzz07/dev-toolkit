# Índice de skills por função

Use para escolher a skill de cada tarefa e citá-la no pedido ao agente. Leia só o `SKILL.md` da que for usar.

**Processo de trabalho** vem do plugin `superpowers` (Claude Code e agy): `brainstorming` antes de criar, `writing-plans` e `executing-plans` para várias etapas, `test-driven-development`, `systematic-debugging` para bug, `verification-before-completion` antes de dizer pronto, `requesting-code-review` e `receiving-code-review`, `using-git-worktrees`, `finishing-a-development-branch`, `dispatching-parallel-agents` e `writing-skills`.

## Orquestrar e delegar

| Skill | Quando usar |
|---|---|
| [orquestrador](../../orquestrador/SKILL.md) | dividir tarefa grande entre contas e agentes |
| [agy-agents](../../agy-agents/SKILL.md) | mandar trabalho ao Antigravity |
| [subagent-orchestrator](../../subagent-orchestrator/SKILL.md) | orquestração dentro do agy (antiga; a orquestrador prevalece) |
| [multi-agent-patterns](../../multi-agent-patterns/SKILL.md) | desenhar um sistema de vários agentes |

## Pensar antes de fazer

| Skill | Quando usar |
|---|---|
| [grill-me](../../grill-me/SKILL.md) | ser questionado sobre um plano ou ideia |

## Git e entrega

| Skill | Quando usar |
|---|---|
| [github](../../github/SKILL.md) | issues, PRs e Actions com gh |
| [git-workflow-and-versioning](../../git-workflow-and-versioning/SKILL.md) | commits e branches |
| [ci-cd-and-automation](../../ci-cd-and-automation/SKILL.md) | montar pipeline |
| [deployment-procedures](../../deployment-procedures/SKILL.md) | publicar com segurança |
| [docker-expert](../../docker-expert/SKILL.md) | containers |

## Qualidade e depuração

| Skill | Quando usar |
|---|---|
| [code-review-and-quality](../../code-review-and-quality/SKILL.md) | revisar antes do merge |
| [lint-and-validate](../../lint-and-validate/SKILL.md) | lint e validação depois de mudar código |
| [debugging-and-error-recovery](../../debugging-and-error-recovery/SKILL.md) | achar a causa de um erro |
| [observability-and-instrumentation](../../observability-and-instrumentation/SKILL.md) | logs, métricas e alertas |

## Testar no navegador

| Skill | Quando usar |
|---|---|
| [playwright-skill](../../playwright-skill/SKILL.md) | automação e testes em Node, inclusive porta 9222 |
| [webapp-testing](../../webapp-testing/SKILL.md) | testes em Python |
| [browser-testing-with-devtools](../../browser-testing-with-devtools/SKILL.md) | inspecionar pelo DevTools |

## Segurança e privacidade

| Skill | Quando usar |
|---|---|
| [security-and-hardening](../../security-and-hardening/SKILL.md) | entrada de usuário, login e integrações |
| [api-security-best-practices](../../api-security-best-practices/SKILL.md) | proteger uma API |
| [vulnerability-scanner](../../vulnerability-scanner/SKILL.md) | procurar falhas |
| [privacy-by-design](../../privacy-by-design/SKILL.md) | app que coleta dado pessoal |
| [gdpr-data-handling](../../gdpr-data-handling/SKILL.md) | tratamento de dados pela GDPR |
| [legal-advisor](../../legal-advisor/SKILL.md) | política de privacidade e termos |

## Banco e API

| Skill | Quando usar |
|---|---|
| [postgresql](../../postgresql/SKILL.md) | desenhar schema Postgres |
| [database-design](../../database-design/SKILL.md) | decisões de banco |
| [sql-optimization-patterns](../../sql-optimization-patterns/SKILL.md) | query lenta |
| [api-design-principles](../../api-design-principles/SKILL.md) | desenhar API REST ou GraphQL |

## Python e Django

| Skill | Quando usar |
|---|---|
| [python-pro](../../python-pro/SKILL.md) | Python moderno |
| [python-patterns](../../python-patterns/SKILL.md) | escolhas de projeto |
| [python-testing-patterns](../../python-testing-patterns/SKILL.md) | pytest |
| [django-pro](../../django-pro/SKILL.md) | Django |
| [django-perf-review](../../django-perf-review/SKILL.md) | desempenho em Django |
| [django-access-review](../../django-access-review/SKILL.md) | permissões em Django |

## Interface e design

Direção visual: plugin `frontend-design`.

| Skill | Quando usar |
|---|---|
| [tailwind-design-system](../../tailwind-design-system/SKILL.md) | design system em Tailwind |
| [shadcn](../../shadcn/SKILL.md) | componentes shadcn/ui |
| [react-best-practices](../../react-best-practices/SKILL.md) | React e Next rápidos |
| [web-performance-optimization](../../web-performance-optimization/SKILL.md) | velocidade e Core Web Vitals |

## UX e acessibilidade

| Skill | Quando usar |
|---|---|
| [ux-audit](../../ux-audit/SKILL.md) | auditar telas |
| [ux-copy](../../ux-copy/SKILL.md) | textos de botão, erro e vazio |
| [ux-feedback](../../ux-feedback/SKILL.md) | carregamento, sucesso e erro |
| [wcag-audit-patterns](../../wcag-audit-patterns/SKILL.md) | acessibilidade WCAG |

## Landing, animação e 3D

| Skill | Quando usar |
|---|---|
| [landing-page-generator](../../landing-page-generator/SKILL.md) | landing em Next com Tailwind |
| [scroll-craft](../../scroll-craft/SKILL.md) | landing com rolagem cinematográfica |
| [animejs-animation](../../animejs-animation/SKILL.md) | animações com Anime.js |
| [threejs-skills](../../threejs-skills/SKILL.md) | cenas 3D |

## SEO

| Skill | Quando usar |
|---|---|
| [seo-audit](../../seo-audit/SKILL.md) | por que o site não aparece no Google e o que corrigir |
| [seo-technical](../../seo-technical/SKILL.md) | rastreio e indexação |
| [seo-fundamentals](../../seo-fundamentals/SKILL.md) | conceitos |
| [schema-markup](../../schema-markup/SKILL.md) | dados estruturados |

## Negócio e marketing

| Skill | Quando usar |
|---|---|
| [offers](../../offers/SKILL.md) | montar a oferta |
| [pricing-strategy](../../pricing-strategy/SKILL.md) | preço |
| [copywriting](../../copywriting/SKILL.md) | texto de venda |
| [cold-email](../../cold-email/SKILL.md) | e-mail de prospecção |
| [page-cro](../../page-cro/SKILL.md) | converter mais numa página |
| [form-cro](../../form-cro/SKILL.md) | formulários |
| [marketing-psychology](../../marketing-psychology/SKILL.md) | gatilhos de decisão |
| [sales-enablement](../../sales-enablement/SKILL.md) | material de vendas |
| [market-sizing-analysis](../../market-sizing-analysis/SKILL.md) | tamanho de mercado |
| [competitor-profiling](../../competitor-profiling/SKILL.md) | analisar concorrentes |
| [customer-research](../../customer-research/SKILL.md) | pesquisar clientes |

## Dados, vídeo e áudio

| Skill | Quando usar |
|---|---|
| [google-maps-leads](../../google-maps-leads/SKILL.md) | dados públicos de uma loja |
| [web-scraper](../../web-scraper/SKILL.md) | extrair dados de páginas |
| [google-flow](../../google-flow/SKILL.md) | gerar vídeo no Flow |
| [transcrever-audio](../../transcrever-audio/SKILL.md) | transcrever áudio no PC |
