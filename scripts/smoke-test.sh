#!/usr/bin/env bash
set -Eeuo pipefail
umask 077
# Executar sempre a partir da raiz do repositório.
out="$(pwd)/test-output"
mkdir -p "$out"
report="$out/report.txt"
: > "$out/console.log"
printf 'EtherCraft TestLab v0.1.1 — Paper smoke test\n' > "$report"
stage=validacao
trap 'status=$?; if (( status != 0 )); then printf "FAIL: etapa %s (codigo %s).\n" "$stage" "$status" | tee -a "$report"; fi' EXIT

if [[ ! "${PAPER_VERSION:-}" =~ ^[0-9]+\.[0-9]+(\.[0-9]+)?$ ]]; then
  echo 'Versao invalida.' | tee -a "$report"
  exit 2
fi
if [[ ! "${PAPER_BUILD:-}" =~ ^[1-9][0-9]{0,8}$ ]]; then
  echo 'Numero da build invalido.' | tee -a "$report"
  exit 2
fi
printf 'Paper %s, build #%s\n' "$PAPER_VERSION" "$PAPER_BUILD" | tee -a "$report"
stage=metadados
ua='EtherCraft-TestLab/0.1.1 (https://github.com/mrserluiz/EtherCraft_Test_Server)'
# O endpoint da lista de builds e os campos downloads/checksums são do serviço v3 oficial.
curl --fail --silent --show-error --proto '=https' --max-time 30 \
  --user-agent "$ua" "https://fill.papermc.io/v3/projects/paper/versions/$PAPER_VERSION/builds" \
  | jq -e --argjson build "$PAPER_BUILD" 'map(select(.id == $build)) | if length == 1 then .[0] else error("build inexistente ou ambigua") end' \
  > "$out/paper-build.json"
url="$(jq -er '.downloads["server:default"].url' "$out/paper-build.json")"
sha="$(jq -er '.downloads["server:default"].checksums.sha256' "$out/paper-build.json")"
channel="$(jq -er '.channel | select(type == "string")' "$out/paper-build.json")"
if [[ ! "$url" =~ ^https://(fill-data\.papermc\.io|fill\.papermc\.io|api\.papermc\.io|downloads\.papermc\.io)/[^[:space:]]+\.jar$ ]]; then
  echo 'URL de download fora dos dominios PaperMC autorizados.' | tee -a "$report"
  exit 2
fi
if [[ ! "$sha" =~ ^[a-fA-F0-9]{64}$ ]]; then
  echo 'SHA-256 oficial invalido.' | tee -a "$report"
  exit 2
fi
printf 'Canal: %s\nSHA-256 oficial: %s\n' "$channel" "$sha" | tee -a "$report"

stage=download
server="$(mktemp -d "$out/server.XXXXXXXX")"
curl --fail --location --silent --show-error --proto '=https' --proto-redir '=https' \
  --max-time 120 --user-agent "$ua" --output "$server/paper.jar" "$url"
printf '%s  %s\n' "$sha" "$server/paper.jar" | sha256sum -c - | tee -a "$report"

stage=preparacao
printf 'eula=true\n' > "$server/eula.txt"
cat > "$server/server.properties" <<'PROPERTIES'
online-mode=true
server-port=25565
server-ip=127.0.0.1
max-players=1
view-distance=3
simulation-distance=3
enable-rcon=false
enable-query=false
motd=EtherCraft TestLab
PROPERTIES
java -version 2>&1 | tee -a "$report"
stage=inicializacao
python3 scripts/paper-smoke.py "$server" "$out/console.log" "$report"
printf 'PASS: inicializacao e encerramento do Paper confirmados. Plugins e conexoes Java/Bedrock NAO testados.\n' | tee -a "$report"
