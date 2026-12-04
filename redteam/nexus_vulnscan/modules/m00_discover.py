"""M00 — descobre o alvo na rede local. Escreve ctx.host / ctx.port / ctx.base_url."""

import ipaddress
import re
import shutil
import socket
import subprocess
import sys

from lib import common

META = {"id": "M00"}

TIMEOUT = 2
PORTAS_FP = [8000, 80, 8080, 3306]
SINAIS = {
    b"WSGIServer": 40,
    b"DisallowedHost": 30,
    b"csrfmiddlewaretoken": 20,
    b"XAMPP": 25,
    b"phpMyAdmin": 15,
    b"Apache/2.4": 10,
}
SCORE_MIN = 30


def _run(cmd, timeout=120):
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        return p.returncode, (p.stdout or "") + (p.stderr or "")
    except FileNotFoundError:
        return 127, "comando ausente"
    except subprocess.TimeoutExpired:
        return 124, "timeout"
    except Exception as e:
        return 99, str(e)


def _subredes(ctx):
    forcada = getattr(ctx, "rede", None)
    if forcada:
        return [str(ipaddress.ip_network(forcada, strict=False))]
    _, out = _run(["ip", "-4", "-o", "addr"], timeout=10)
    redes = []
    for m in re.finditer(r"inet (\d+\.\d+\.\d+\.\d+)/(\d+)", out):
        ip, pref = m.group(1), int(m.group(2))
        if ip.startswith("127.") or pref >= 31:
            continue
        redes.append(str(ipaddress.ip_network(f"{ip}/{pref}", strict=False)))
    return redes


def _sweep_tcp(red):
    vivos = []
    for ip in ipaddress.ip_network(red).hosts():
        ip = str(ip)
        for porta in PORTAS_FP:
            s = socket.socket()
            s.settimeout(0.35)
            try:
                if s.connect_ex((ip, porta)) == 0:
                    vivos.append(ip)
                    break
            finally:
                s.close()
    return sorted(set(vivos))


def _vivos(red):
    if shutil.which("arp-scan"):
        _, out = _run(["arp-scan", "--plain", "--ignoredups", red], timeout=180)
        hosts = re.findall(r"^(\d+\.\d+\.\d+\.\d+)", out, re.M)
        if hosts:
            return sorted(set(hosts))
    if shutil.which("nmap"):
        _, out = _run(["nmap", "-sn", "-PR", "-T4", "--max-retries", "1", red])
        hosts = re.findall(r"Nmap scan report for (\d+\.\d+\.\d+\.\d+)", out)
        if hosts:
            return sorted(set(hosts))
    return _sweep_tcp(red)


def _fingerprint(host):
    score, abertas, marcas = 0, [], set()
    for porta in PORTAS_FP:
        s = socket.socket()
        s.settimeout(TIMEOUT)
        try:
            if s.connect_ex((host, porta)) != 0:
                continue
        finally:
            s.close()
        abertas.append(porta)
        try:
            s = socket.socket()
            s.settimeout(TIMEOUT)
            s.connect((host, porta))
            s.sendall(f"GET / HTTP/1.1\r\nHost: {host}\r\nConnection: close\r\n\r\n".encode())
            dados = s.recv(4096)
            s.close()
        except Exception:
            continue
        for sinal, peso in SINAIS.items():
            nome = sinal.decode()
            if sinal in dados and nome not in marcas:
                marcas.add(nome)
                score += peso
    if 3306 in abertas:
        score += 5
    if 8000 in abertas:
        score += 10
    return score, abertas, sorted(marcas)


def run(ctx):
    out, f = [], []
    redes = _subredes(ctx)
    if not redes:
        f.append(common.achado(
            "baixo", "Sem subrede local detectada",
            "ip -4 addr não devolveu rede utilizável",
            "M00 não consegue descobrir o alvo; mantém-se o configurado.",
            explorar=["definir ctx.rede ou usar --rede 192.168.x.0/24"],
            corrigir=""))
        return common.resultado("\n".join(out), f)

    candidatos = []
    for red in redes:
        out.append(f"[rede] {red}")
        for host in _vivos(red):
            score, abertas, marcas = _fingerprint(host)
            out.append(f"{host} score={score} portas={abertas} marcas={marcas}")
            if score:
                candidatos.append({
                    "host": host, "score": score,
                    "portas": abertas, "marcas": marcas,
                })
    candidatos.sort(key=lambda c: c["score"], reverse=True)

    tabela = "\n".join(
        f"  {c['host']:<16} score={c['score']:<3} portas={c['portas']} marcas={c['marcas']}"
        for c in candidatos[:10]) or "  (nenhum host com portas de aplicação)"

    melhor = next((c for c in candidatos if c["score"] >= SCORE_MIN), None)
    if not melhor:
        f.append(common.achado(
            "medio", "Alvo não identificado automaticamente", tabela,
            "Os módulos seguintes usariam um alvo provavelmente errado.",
            explorar=["--rede 192.168.x.0/24", "--alvo IP:8000"],
            corrigir="Garantir que a app está a correr e que 8000/80 respondem."))
        return common.resultado("\n".join(out), f)

    porta = 8000 if 8000 in melhor["portas"] else (
        80 if 80 in melhor["portas"] else melhor["portas"][0])
    ctx.host = melhor["host"]
    ctx.port = porta
    ctx.base_url = f"http://{melhor['host']}:{porta}"
    ctx.state["alvos"] = [c["host"] for c in candidatos[:10]]

    f.append(common.achado(
        "info", f"Alvo seleccionado: {ctx.base_url}",
        f"score {melhor['score']} | portas {melhor['portas']} | marcas {melhor['marcas']}\n{tabela}",
        "Define o alvo dos módulos seguintes; remove o IP fixo do código.",
        explorar=[f"curl -sI {ctx.base_url}"],
        corrigir=""))

    if len(candidatos) > 1:
        f.append(common.achado(
            "info", f"{len(candidatos)} candidatos encontrados, escolhido o de maior score",
            tabela, "Ambiguidade se existirem servidores idênticos na rede.",
            explorar=["correr com --alvo para fixar manualmente"],
            corrigir=""))

    return common.resultado("\n".join(out), f)


if __name__ == "__main__":
    class C:
        host = target = port = base_url = rede = None
        def log(self, *a): return ""
    c = C()
    if len(sys.argv) > 1:
        c.rede = sys.argv[1]
    r = run(c)
    print(r.get("output", ""))
    for a in r["achados"]:
        print(a["sev"], "|", a["titulo"])
    print("alvo ->", c.base_url)