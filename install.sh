#!/usr/bin/env bash
# Instala estas skills no PC atual.
#   ./install.sh                 Antigravity (agy), Claude Code e, se instalado, Codex
#   ./install.sh agy             só Antigravity
#   ./install.sh claude          só Claude Code
#   ./install.sh codex           só Codex (~/.agents/skills; o agy também lê essa pasta)
#   ./install.sh atualizar       troca cópias antigas das skills por links (guarda as cópias em ~/.skills-backup)
#   ./install.sh maps            só o google-maps-scraper (baixa o binário)
#   ./install.sh conta2          cria o comando claude-work (segunda conta do Claude Code)
#   ./install.sh orquestrador    instala nova-conta e contas-status e cria o registro de contas
#   ./install.sh transcrever     cria o venv do Whisper (torch CPU) e o comando transcrever
# Usa links (no Windows, junctions): depois de um "git pull" as skills se atualizam sozinhas.
set -euo pipefail
AQUI="$(cd "$(dirname "$0")" && pwd)"
alvo="${1:-todos}"

windows() { case "$(uname -s)" in MINGW*|MSYS*) return 0 ;; *) return 1 ;; esac; }

# Link de pasta. No Git Bash, "ln -s" COPIA a pasta; por isso usa junction (sem precisar de admin).
liga() {  # alvo link
  if windows; then
    if [ -L "$2" ]; then rm "$2"; fi
    cmd //c mklink //J "$(cygpath -w "$2")" "$(cygpath -w "$1")" >/dev/null
  else
    ln -sfn "$1" "$2"
  fi
}

# Comando em ~/.local/bin. No Windows vira um atalho que chama o script do repositório.
atalho() {  # script nome
  if windows; then
    rm -f "$HOME/.local/bin/$2"
    printf '#!/usr/bin/env bash\nexec "%s" "$@"\n' "$1" > "$HOME/.local/bin/$2"
    chmod +x "$HOME/.local/bin/$2"
  else
    ln -sfn "$1" "$HOME/.local/bin/$2"
  fi
}

instala() {
  local destino="$1" atualizar="${2:-}" copias n s
  copias="$HOME/.skills-backup/$(date +%Y%m%d-%H%M%S)/$(basename "$(dirname "$destino")")"
  mkdir -p "$destino"
  for s in "$AQUI"/skills/*/; do
    n="$(basename "$s")"
    if [ -e "$destino/$n" ] && [ ! -L "$destino/$n" ]; then
      if [ -z "$atualizar" ]; then
        echo "pulei $n em $destino (já existe e não é link; use ./install.sh atualizar)"; continue
      fi
      mkdir -p "$copias"; mv "$destino/$n" "$copias/$n"
    fi
    liga "${s%/}" "$destino/$n"
  done
  # tira links que ficaram apontando para skills removidas do repositório
  for s in "$destino"/*; do
    if [ -L "$s" ] && [ ! -e "$s" ]; then
      case "$(readlink "$s")" in *dev-toolkit/skills/*|"$AQUI"/skills/*) rm "$s" ;; esac
    fi
  done
  echo "ok: $(ls "$destino" | wc -l) skills em $destino"
}

conta2() {
  mkdir -p "$HOME/.local/bin" "$HOME/.claude-work" "$HOME/.claude/skills"
  chmod 700 "$HOME/.claude-work"
  atalho "$AQUI/bin/claude-work" claude-work
  [ -e "$HOME/.claude-work/skills" ] || liga "$HOME/.claude/skills" "$HOME/.claude-work/skills"
  echo "ok: comando claude-work criado. Rode 'claude-work' e entre com a conta da empresa."
}

orquestrador() {
  mkdir -p "$HOME/.local/bin" "$HOME/.config/orquestrador"
  for c in nova-conta contas-status claude-pessoal; do atalho "$AQUI/bin/$c" "$c"; done
  [ -f "$HOME/.config/orquestrador/contas.json" ] || echo '{"contas": []}' > "$HOME/.config/orquestrador/contas.json"
  echo "ok: nova-conta, contas-status e claude-pessoal instalados. Adicione contas: nova-conta claude|agy NOME [livre|pessoal|empresa]"
}

transcrever() {
  local base="/mnt/dados"; [ -d "$base" ] || base="$HOME/.cache/dev-toolkit"
  local venv="${WHISPER_VENV:-$base/venvs/whisper}"
  export UV_CACHE_DIR="${UV_CACHE_DIR:-$base/uv-cache}"
  [ -x "$venv/bin/python" ] || [ -x "$venv/Scripts/python.exe" ] || uv venv "$venv" --python 3.12 -q
  local py="$venv/bin/python"; [ -x "$py" ] || py="$venv/Scripts/python.exe"
  uv pip install --python "$py" torch --index-url https://download.pytorch.org/whl/cpu
  uv pip install --python "$py" openai-whisper
  mkdir -p "$HOME/.local/bin"
  atalho "$AQUI/bin/transcrever" transcrever
  echo "ok: comando transcrever instalado (venv em $venv). O modelo baixa no primeiro uso."
}

case "$alvo" in
  agy|todos)    instala "$HOME/.gemini/config/skills" ;;&
  claude|todos) instala "$HOME/.claude/skills" ;;&
  codex)        instala "$HOME/.agents/skills" ;;
  todos)        if command -v codex >/dev/null; then instala "$HOME/.agents/skills"; fi ;;
  atualizar)    instala "$HOME/.gemini/config/skills" sim; instala "$HOME/.claude/skills" sim ;;
  maps)         "$AQUI/ferramentas/maps/instalar-scraper.sh" ;;
  conta2)       conta2 ;;
  orquestrador) orquestrador ;;
  transcrever)  transcrever ;;
esac
