#!/usr/bin/env bash
set -Eeuo pipefail
mkdir -p test-output
echo "EtherCraft TestLab v0.1 - Paper smoke test" > test-output/report.txt
if [[ ! "${PAPER_URL:-}" =~ ^https://(api\.papermc\.io|fill\.papermc\.io|papermc\.io|downloads\.papermc\.io)/ ]]; then
  echo "ERRO: URL deve ser HTTPS e de dominio oficial PaperMC." | tee -a test-output/report.txt
  exit 2
fi
if [[ ! "${PAPER_SHA256:-}" =~ ^[a-fA-F0-9]{64}$ ]]; then
  echo "ERRO: SHA-256 invalido." | tee -a test-output/report.txt
  exit 2
fi
mkdir -p test-output/server
cd test-output/server
curl --fail --location --silent --show-error --max-time 90 --output paper.jar "$PAPER_URL"
echo "${PAPER_SHA256}  paper.jar" | sha256sum -c -
printf 'eula=true\n' > eula.txt
cat > server.properties <<'EOF'
online-mode=true
server-port=25565
server-ip=127.0.0.1
max-players=1
view-distance=3
simulation-distance=3
enable-rcon=false
enable-query=false
motd=EtherCraft TestLab
EOF
# O servidor encerra ao receber 'stop' no stdin; timeout impede execucao persistente.
set +e
( sleep 100; echo stop ) | timeout --signal=TERM --kill-after=10s 135s java -Xms512M -Xmx2G -jar paper.jar nogui > ../console.log 2>&1
status=$?
set -e
cd ../..
if grep -Eq 'Done \([0-9.,]+s\)!|Done \(' test-output/console.log; then
  echo "PASS: Paper iniciou. Codigo do processo: $status" | tee -a test-output/report.txt
else
  echo "FAIL: Paper nao confirmou inicializacao. Codigo: $status" | tee -a test-output/report.txt
  tail -n 100 test-output/console.log | tee -a test-output/report.txt
  exit 1
fi
# Nao testar plugins ou conexoes aqui; resultado so confirma inicializacao basica.
