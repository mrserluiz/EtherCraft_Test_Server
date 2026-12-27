"""Short, isolated QA of Paper/Geyser/Floodgate; no production data."""
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.request
import urllib.error
from pathlib import Path
from urllib.parse import urlparse
import yaml

os.umask(0o077)
ROOT = Path.cwd()
OUT = ROOT / 'test-output'
OUT.mkdir(exist_ok=True)
REPORT = OUT / 'crossplay-report.txt'
LOG = OUT / 'crossplay-console.log'
UA = 'EtherCraft-TestLab/0.2 (https://github.com/mrserluiz/EtherCraft_Test_Server)'
PAPER_SHA = 'c96f71504de828fc0faa5999668722d7b9c895959880eb29661a35916200ca8f'
IMAGE = 'ghcr.io/playit-cloud/playit-agent@sha256:aa410c5bc0df8228d32c41adcd20572e9702ba08fcabf55b40aeafac5c1d0958'
SECRETS = ('PLAYIT_AGENT_SECRET', 'TESTLAB_NETHERNET_CONFIG', 'TESTLAB_JAVA_PLAYER', 'TESTLAB_BEDROCK_PLAYER')
READY = re.compile(r'\bDone \([0-9.,]+s\)! For help')
GEYSER_READY = re.compile(r'\[Geyser-Spigot\].*Done \([0-9.,]+s\)!')
FATAL = re.compile(r'\b(?:ERROR|FATAL)\]:|Failed to start the minecraft server|Exception in server tick loop', re.I)
CLEAN_ENV = {key: value for key, value in os.environ.items() if key not in SECRETS}


def note(text):
    print(text, flush=True)
    with REPORT.open('a', encoding='utf-8') as f:
        f.write(text + '\n')


def get(url):
    req = urllib.request.Request(url, headers={'User-Agent': UA})
    response = urllib.request.urlopen(req, timeout=90)
    if urlparse(response.geturl()).scheme != 'https':
        response.close()
        raise RuntimeError('Redirecionamento inseguro')
    return response


def json_get(url):
    with get(url) as f:
        return json.load(f)


def jar(url, sha, dest):
    if not re.fullmatch(r'[a-f0-9]{64}', sha):
        raise RuntimeError('SHA-256 inválido')
    h = hashlib.sha256()
    with get(url) as inp, dest.open('wb') as out:
        while True:
            data = inp.read(65536)
            if not data:
                break
            h.update(data)
            out.write(data)
    if h.hexdigest() != sha:
        dest.unlink(missing_ok=True)
        raise RuntimeError('SHA-256 divergente')


def plugin(project, version, build, dest):
    # Resolve the exact build from the published version rather than assuming the source version equals the release label.
    root = f'https://download.geysermc.org/v2/projects/{project}'
    candidates = [version, 'latest']
    try:
        variants = json_get(root).get('versions', [])
        candidates += [v for v in variants[-6:] if isinstance(v, str)]
    except Exception:
        pass
    for candidate in dict.fromkeys(candidates):
        base = f'{root}/versions/{candidate}/builds/{build}'
        try:
            data = json_get(base)
        except urllib.error.HTTPError as error:
            if error.code == 404:
                continue
            raise RuntimeError(f'{project} build #{build}: HTTP {error.code} nos metadados oficiais.') from None
        if data.get('build') != build:
            continue
        downloads = data.get('downloads', {})
        download = downloads.get('spigot')
        if not download:
            raise RuntimeError(f'{project} build #{build}: download Spigot ausente nos metadados.')
        sha = download['sha256']
        jar(base + '/downloads/spigot', sha, dest)
        note(f'{project} build #{build}: SHA-256 oficial verificado ({sha}).')
        return
    raise RuntimeError(f'{project} build #{build}: não encontrada na API oficial.')


def prep(server, mode):
    builds = json_get('https://fill.papermc.io/v3/projects/paper/versions/26.4.1/builds')
    build = next(b for b in builds if b['id'] == 91)
    data = build['downloads']['server:default']
    if data['checksums']['sha256'] != PAPER_SHA or urlparse(data['url']).hostname != 'fill-data.papermc.io':
        raise RuntimeError('Metadados Paper divergentes')
    jar(data['url'], PAPER_SHA, server / 'paper.jar')
    note('Paper 26.4.1 #91: SHA-256 verificado.')
    plugins = server / 'plugins'
    plugins.mkdir()
    plugin('geyser', '2.13.0-SNAPSHOT', 1358, plugins / 'Geyser-Spigot.jar')
    plugin('floodgate', '2.2.5-SNAPSHOT', 143, plugins / 'floodgate-spigot.jar')
    (server / 'eula.txt').write_text('eula=true\n')
    (server / 'server.properties').write_text(
        'online-mode=true\nwhite-list=true\nenforce-whitelist=true\n'
        'server-ip=127.0.0.1\nserver-port=25565\nmax-players=2\n'
        'level-name=testlab-world\nview-distance=5\nsimulation-distance=4\n'
        'gamemode=creative\nforce-gamemode=true\ndifficulty=peaceful\n'
        'enable-rcon=false\nenable-query=false\nenforce-secure-profile=false\n'
        'motd=EtherCraft TestLab - Crossplay QA\n')
    (server / 'whitelist.json').write_text('[]\n')
    (server / 'ops.json').write_text('[]\n')
    # Version 12 config schema of the pinned Geyser build.
    cfg = {
        'config-version': 12,
        'bedrock': {'address': '0.0.0.0', 'port': 19132, 'transport': 'nethernet',
                    'webrtc-port': 0, 'clone-remote-port': False,
                    'signaling': {'mode': 'builtin', 'stun-discovery': False,
                                  'advertise-addresses': []}},
        'java': {'auth-type': 'floodgate'},
        'log-player-ip-addresses': False,
        'saved-user-logins': [],
        'debug-mode': False,
    }
    if mode == 'session':
        # Copy only the Bedrock settings provided by the dedicated Playit NetherNet tunnel.
        # The secret snippet is never emitted, logged, committed or uploaded.
        try:
            given = yaml.safe_load(os.environ['TESTLAB_NETHERNET_CONFIG'])
            bedrock = given['bedrock']
            allowed = {'address', 'port', 'transport', 'webrtc-port', 'clone-remote-port', 'signaling', 'advertise-addresses'}
            if set(bedrock) - allowed:
                raise ValueError()
            signaling = bedrock['signaling']
            if signaling['mode'] != 'nxs' or not signaling['nxs']['token']:
                raise ValueError()
            endpoint = urlparse(signaling['nxs']['endpoint'])
            if endpoint.scheme != 'https' or not endpoint.hostname or not (
                endpoint.hostname == 'playit.gg' or endpoint.hostname.endswith('.playit.gg')
                or endpoint.hostname == 'ply.gg' or endpoint.hostname.endswith('.ply.gg')
            ):
                raise ValueError()
            if int(bedrock['port']) != 19132 or bedrock.get('transport') != 'nethernet':
                raise ValueError()
            cfg['bedrock'].update(bedrock)
            cfg['bedrock']['address'] = '0.0.0.0'
            cfg['bedrock']['clone-remote-port'] = False
        except Exception:
            raise RuntimeError('Configuração NetherNet inválida; use o trecho oficial do túnel dedicado.') from None
    folder = plugins / 'Geyser-Spigot'
    folder.mkdir()
    (folder / 'config.yml').write_text(yaml.safe_dump(cfg, sort_keys=False), encoding='utf-8')


def readlog():
    return LOG.read_text(encoding='utf-8', errors='replace')


def wait_for(proc, predicate, seconds):
    end = time.monotonic() + seconds
    while time.monotonic() < end:
        if proc.poll() is not None:
            return False
        if predicate():
            return True
        time.sleep(1)
    return False


def command(proc, text):
    proc.stdin.write(text + '\n')
    proc.stdin.flush()


def verify_whitelist(server, java, bedrock):
    try:
        entries = json.loads((server / 'whitelist.json').read_text())
        expected_bedrock = '.' + bedrock.replace(' ', '_')
        return (len(entries) == 2
                and any(x['name'].casefold() == java.casefold() and not x['uuid'].startswith('00000000-0000-0000-') for x in entries)
                and any(x['name'].casefold() == expected_bedrock.casefold() and x['uuid'].startswith('00000000-0000-0000-') for x in entries))
    except (OSError, ValueError, KeyError):
        return False


def session_credentials():
    if not all(os.environ.get(k) for k in SECRETS):
        raise RuntimeError('Faltam secrets da sessão: agente Playit, configuração NetherNet e os dois testadores.')
    java, bedrock = os.environ['TESTLAB_JAVA_PLAYER'], os.environ['TESTLAB_BEDROCK_PLAYER']
    if not re.fullmatch(r'[A-Za-z0-9_]{3,16}', java) or not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9 ]{0,15}', bedrock):
        raise RuntimeError('Identidade do testador inválida; use UUID Floodgate em revisão separada se necessário.')
    return java, bedrock


def run(mode):
    REPORT.write_text('EtherCraft TestLab v0.2 — Crossplay QA\n', encoding='utf-8')
    LOG.write_text('', encoding='utf-8')
    testers = session_credentials() if mode == 'session' else None
    server = Path(tempfile.mkdtemp(prefix='crossplay-', dir=OUT))
    proc = None
    container = 'ethercraft-testlab-agent'
    started_agent = False
    try:
        prep(server, mode)
        with LOG.open('wb') as output:
            proc = subprocess.Popen(
                ['java', '-Xms512M', '-Xmx3G', '-jar', 'paper.jar', '--nogui'],
                cwd=server, stdin=subprocess.PIPE, stdout=output, stderr=subprocess.STDOUT,
                text=True, env=CLEAN_ENV,
            )
            if not wait_for(proc, lambda: READY.search(readlog()) and GEYSER_READY.search(readlog()), 300):
                raise RuntimeError('Paper não confirmou inicialização.')
            log = readlog()
            if FATAL.search(log) or not re.search(r'Enabling Floodgate', log, re.I) or not re.search(r'Enabling Geyser-Spigot', log, re.I):
                raise RuntimeError('Falha de inicialização de plugin; verificar console isolado.')
            # Startup smoke checks actual TCP listeners. NetherNet WebRTC/UDP
            # connectivity is a separate end-to-end test, not inferred from boot.
            def listener():
                ports = subprocess.run(['ss', '-H', '-lnt'], capture_output=True, text=True, check=True).stdout
                return bool(re.search(r':25565\s', ports) and re.search(r':19132\s', ports))
            # In external NXS mode the Bedrock TCP signaling lives at Playit, not locally.
            if mode == 'smoke':
                if not wait_for(proc, listener, 15):
                    raise RuntimeError('Listeners TCP Java e sinalização NetherNet local não confirmados.')
                if 'Failed to initialize Brigadier support' in log:
                    note('WARN: suporte Brigadier não inicializado; sugestões de comandos podem ser limitadas.')
            note('Paper, Geyser e Floodgate: inicialização confirmada.')
            if mode == 'session':
                java, bedrock = testers
                command(proc, f'whitelist add {java}')
                command(proc, f'fwhitelist add "{bedrock}"')
                if not wait_for(proc, lambda: verify_whitelist(server, java, bedrock), 60):
                    try:
                        entries = json.loads((server / 'whitelist.json').read_text())
                        note(f'Whitelist: {len(entries)} perfil(is) registrado(s); esperado: dois.')
                    except (OSError, ValueError):
                        note('Whitelist não pôde ser lida.')
                    raise RuntimeError('Whitelist dos dois testadores não confirmada; túnel não aberto.')
                note('Whitelist de Java e Bedrock verificada, autenticação online ativa.')
                # The dedicated agent can only forward the two preconfigured game tunnels.
                env = dict(CLEAN_ENV, SECRET_KEY=os.environ['PLAYIT_AGENT_SECRET'])
                result = subprocess.run(
                    ['docker', 'run', '-d', '--name', container, '--network', 'host',
                     '--env', 'SECRET_KEY', IMAGE],
                    env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                    timeout=120,
                )
                if result.returncode:
                    raise RuntimeError('O agente Playit não iniciou.')
                started_agent = True
                if not wait_for(proc, lambda: 'Registered with the external signaling service' in readlog(), 60):
                    raise RuntimeError('Sinalização NetherNet não confirmada.')
                note('Agente iniciado e sinalização NetherNet registrada. Janela de QA: até 12 minutos; teste a conexão agora.')
                end = time.monotonic() + 720
                joined = set()
                while time.monotonic() < end:
                    log = readlog()
                    for edition, name in [('Java', java), ('Bedrock', '.' + bedrock.replace(' ', '_'))]:
                        if edition not in joined and re.search(r'(?m)(?:^|\s)' + re.escape(name) + r' joined the game', log, re.I):
                            joined.add(edition)
                            note(f'{edition}: jogador autorizado entrou no mundo.')
                    if proc.poll() is not None or FATAL.search(readlog()):
                        raise RuntimeError('Sessão interrompida por falha do servidor.')
                    status = subprocess.run(['docker', 'inspect', '-f', '{{.State.Running}}', container], capture_output=True, text=True)
                    if status.returncode or status.stdout.strip() != 'true':
                        raise RuntimeError('Agente Playit encerrou.')
                    time.sleep(5)
            else:
                note('TCP Java 25565 e sinalização NetherNet TCP 19132 confirmados. UDP/WebRTC e login Bedrock NÃO testados; sem túnel público.')
            command(proc, 'stop')
            if proc.wait(timeout=60) != 0 or 'Stopping server' not in readlog() or FATAL.search(readlog()):
                raise RuntimeError('Encerramento com erro.')
            note('PASS: teste de inicialização e encerramento limpo. Login e conectividade dos clientes dependem de teste manual.')
    finally:
        if started_agent:
            subprocess.run(['docker','rm','-f',container], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=20)
        if proc is not None and proc.poll() is None:
            try:
                command(proc, 'stop')
                proc.wait(timeout=30)
            except Exception:
                proc.terminate()
                try:
                    proc.wait(timeout=10)
                except subprocess.TimeoutExpired:
                    proc.kill()
                    proc.wait(timeout=10)
        # The session's console, credentials, worlds and keys must never be published.
        if mode == 'session':
            LOG.unlink(missing_ok=True)
        shutil.rmtree(server, ignore_errors=True)


if __name__ == '__main__':
    if len(sys.argv) != 2 or sys.argv[1] not in ('smoke', 'session'):
        sys.exit('Uso: crossplay.py smoke|session')
    try:
        run(sys.argv[1])
    except Exception as error:
        if isinstance(error, RuntimeError):
            note('FAIL: ' + str(error))
        else:
            note('FAIL: ' + type(error).__name__ + ': ' + str(error) if sys.argv[1] == 'smoke' else 'FAIL: etapa de preparação ou execução interrompida; consulte status do job.')
        sys.exit(1)
