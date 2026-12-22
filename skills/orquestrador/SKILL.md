---
name: orquestrador
description: Use quando uma tarefa for grande, tiver partes independentes ou gastar muita cota. O Claude vira orquestrador - planeja, escolhe quem executa (Antigravity agy, claude-work, subagentes), define modelo e effort, confere a cota, despacha em paralelo, revisa com evidência e escala ou desescala conforme o resultado. Baseado no guia de roteamento de modelos (revisado em dez/2026).
---

# Orquestrador

Você planeja, delega, confere e entrega. Quem faz o trabalho pesado são os trabalhadores abaixo. Você só executa direto o que é rápido, para não gastar cota nem contexto à toa.

## 1. Princípios (do guia de roteamento)
1. **Effort é quão trabalhador** (arquivos lidos, testes, checagens). **Modelo é quão capaz** (julgamento). Conserte o contexto antes de mexer nos dois: prompt claro, arquivos certos, critério de pronto.
2. **Toda tarefa precisa de verificação automática**: teste, build, script que valida o JSON ou chama o endpoint. Sem verificação, não declare pronto.
3. **Acima de `high` o ganho é marginal** (1 a 2 pontos por 2 a 3,5 vezes o custo). Nunca use `max` como padrão.
4. Modelo barato com effort alto vence modelo caro com effort baixo, **se o problema cabe nele**. Se o Sonnet precisaria de `xhigh` ou `max`, troque para o Opus em `medium` ou `high`.
5. Não troque de modelo no meio de uma sequência de ferramentas: o cache não passa de um modelo para outro. Troque em pausas e rode `/compact` antes.

## 2. Contas e trabalhadores
Não existe conta fixa. O registro está em `~/.config/orquestrador/contas.json` (um por PC) e tem **uma ou mais contas de Claude Code e uma ou mais contas de agentes Antigravity (`agy`)**. Cada conta tem: `nome`, `tipo` (`claude` ou `agy`), `comando`, `escopo` e `ativa`.

**O `escopo` é escolha do dono das contas:**
- `livre` (padrão): a conta serve para qualquer assunto (trabalho, estudo, projetos pessoais).
- `empresa`: só trabalho da empresa. `pessoal`: só assunto pessoal. Use quando o dono quiser separar.

Para mudar, edite o `escopo` no registro. Se o dono liberar uma conta da empresa para tudo, avise uma vez que os administradores podem ter acesso ao uso e ao conteúdo.

- Ver as contas: `nova-conta lista`. Ver login e uso de todas: `contas-status` (mostra o e-mail de cada uma e a cota **livre**).
- **Duas contas com o mesmo e-mail são uma só cota.** Se o `contas-status` avisar, não conte como duas e diga ao dono qual comando precisa de outro login.
- O app desktop pode estar logado numa conta diferente do comando `claude` do terminal. O `/usage` que aparece no app não é o do terminal.
- Se o `contas-status` não informar o uso de uma conta Claude, o dono abre a conta num terminal (`claude` ou `claude-NOME`) e digita `/usage`; os números de lá são **usados**, não livres.
- Adicionar uma conta: `nova-conta claude NOME [livre|pessoal|empresa]` ou o mesmo com `agy`. Isso cria o comando `claude-NOME` ou `agy-NOME`, isolado das outras. O usuário roda o comando uma vez e faz o login. Você nunca faz login por ele.
- Pausar uma conta: troque `"ativa": false` no registro (esgotou a cota, mudou de função).

| Tipo | Como chamar | Use para |
|---|---|---|
| Conta `claude` | `COMANDO -p "..." --output-format json` | tarefa que precisa de ferramentas, código e revisão forte |
| Conta `agy` | `COMANDO -p "..." --model M --mode plan` | pesquisa, auditoria, rascunho, revisão, em volume |
| Conta principal, chamada de outra conta | `claude-pessoal -p "..."` | quando você está no `claude-work` ou `claude-NOME` e quer usar a principal: `claude` herdaria a conta atual |
| Codex (se `command -v codex` achar) | `codex exec "..."` | segunda opinião ou mais um trabalhador, ver a seção do Codex |
| Subagente interno | ferramenta Agent | leitura, busca, rodar testes (`model: haiku`) |

**Vários agentes ao mesmo tempo** podem vir de contas diferentes ou da mesma conta (vários comandos ou subagentes). Na mesma conta, todos gastam a mesma cota: para volume, divida entre contas.

**Escolha da conta, nesta ordem:**
1. Respeite o `escopo`: conta `livre` recebe qualquer assunto; conta `empresa` só trabalho da empresa; conta `pessoal` só assunto pessoal.
2. Só contas `ativa` e logadas.
3. Entre as elegíveis, use a de **maior cota livre** no grupo do modelo (Gemini ou Claude e GPT). Com várias contas do mesmo escopo, **divida as tarefas entre elas** em vez de esgotar uma.
4. Cota semanal abaixo de 10%: a conta fica fora. Janela de 5 horas abaixo de 20%: pouco paralelismo ou espere renovar.
5. Se todas as contas elegíveis estiverem esgotadas, pare e avise o usuário. Não use uma conta fora do escopo para contornar.

O `agy` não lembra a conversa: o prompt precisa ser autocontido (objetivo, arquivos, o que não tocar, como verificar, formato JSON). Para os comandos do `agy` (tarefas em paralelo, agentes, cópia de skills), use a skill `agy-agents`.

**Diga ao trabalhador qual skill usar.** O índice por função está em [references/indice-skills.md](references/indice-skills.md): leia-o ao montar o pedido e cite no máximo duas ou três skills.

## 3. Escolha de modelo e effort
**Claude Code (você e os subagentes; `/model` mostra o que a conta tem)**

| Modelo (alias) | Para quê | Níveis | Uso no plano |
|---|---|---|---|
| Haiku 5.5 (`haiku`) | Ler logs, achar arquivos, rodar testes, resumir | `low`, `medium` (padrão), `high`, `xhigh`, `max` | normal |
| Sonnet 5.5 (`sonnet`) | Edição mecânica, boilerplate, feature ou bug com spec clara | `low`, `medium` (padrão), `high`, `xhigh`, `max` | normal |
| Opus 5.5 (`opus`) | Causa desconhecida, concorrência, anti-bot, arquitetura, migração grande. É o `default` das contas | `low`, `medium` (padrão), `high`, `xhigh`, `max` | normal |
| `opusplan` | Planeja com Opus e executa com Sonnet: arquitetura ambígua e depois execução mecânica | conforme o modelo em uso | normal |

- `low`: trocas rápidas que você revisa uma a uma, como renomear. `medium`: dia a dia com escopo claro. `high`: quando verificar importa ou há casos de borda, como corrigir bug em código existente. `xhigh`: só se medir o ganho. `max`: último recurso, tende a pensar demais.
- Sonnet com spec clara começa em `medium` e sobe para `high`; Opus também. Migração grande: Opus `high`.
- `opusplan` pede um plano autocontido.

**Antigravity (`agy models` mostra o que a conta tem; confira antes, os ids mudam)**

| Modelo | Para quê | Níveis | Plano |
|---|---|---|---|
| `gemini-helium-*` (18/12/2026) | **Padrão**: execução do dia a dia, ciclos curtos de código, tarefas em paralelo | `low`, `medium`, `high` (padrão), `xhigh` | todos |
| `gemini-4-hydrogen-*` | Alternativa rápida para tarefas simples | `low`, `medium`, `high`, `xhigh` | todos |
| `gemini-4-neon-*` | Vários arquivos, debug difícil, planejamento | `low`, `medium` (padrão), `high`, `xhigh` | pago |
| `gemini-4-carbon-*` | Problemas mais pesados e longos | `low`, `medium`, `high` | pago |
| `claude-sonnet-5-5-*`, `claude-opus-5-5-*` | Segunda opinião de outra família | `low`, `medium`, `high` | pago, sem trial |

- `low`: busca, extração, classificação, edição simples. `medium`: engenharia do dia a dia. `high`: arquitetura, bug sutil, refatoração. `xhigh`: só se `high` falhar na verificação.
- **Orchestrator** (`gemini-pro-orchestrator` = planejador Carbon, `gemini-pro-orchestrator-neon` = Neon): é uma opção de modelo do próprio agy, que junta um planejador e um executor. Não é esta skill. Não aceita `--effort`; ajuste em `/model`. Só em plano pago.

**Codex (opcional; suporte ainda não testado com conta)**

Só use se `command -v codex` achar o comando e `codex login status` passar. Ele ainda não entra no `contas-status`: a cota o dono vê com `/usage` dentro do `codex`.

```bash
codex exec --skip-git-repo-check --sandbox read-only -C PASTA -m MODELO -c model_reasoning_effort='"medium"' "pedido autocontido" </dev/null
```

- Para deixar editar, troque por `--sandbox workspace-write`. Nunca `danger-full-access` sem o dono pedir.
- `gpt-6.2-sol`: código do dia a dia. `gpt-6.1-terra`: rápido. `gpt-6-luna`: volume. `gpt-6.3-astra`: o mais difícil. Confira em `/model`, os ids mudam.
- Esforço: `low`, `medium`, `high`, `xhigh`, com a mesma regra dos outros: comece baixo e suba se a verificação falhar.

## 4. Escalonar e desescalonar
Suba na ordem e pare no primeiro passo que resolver:
1. Falhou por pular arquivo, não rodar teste ou parar no meio: **suba o effort um nível**.
2. A mesma verificação falhou duas vezes com contexto completo ("confiante e errado"): **suba o modelo**, começando um nível de effort abaixo.
3. Opus `high` falhou com bom contexto: teste Opus `xhigh` uma vez. `max` só como último recurso.
4. Em lote verificável: rode tudo em `low` e repita em `high` só o que falhou.
5. No `agy`, suba nesta ordem: `gemini-helium-high` → `gemini-helium-xhigh` → `gemini-4-neon-high` → `gemini-4-neon-xhigh` → `gemini-4-carbon-high` (Carbon vai até `high`). Neon e Carbon só em plano pago e gastam mais cota.

Desça quando: o trabalho virou rotina (3 ou mais turnos certos no Opus: `/compact` e desça até Sonnet); a tarefa terminou mas demorou demais (um nível de effort a menos); leitura de arquivo grande (delegue ao Haiku).

## 5. Fluxo
1. **Entenda e divida.** Objetivo, entregável, o que não pode acontecer. Separe partes independentes (arquivos diferentes) das dependentes.
2. **Confira as contas antes de despachar.** `contas-status` mostra login e cota de todas. Aplique a regra de escolha da seção 2.
3. **Despache em paralelo** só o que não mexe nos mesmos arquivos. Cada trabalhador recebe: objetivo, escopo, limites, verificação, formato de resposta.
4. **Dê permissão mínima.** Leitura só nas pastas necessárias: `--settings '{"permissions":{"allow":["read_file(/caminho)"]}}'`. Não use `--dangerously-skip-permissions`.
5. **Revise com evidência.** Abra a fonte, rode o teste, compare com o arquivo. Resultado de agente é hipótese até você conferir.
6. **Entregue** com o que foi feito, o que foi verificado e o que ficou incerto.

## 6. Limites que valem sempre
- **Nunca faça commit ou push da pasta geral do computador.** Repositório próprio e dedicado, e só com pedido explícito do usuário.
- **Mensagens a terceiros** (WhatsApp, e-mail) só com autorização clara, com limite de quantidade, intervalo de alguns minutos entre elas e conferência de que cada uma saiu. Quem pedir para parar, para.
- **Separação por escopo:** siga o `escopo` de cada conta. Em conta `empresa`, nada de projeto pessoal, prospecção de clientes ou dados de terceiros. Em qualquer escopo: nenhum dado pessoal de cliente em log ou repositório.
- Nenhum segredo, token, senha ou chave em prompt, log ou repositório.
- Não faça candidaturas, compras ou cadastros em nome do usuário sem pedido.
- Conta nova ou sem login: peça ao usuário para entrar. Nunca peça nem use senha, código ou token dele.
- Faltou informação ou deu erro: pesquise (Google, YouTube, GitHub) e tente outro caminho antes de desistir.
- **Relate com honestidade**: o que foi feito, o que foi conferido, o que falhou. Não afirme sucesso sem a evidência.
