"""Start and stop a disposable Paper process; never connect to production."""
import re
import subprocess
import sys
import time
from pathlib import Path

READY = re.compile(r"\bDone \([0-9.,]+s\)!")
ERROR = re.compile(r"\b(?:ERROR|FATAL)\]:|\bException in server tick loop\b|\bFailed to start the minecraft server\b")


def run(server: Path, console: Path, report: Path) -> int:
    def note(message: str) -> None:
        print(message, flush=True)
        with report.open("a", encoding="utf-8") as output:
            output.write(message + "\n")

    with console.open("wb") as output:
        proc = subprocess.Popen(
            ["java", "-Xms512M", "-Xmx2G", "-jar", "paper.jar", "--nogui"],
            cwd=server,
            stdin=subprocess.PIPE,
            stdout=output,
            stderr=subprocess.STDOUT,
            text=True,
        )
        try:
            deadline = time.monotonic() + 300
            ready = False
            while time.monotonic() < deadline:
                log = console.read_text(encoding="utf-8", errors="replace")
                if proc.poll() is not None:
                    note(f"FAIL: Paper encerrou antes de responder ao teste (codigo {proc.returncode}).")
                    return 1
                if ERROR.search(log):
                    note("FAIL: erro grave durante a inicializacao. Consulte console.log.")
                    return 1
                if READY.search(log):
                    ready = True
                    break
                time.sleep(1)
            if not ready:
                note("FAIL: Paper nao confirmou inicializacao em 300 segundos.")
                return 1
            note("Paper sinalizou Done; enviando version, list e stop pelo console local.")
            assert proc.stdin is not None
            proc.stdin.write("version\nlist\nstop\n")
            proc.stdin.flush()
            try:
                status = proc.wait(timeout=60)
            except subprocess.TimeoutExpired:
                note("FAIL: Paper nao encerrou apos stop em 60 segundos.")
                return 1
            log = console.read_text(encoding="utf-8", errors="replace")
            if status != 0 or "Stopping server" not in log or ERROR.search(log):
                note(f"FAIL: encerramento incompleto ou erro registrado (codigo {status}).")
                return 1
            note("Encerramento limpo, codigo 0.")
            return 0
        finally:
            if proc.poll() is None:
                proc.terminate()
                try:
                    proc.wait(timeout=10)
                except subprocess.TimeoutExpired:
                    proc.kill()
                    proc.wait(timeout=10)


if __name__ == "__main__":
    if len(sys.argv) != 4:
        raise SystemExit("Uso: paper-smoke.py SERVER CONSOLE REPORT")
    raise SystemExit(run(*(Path(arg).resolve() for arg in sys.argv[1:])))
