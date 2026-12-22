# dev-toolkit

## 1. O que é e para quem

Repositório público (`https://github.com/Zackzinzz07/dev-toolkit`) com ferramentas de trabalho para usar em qualquer computador. Reúne as skills do Antigravity (`agy`) e do Claude Code, o scraper do Google Maps para montar landing pages e os comandos para gerenciar várias contas isoladas.

- **Projeto:** kit de ferramentas de desenvolvimento reutilizável: skills, orquestrador de agentes, scripts de contas e utilitários.
- **Ambientes testados:** Linux (Ubuntu) e Windows 11 (Git Bash e PowerShell).
- **Público deste documento:** o Claude de qualquer computador onde o kit for instalado e o dono do projeto. O Claude deve ler e entender tudo antes de agir e só executar a instalação com aprovação do dono.

---

## 2. O que tem aqui

- **`skills/` (Skills):**
  - 64 skills para Claude Code e Antigravity (`agy`), nas áreas de Django, front-end, marketing, SEO, privacidade, Git e trabalho em equipe. Índice por função: `skills/orquestrador/references/indice-skills.md`.
  - Inclui as skills `orquestrador` e `google-flow`.
  - Ficam instaladas via links em pastas locais (`~/.gemini/config/skills` e `~/.claude/skills`). Elas não acompanham a conta na nuvem.
  - Skills de terceiros continuam sob a licença dos autores; nem todas trazem o arquivo de licença na pasta. O `LICENSE` (MIT) da raiz vale só para o conteúdo próprio: `agy-agents`, `orquestrador`, `google-flow`, `google-maps-leads`, `transcrever-audio`, scripts, ferramentas e documentos.
  - Processo de trabalho (planejar, TDD, depurar, revisar) vem do plugin `superpowers`, não daqui. Claude Code: seção 9. No `agy`: `agy plugin import claude`.
- **Orquestrador (`orquestrador`):**
  - Skill que utiliza o registro local de contas em `~/.config/orquestrador/contas.json`, operando com uma ou mais contas do Claude Code e do `agy`.
- **Scraper do Maps (`ferramentas/maps/`):**
  - Usa o `google-maps-scraper` para extrair dados públicos e montar landing pages.
  - `buscar-lojas.sh "Loja Cidade"`: busca dados públicos de uma loja no Google Maps.
  - `para-landing.py`: converte os dados encontrados nos campos da landing page (nome, endereço, CEP, telefone, site, mapa, horário, fotos).
- **`agy-agents` (`skills/agy-agents`):** skill para o Claude delegar trabalho ao Antigravity (`agy`) e revisar o resultado. O script `scripts/agy_tool.py` roda uma tarefa (`run`) ou várias em paralelo (`parallel`), cria agentes (`new-agent`), copia skills para o agy (`sync-skill`) e lista o que existe (`list`). Tem também a tabela de modelos e níveis de effort.
- **Contas (`bin/`):**
  - `bin/nova-conta`: adiciona contas isoladas do Claude Code ou do `agy`.
  - `bin/contas-status`: mostra o status de login e a cota de todas as contas registradas.
  - `bin/claude-work`: executa o Claude Code com a conta empresarial, isolada da conta pessoal na pasta `~/.claude-work`.
- **Transcrição local de áudio (`ferramentas/transcrever/`):**
  - Transcreve áudios localmente com Whisper em CPU (sem nuvem e sem chave de API), usando o modelo `large-v3-turbo` e idioma `pt` por padrão.
  - `bin/transcrever`: wrapper em bash que executa `ferramentas/transcrever/transcrever.py` no venv do Whisper; aceita arquivos ou `--ultimos N` (de `~/Transferências` ou `~/Downloads`), além de `--modelo`, `--idioma` e `--saida`.
  - Acompanha a skill `transcrever-audio` (`skills/transcrever-audio`).

---

### Codex (opcional, ainda não testado com conta)

Quem usa o Codex CLI pode ligar as mesmas skills e deixar a `orquestrador` delegar a ele:

```bash
./install.sh codex     # liga as skills em ~/.agents/skills
bin/testar-codex       # relatório do que funciona (2 pedidos curtos, só leitura)
```

O `agy` também lê `~/.agents/skills`: quem usa os dois pode ver as skills repetidas nele. Ainda não há `nova-conta` nem cota do Codex no `contas-status`. Se algo falhar, abra uma issue com o relatório.

---

## 3. Instalação passo a passo no Linux e no Windows (Git Bash)

`install.sh` e os scripts em `bin/` são escritos em bash.
- **No Linux (Ubuntu):** rode os comandos no terminal bash.
- **No Windows 11:** rode todos os comandos pelo **Git Bash** (não pelo PowerShell).
- **Pré-requisitos:** `git`, `bash`, `python3`, `curl`, o Claude Code (`claude`) e, para o Antigravity, o `agy`. Os comandos ficam em `~/.local/bin`, que precisa estar no `PATH` (confira com `echo $PATH`).
- **Regra obrigatória:** o Claude do computador do trabalho precisa pedir aprovação do dono antes de iniciar.

### Passo 1: Clonar o repositório e entrar na pasta
```bash
git clone https://github.com/Zackzinzz07/dev-toolkit.git
cd dev-toolkit
```
- **Verificação:** `ls` deve mostrar `install.sh`, `skills/`, `ferramentas/maps/` e `bin/`.

### Passo 2: Instalar as skills no Antigravity e no Claude Code
```bash
./install.sh
```
- **Verificação:** `ls ~/.claude/skills | wc -l` e `ls ~/.gemini/config/skills | wc -l` devem mostrar pelo menos 60.
- **"pulei X":** a skill já existe como pasta comum (cópia) e não recebe o `git pull`. Para trocar as cópias por links, rode `./install.sh atualizar`; as cópias antigas vão para `~/.skills-backup/`. Confira antes se você editou alguma delas.

### Passo 3: Instalar o scraper do Google Maps
```bash
./install.sh maps
```
- **Verificação:** `ls -la ferramentas/maps/gmaps-scraper` deve mostrar um arquivo de ~76 MB. No Windows o arquivo se chama `gmaps-scraper.exe`: o script escolhe sozinho o binário do sistema (Windows, Linux ou macOS).

### Passo 4: Criar o comando da conta empresarial (`claude-work`)
```bash
./install.sh conta2
```
- **Verificação:** `command -v claude-work` deve mostrar o caminho em `~/.local/bin`. Depois rode `claude-work` e entre com a conta da empresa.

### Passo 5: Instalar os comandos do orquestrador
```bash
./install.sh orquestrador
```
- **Verificação:** `command -v nova-conta contas-status` deve listar os dois.

### Passo 6: Adicionar as contas isoladas
```bash
nova-conta claude work empresa   # conta do Claude Code separada para a empresa
nova-conta agy outra             # conta do Antigravity, escopo livre (padrão)
```
- **Verificação:** `nova-conta lista` mostra as contas registradas e `contas-status` mostra login e cota. Cada conta nova exige que o dono rode o comando dela (`claude-NOME` ou `agy-NOME`) e faça o login.

### Passo 7: Instalar o comando de transcrição local (`transcrever`)
```bash
./install.sh transcrever
```
- **Pré-requisitos:** `uv`, Python 3.12 (usado por `uv venv --python 3.12`) e `ffmpeg` (para os formatos de áudio). O script cria o venv com `torch` (CPU) e `openai-whisper` e cria o link `~/.local/bin/transcrever`.
- **Caminhos padrão e variáveis de ambiente:** a base é `/mnt/dados`, ou `~/.cache/dev-toolkit` se essa pasta não existir: `WHISPER_VENV` = `<base>/venvs/whisper`, `UV_CACHE_DIR` = `<base>/uv-cache` e `XDG_CACHE_HOME` = `<base>/cache` (os modelos vão para `WHISPER_CACHE`, padrão `$XDG_CACHE_HOME/whisper`). O modelo padrão também pode ser alterado por `WHISPER_MODELO`. No Windows, o wrapper usa `Scripts/python.exe` do venv (pelo Git Bash; instalação ainda não testada lá).
- **Verificação:** `command -v transcrever` deve mostrar o caminho em `~/.local/bin` e `transcrever --help` deve exibir as opções. O modelo é baixado no primeiro uso.

### Atualização futura
```bash
git pull
```
- **Verificação:** skills instaladas como link (junction no Windows) se atualizam sozinhas com o `git pull`. Instalações feitas no Windows antes de 21/12/2026 são cópias: rode `./install.sh atualizar` uma vez.

---

## 4. Como funcionam as várias contas

- **Isolamento:** é possível ter várias contas do Claude Code e várias do Antigravity (`agy`), cada uma isolada da outra. As skills ficam nas pastas locais da máquina e não acompanham a conta.
- **`claude-work` (`bin/claude-work`):** atalho criado por `./install.sh conta2` para abrir o Claude Code na conta empresarial, mantendo os dados isolados em `~/.claude-work`.
- **`nova-conta` (`bin/nova-conta`):** `nova-conta claude|agy NOME [livre|pessoal|empresa]` cria o comando `claude-NOME` ou `agy-NOME`, isolado das outras contas, e registra a conta. `nova-conta lista` mostra todas.
- **`claude-pessoal` (`bin/claude-pessoal`):** abre a conta principal mesmo de dentro de outra conta; instalado por `./install.sh orquestrador`.
- **`contas-status` (`bin/contas-status`):** mostra o e-mail de cada conta Claude, a cota livre (sessão e semana) e a cota de cada agy, e avisa quando dois comandos usam a mesma conta.
- **Registro (`~/.config/orquestrador/contas.json`):** um arquivo por PC. Cada conta tem `nome`, `tipo` (`claude` ou `agy`), `comando`, `escopo`, `config` e `ativa` (`false` pausa a conta, por exemplo quando a cota da semana acabou).
- **Escopo (escolha de cada um):**
  - `livre` (padrão): a conta serve para qualquer assunto.
  - `empresa`: só trabalho da empresa. `pessoal`: só assunto pessoal.
  - Numa conta da empresa, os administradores podem ter acesso ao uso e ao conteúdo.

## 5. Como o orquestrador escolhe conta, modelo e effort

- **Conta:** respeita o escopo (`livre` aceita tudo; `empresa` e `pessoal` separam); usa só contas ativas e logadas; entre as elegíveis, a de maior cota livre, dividindo o trabalho entre elas. Semana abaixo de 10%: a conta fica fora. Janela de 5 horas abaixo de 20%: menos paralelismo. Se todas as do escopo esgotarem, para e avisa o dono.
- **Modelo no Claude Code:** Haiku 5.5 para ler e buscar, Sonnet 5.5 para tarefa com spec clara, Opus 5.5 para problema ambíguo.
- **Modelo no agy:** `gemini-helium-*` é o padrão. `gemini-4-neon-*` e `gemini-4-carbon-*` entram quando o Helium falhar na verificação; Claude no agy serve de segunda opinião.
- **Effort:** `medium` por padrão. Sobe um nível se pulou arquivo ou teste; sobe de modelo se errou com confiança tendo todo o contexto; desce quando o trabalho vira rotina. Nunca `max` como padrão.
- **Tabelas completas:** `skills/orquestrador/SKILL.md`. Os ids de modelo mudam: confira com `agy models` e `/model`.

---

## 6. Regras de segurança e limites

- **Aprovação prévia:** o Claude do computador do trabalho só pode instalar após aprovação do dono.
- **Separação de dados:** opcional, definida pelo `escopo` de cada conta.
- **Sem chaves no repositório:** nunca colocar chaves de API no `dev-toolkit`, ainda mais agora que o repositório é público.
- **Google Flow:** ignorar qualquer repositório ou servidor MCP de Flow de terceiros. O Flow é operado só pelo Chrome do dono, já logado, por um conector restrito (seção 10).
- **Limites do scraper do Google Maps (`ferramentas/maps/`):**
  - Usar somente com lojas que já são lead.
  - Limite máximo de **15 lojas por rodada**.
  - Risco: o Google pode bloquear o IP ou a conta. A alternativa segura é a Places API oficial.
- **Licenças:** manter a licença original de terceiros dentro da pasta de cada skill em `skills/`; antes de copiar uma skill nova, conferir se ela pode ser redistribuída.

---

## 7. Problemas comuns

- **Skills não aparecem em um PC novo ou após trocar de conta:** as skills não sincronizam pela conta; ficam em `~/.gemini/config/skills` e `~/.claude/skills`. Rode `./install.sh` na máquina local.
- **Erro ao rodar `install.sh` ou scripts de `bin/` no Windows 11:** os scripts são em bash. Execute sempre pelo **Git Bash**.
- **Bloqueio de IP ou de conta pelo Google ao buscar lojas:** causado pelo uso do `google-maps-scraper`. Respeite o teto de 15 lojas (que já sejam lead) por rodada ou migre para a Places API oficial.
- **Outros erros de instalação, permissão ou autenticação:** a confirmar.

---

## 8. O que ainda precisa de login ou ação manual do dono

- **Aprovar a instalação:** autorizar o Claude do computador do trabalho a rodar os comandos do `./install.sh`.
- **Acesso ao GitHub:** o clone por HTTPS não precisa de login, porque o repositório é público. Só quem for enviar alterações (`git push`) precisa estar autenticado como dono do repositório.
- **Login nas contas do Claude Code e do Antigravity (`agy`):** autenticar manualmente cada conta isolada criada com `nova-conta` e a conta empresarial em `claude-work`, conferindo depois com `contas-status` (fluxo exato de login de cada CLI: a confirmar).
- **Login no Google Chrome para o Google Flow:** deixar a conta do dono já logada no Chrome antes de usar a skill `google-flow`.
- **Demais ações manuais pendentes:** a confirmar.

---

## 9. Plugins do Claude Code

Plugins ficam por conta (`~/.claude` e `~/.claude-NOME`). Instalar em cada conta, com o marketplace oficial `claude-plugins-official`:

| Plugin | Para que serve |
|---|---|
| `superpowers` | fluxos de trabalho: planejar, depurar, revisar, TDD |
| `code-review` | revisão de código |
| `frontend-design` | design de interface com critério estético |
| `security-guidance` | revisão de segurança automática dos commits |
| `claude-md-management` | manter o CLAUDE.md |
| `skill-creator` | criar e testar skills |
| `context7` | documentação de bibliotecas atualizada |
| `playwright` | automação de navegador |
| `chrome-devtools-mcp` | controle do Chrome (usado no conector do Flow, seção 10) |

```bash
for p in superpowers code-review frontend-design security-guidance claude-md-management skill-creator context7 playwright chrome-devtools-mcp; do
  claude plugin install "$p@claude-plugins-official" --scope user
done
```
Para uma conta isolada, rode antes `export CLAUDE_CONFIG_DIR=~/.claude-NOME` (ou use o comando da conta). Os plugins `figma` e `engineering` vêm da sincronização do claude.ai e aparecem sozinhos conforme a conta. Confira com `claude plugin list`. O `chrome-devtools-mcp` e o `playwright` controlam navegador: confira se a empresa permite.

## 9b. Skills que vêm de outros repositórios

| Skill | Origem | Licença | Situação |
|---|---|---|---|
| `agy-agents` | já está em `skills/agy-agents` deste repositório | própria | instalada pelo `./install.sh` |
| `grill-me` | `mattpocock/skills`, pasta `skills/productivity` (commit 5863806) | MIT | **instalada** em `skills/`, com o `grilling` junto em uma só skill |
| `scroll-craft` | `nateherkai/scroll-craft`, plugin `nateherk-design` (commit 75d81f7, 30/09/2026; a tag v0.3.1 **não existe**) | MIT | **instalada** em `skills/`. Diagnóstico (`node scripts/doctor.mjs`) passou no Linux; precisa de Node, ffmpeg completo e Chrome, e do `playwright-core` só para a verificação visual. **Não usar `scripts/kie.mjs` com material confidencial** |
| `reverse-engineer-anything` | `morluto/rea` | MIT | só com necessidade real (seção 11) |

Regra: clonar numa pasta nova, ler o conteúdo antes de copiar e copiar só a pasta da skill mais o `LICENSE`.

## 10. Flow pelo Chrome do dono (conector restrito)

Os agentes mexem no Flow usando o Chrome do dono, já logado, por um conector que só alcança `flow.google.com`, `labs.google`, o login do Google e arquivos de apoio do Google. Registrar no Linux:
```bash
URLS=(--allowedUrlPattern 'https://flow.google.com/*' --allowedUrlPattern 'https://labs.google/*' --allowedUrlPattern 'https://accounts.google.com/*' --allowedUrlPattern 'https://*.gstatic.com/*' --allowedUrlPattern 'https://*.googleusercontent.com/*' --allowedUrlPattern 'https://*.googleapis.com/*' --allowedUrlPattern 'https://www.google.com/recaptcha/*')
claude mcp add --scope user flow-chrome -- npx -y chrome-devtools-mcp@1.11.0 --autoConnect --usageStatistics=false --redactNetworkHeaders=true "${URLS[@]}"
agy mcp add flow-chrome npx -y chrome-devtools-mcp@1.11.0 --autoConnect --usageStatistics=false --redactNetworkHeaders=true "${URLS[@]}"
# Chrome inteiro (sem trava de endereço): o agente precisa dizer o que vai fazer e esperar a sua permissão
claude mcp add --scope user chrome-live -- npx -y chrome-devtools-mcp@1.11.0 --autoConnect --usageStatistics=false --redactNetworkHeaders=true
agy mcp add chrome-live npx -y chrome-devtools-mcp@1.11.0 --autoConnect --usageStatistics=false --redactNetworkHeaders=true
```
No Windows: a forma com `cmd /c` e `MSYS_NO_PATHCONV=1` é **a confirmar**. O dono precisa abrir o Chrome, ativar a depuração remota em `chrome://inspect/#remote-debugging` e aceitar o aviso de permissão a cada conexão. Não usar `about:blank` na lista: o chrome-devtools-mcp 1.11.0 rejeita ("Failed to construct URLPattern") e o servidor não sobe. **Ainda não foi testado** se o bloqueio de endereços vale para abas já abertas. Cada segundo de vídeo custa cerca de 3 créditos, e a skill `google-flow` manda perguntar antes de passar de 150 créditos.

**Antes de usar o navegador, sempre:** diga ao usuário o que vai fazer, em quais sites e o que pode mudar (enviar, comprar, apagar), e **espere ele permitir**. Se o plano mudar, pergunte de novo. Sem resposta é não.

O `chrome-live` alcança todas as abas, inclusive e-mail, mensagens e banco. A regra acima é uma instrução para o agente, não uma trava técnica: se a empresa não permitir, não registre o `chrome-live`.

## 11. Ferramentas externas avaliadas (não vêm instaladas)

- **REA (`rea-agents`, repositório `morluto/rea`):** ferramenta de engenharia reversa (~190 MB, um único mantenedor, projeto de 7 meses). Veredito da pesquisa: **instalar só com cuidados e só se houver uso real**. Não tem script de instalação, mas o `setup` altera `~/.claude.json` e a configuração do agy, e o servidor tem poder de executar código. Fixar a versão 6.9.0, rodar o `--dry-run` antes, fazer backup, não usar `--yes` sem ler o plano e, de preferência, instalar em ambiente isolado. A pesquisa não leu o código-fonte nem confirmou que não há telemetria, e o número de estrelas (468 mil em 7 meses) é atípico e não foi verificado. Confirmar com a empresa se engenharia reversa é permitida.
- **`grill-me` (`mattpocock/skills`): instalar.** Mantenedor conhecido (conta de 2017, educador de TypeScript), licença MIT, commit de 18/11/2026. É só texto de prompt, sem script, sem instalação automática e sem tocar em configuração. Único cuidado: sessões muito longas gastam contexto e cota. Fixar uma tag ou commit se quiser controle.
- **`scroll-craft` (`nateherkai/scroll-craft`): instalar com cuidados.** MIT, mantido por uma conta individual de 10 meses, 5,2 mil estrelas, último commit de 30/09/2026 (v0.3.1). Não tem `postinstall` e não altera configuração do Claude. Cuidados: fixar o commit 75d81f7 em vez de seguir a `main` (a tag `v0.3.1` não existe); **não usar o `kie.mjs`** com material confidencial, porque ele envia imagens e prompts para um serviço externo (kie.ai) e procura arquivos `.env` para achar a chave `KIE_AI_API_KEY`; não deixar `.env` com segredos da empresa na pasta de trabalho; instalar FFmpeg e navegadores pelo gerenciador do sistema. A skill manda o agente rodar utilitários Node e ferramentas locais com os seus privilégios. Pesquisa feita pelo `agy` e **não verificada por mim linha a linha**.

## 12. Prompt de instalação para o Claude do trabalho

Em `docs/prompt-instalacao.md` está o prompt revisado para outro Claude configurar o ambiente com aprovação do dono, bloco por bloco. As regras específicas do projeto da empresa **não** estão no repositório: o dono deve fornecê-las na própria conta empresarial.

## 13. Estudos

- `docs/analise-portfolio-fojcik.md`: como um portfólio com 3D e muitas animações foi feito (Astro, Three.js com WebGPU, Lenis, Anime.js), três efeitos explicados com código próprio e como aproveitar para um catálogo de joias leve no celular.
