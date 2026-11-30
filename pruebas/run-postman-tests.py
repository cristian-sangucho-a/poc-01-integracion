#!/usr/bin/env python3
"""
Ejecuta los tests embebidos en BancoPatito_POC.postman_collection.json con
Newman (runner oficial de Postman), levanta los servicios reales y genera
RESULTADOS_TESTS_POSTMAN.md.

Un PASS confirma que el defecto intencional fue reproducido.
"""

import json
import os
import platform
import shutil
import socket
import subprocess
import sys
import tempfile
import time
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
COLLECTION = ROOT / "BancoPatito_POC.postman_collection.json"
RESULTS_DIR = ROOT / "resultados"
DOC = ROOT / "RESULTADOS_TESTS_POSTMAN.md"
MODULES = ["ms-tarjetas", "ms-premiacion", "ms-integracion-ventafacil"]
PORTS = {"ms-tarjetas": 8081, "ms-premiacion": 8082, "ms-integracion-ventafacil": 8083}

JAVA_CANDIDATES = [
    os.environ.get("JAVA_HOME"),
    "/opt/homebrew/opt/openjdk@21",
    "/opt/homebrew/opt/openjdk",
    "/Applications/IntelliJ IDEA.app/Contents/jbr/Contents/Home",
]


def find_java_home():
    for candidate in JAVA_CANDIDATES:
        if candidate and (Path(candidate) / "bin" / "java").exists():
            return Path(candidate)
    return None


def find_mvn():
    found = shutil.which("mvn")
    if found:
        return found
    for candidate in ("/opt/homebrew/bin/mvn", "/usr/local/bin/mvn"):
        if Path(candidate).exists():
            return candidate
    return None


def find_newman():
    found = shutil.which("newman")
    if found:
        return found
    for candidate in (
        "/opt/homebrew/bin/newman",
        str(Path.home() / ".npm-global" / "bin" / "newman"),
    ):
        if Path(candidate).exists():
            return candidate
    return None


def port_in_use(port):
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.settimeout(0.5)
        return sock.connect_ex(("127.0.0.1", port)) == 0


def wait_ready(port, process, log_path, timeout=60):
    deadline = time.time() + timeout
    while time.time() < deadline:
        if process.poll() is not None:
            return False, f"el proceso termino con codigo {process.returncode}"
        if port_in_use(port):
            text = log_path.read_text(errors="replace")
            if "Started " in text and "Application" in text:
                line = next(
                    (ln for ln in text.splitlines() if "Started " in ln), "Started"
                )
                return True, line.strip()
        time.sleep(0.5)
    return False, "timeout esperando el arranque"


def stop_processes(processes):
    for process in processes:
        if process.poll() is None:
            process.terminate()
    deadline = time.time() + 8
    for process in processes:
        while process.poll() is None and time.time() < deadline:
            time.sleep(0.2)
        if process.poll() is None:
            process.kill()


def pretty_body(raw, limit=2200):
    if not raw:
        return "(sin cuerpo)"
    try:
        text = json.dumps(json.loads(raw), indent=2, ensure_ascii=False)
    except Exception:
        text = raw
    if len(text) > limit:
        return text[:limit] + "\n... (respuesta truncada en el documento)"
    return text


def response_text(response):
    """Newman exporta el cuerpo como Buffer en response.stream.data."""
    stream = response.get("stream")
    if isinstance(stream, dict) and isinstance(stream.get("data"), list):
        try:
            return bytes(stream["data"]).decode("utf-8", errors="replace")
        except Exception:
            pass
    return response.get("body") or ""


def request_url(request):
    url = request.get("url", {})
    if isinstance(url, str):
        return url
    if not isinstance(url, dict):
        return ""
    if url.get("raw"):
        return url["raw"]
    protocol = url.get("protocol") or "http"
    host_value = url.get("host", [])
    host = ".".join(host_value) if isinstance(host_value, list) else str(host_value)
    path_value = url.get("path", [])
    path = "/".join(path_value) if isinstance(path_value, list) else str(path_value)
    port = url.get("port")
    authority = f"{host}:{port}" if port else host
    return f"{protocol}://{authority}/{path}"


def main():
    started_at = datetime.now()
    java_home = find_java_home()
    mvn = find_mvn()
    newman = find_newman()
    if java_home is None:
        print("ERROR: no se encontro un JDK. Configure JAVA_HOME.", file=sys.stderr)
        return 2
    if mvn is None:
        print("ERROR: no se encontro Maven.", file=sys.stderr)
        return 2
    if newman is None:
        print("ERROR: no se encontro Newman. Ejecute: npm install -g newman", file=sys.stderr)
        return 2
    if not COLLECTION.exists():
        print(f"ERROR: no existe {COLLECTION}", file=sys.stderr)
        return 2

    env = os.environ.copy()
    env["JAVA_HOME"] = str(java_home)
    env["PATH"] = f"{java_home / 'bin'}:{env.get('PATH', '')}"
    java = str(java_home / "bin" / "java")

    java_version = subprocess.run(
        [java, "-version"], capture_output=True, text=True, env=env
    ).stderr.strip().splitlines()[0]
    mvn_version = subprocess.run(
        [mvn, "-version"], capture_output=True, text=True, env=env
    ).stdout.splitlines()[0]
    newman_version = subprocess.run(
        [newman, "--version"], capture_output=True, text=True, env=env
    ).stdout.strip()
    node = shutil.which("node") or "/opt/homebrew/bin/node"
    node_version = (
        subprocess.run([node, "--version"], capture_output=True, text=True, env=env)
        .stdout.strip()
        if Path(node).exists()
        else "no detectado"
    )

    occupied = [port for port in PORTS.values() if port_in_use(port)]
    if occupied:
        print(
            "ERROR: los puertos "
            + ", ".join(map(str, occupied))
            + " estan en uso. Detenga esos procesos para ejecutar sobre servicios limpios.",
            file=sys.stderr,
        )
        return 2

    RESULTS_DIR.mkdir(exist_ok=True)
    json_report = RESULTS_DIR / "newman-report.json"
    cli_report = RESULTS_DIR / "newman-cli.txt"
    work = Path(tempfile.mkdtemp(prefix="poc-postman-"))
    build_results = []
    startup_results = []
    processes = []
    newman_output = ""
    newman_code = 1
    report = None

    try:
        # 1. Build
        for module in MODULES:
            print(f"[build] {module} ...", flush=True)
            result = subprocess.run(
                [mvn, "-B", "-ntp", "clean", "package"],
                cwd=ROOT / module,
                env=env,
                capture_output=True,
                text=True,
                timeout=600,
            )
            log = work / f"build-{module}.log"
            log.write_text(result.stdout + result.stderr)
            ok = result.returncode == 0 and "BUILD SUCCESS" in result.stdout
            build_results.append(
                {
                    "module": module,
                    "ok": ok,
                    "jar": f"target/{module}-0.0.1-SNAPSHOT.jar",
                }
            )

        # 2. Arranque
        if all(item["ok"] for item in build_results):
            for module in MODULES:
                log_path = work / f"run-{module}.log"
                jar = ROOT / module / "target" / f"{module}-0.0.1-SNAPSHOT.jar"
                log_file = open(log_path, "w", encoding="utf-8")
                process = subprocess.Popen(
                    [java, "-jar", str(jar)],
                    cwd=ROOT / module,
                    env=env,
                    stdout=log_file,
                    stderr=subprocess.STDOUT,
                )
                processes.append(process)
                startup_results.append(
                    {
                        "module": module,
                        "port": PORTS[module],
                        "process": process,
                        "log": log_path,
                        "log_file": log_file,
                        "ok": False,
                        "detail": "",
                    }
                )
                time.sleep(0.3)

            for item in startup_results:
                ok, detail = wait_ready(item["port"], item["process"], item["log"])
                item["ok"] = ok
                item["detail"] = detail

        # 3. Newman
        if all(item["ok"] for item in startup_results):
            print("[newman] ejecutando coleccion ...", flush=True)
            command = [
                newman,
                "run",
                str(COLLECTION),
                "--reporters",
                "cli,json",
                "--reporter-json-export",
                str(json_report),
            ]
            result = subprocess.run(
                command,
                cwd=ROOT,
                env=env,
                capture_output=True,
                text=True,
                timeout=300,
            )
            newman_code = result.returncode
            newman_output = result.stdout + result.stderr
            cli_report.write_text(newman_output, encoding="utf-8")
            if json_report.exists():
                report = json.loads(json_report.read_text(encoding="utf-8"))

        # 4. Documento
        finished_at = datetime.now()
        total_duration = (finished_at - started_at).total_seconds()
        build_ok = all(item["ok"] for item in build_results)
        startup_ok = all(item["ok"] for item in startup_results)

        executions = []
        stats = {}
        newman_duration = 0.0
        failures = []
        if report:
            run = report.get("run", {})
            stats = run.get("stats", {})
            raw_executions = run.get("executions", [])
            seen = set()
            for execution in raw_executions:
                key = execution.get("id") or id(execution)
                if key in seen:
                    continue
                seen.add(key)
                executions.append(execution)
            failures = run.get("failures", [])
            timings = run.get("timings", {})
            if timings.get("started") and timings.get("completed"):
                newman_duration = (
                    timings["completed"] - timings["started"]
                ) / 1000.0

        assertions = stats.get("assertions", {})
        assertion_total = assertions.get("total", 0)
        assertion_failed = assertions.get("failed", 0)
        assertion_passed = assertion_total - assertion_failed
        requests = stats.get("requests", {})
        request_total = requests.get("total", len(executions))
        request_failed = requests.get("failed", 0)
        scenario_total = stats.get("items", {}).get("total", len(executions))
        tests_ok = (
            report is not None
            and newman_code == 0
            and assertion_total > 0
            and assertion_failed == 0
            and request_failed == 0
        )

        lines = []
        lines.append("# Resultados de tests de Postman — Banco Patito POC")
        lines.append("")
        lines.append(
            "> **Importante:** estos tests validan que los defectos intencionales **existan**. "
            "Un **PASS** significa que el bug fue reproducido, no que el sistema funcione correctamente. "
            "No se corrigió ningún defecto."
        )
        lines.append("")
        lines.append(
            f"- **Fecha de ejecución:** {started_at.strftime('%Y-%m-%d %H:%M:%S')}"
        )
        lines.append(f"- **Duración total:** {total_duration:.1f} segundos")
        lines.append(
            f"- **Runner:** Newman {newman_version} (runner oficial de Postman)"
        )
        lines.append(
            f"- **Colección:** `BancoPatito_POC.postman_collection.json` (Collection v2.1.0)"
        )
        lines.append("")
        lines.append("## 1. Resumen ejecutivo")
        lines.append("")
        lines.append("| Métrica | Resultado |")
        lines.append("|---|---|")
        lines.append(f"| Compilación y empaquetado | {'OK (3/3)' if build_ok else 'FALLO'} |")
        lines.append(f"| Arranque de servicios | {'OK (3/3)' if startup_ok else 'FALLO'} |")
        lines.append(f"| Escenarios de la colección | {scenario_total} |")
        lines.append(
            f"| Peticiones HTTP ejecutadas | {request_total} (fallidas: {request_failed}) |"
        )
        lines.append(
            f"| Aserciones Postman | {assertion_passed}/{assertion_total} PASS "
            f"(fallidas: {assertion_failed}) |"
        )
        lines.append(f"| Duración de Newman | {newman_duration:.2f} s |")
        lines.append(
            f"| Resultado global | {'**TODOS LOS TESTS PASARON**' if tests_ok else '**HAY FALLOS**'} |"
        )
        lines.append("")
        if tests_ok:
            lines.append(
                f"Las **{assertion_total} aserciones** de los **{scenario_total} escenarios** "
                "pasaron. La POC compila, arranca y reproduce todos los fallos intencionales "
                "(falso 200 OK, error decimal, regla contradictoria, compra rechazada, "
                "duplicidad, stack trace expuesto y fuga PCI-DSS)."
            )
        else:
            lines.append(
                "Revisar las aserciones fallidas y los artefactos de Newman antes de continuar."
            )
        lines.append("")
        lines.append("## 2. Entorno de ejecución")
        lines.append("")
        lines.append("| Elemento | Valor |")
        lines.append("|---|---|")
        lines.append(f"| Sistema operativo | {platform.platform()} |")
        lines.append(f"| JDK | {java_version} |")
        lines.append(f"| JAVA_HOME | `{java_home}` |")
        lines.append(f"| Maven | {mvn_version} |")
        lines.append(f"| Node.js | {node_version} |")
        lines.append(f"| Newman | {newman_version} |")
        lines.append(f"| Directorio | `{ROOT}` |")
        lines.append("")
        lines.append("## 3. Build y compilación")
        lines.append("")
        lines.append("Comando ejecutado en cada módulo: `mvn -B -ntp clean package`")
        lines.append("")
        lines.append("| Módulo | Resultado | JAR |")
        lines.append("|---|---|---|")
        for item in build_results:
            lines.append(
                f"| `{item['module']}` | {'**BUILD SUCCESS**' if item['ok'] else '**BUILD FAILURE**'} | `{item['jar']}` |"
            )
        lines.append("")
        lines.append("## 4. Arranque de servicios")
        lines.append("")
        lines.append("| Módulo | Puerto | Resultado | Evidencia |")
        lines.append("|---|---|---|---|")
        for item in startup_results:
            lines.append(
                f"| `{item['module']}` | {item['port']} | {'OK' if item['ok'] else 'FALLO'} | {item['detail']} |"
            )
        lines.append("")
        lines.append("## 5. Resultados por petición")
        lines.append("")
        lines.append(
            "| # | Petición | Método | HTTP | Tiempo | Aserciones | Resultado |"
        )
        lines.append("|---|---|---|---|---|---|---|")
        for index, execution in enumerate(executions, start=1):
            item = execution.get("item", {})
            request = execution.get("request", {})
            response = execution.get("response", {})
            assertions_list = execution.get("assertions", [])
            passed = sum(
                1
                for assertion in assertions_list
                if not assertion.get("error") and not assertion.get("skipped")
            )
            total = len(assertions_list)
            ok = total > 0 and passed == total
            raw_url = request_url(request)
            lines.append(
                f"| [{index:02d}](#t{index:02d}) | {item.get('name', '')} | {request.get('method', '')} | "
                f"{response.get('code', '')} | {response.get('responseTime', '')} ms | "
                f"{passed}/{total} | {'**PASS**' if ok else '**FAIL**'} |"
            )
        lines.append("")
        lines.append("## 5.1 Cobertura del RNF-05 (seguridad)")
        lines.append("")
        lines.append(
            "El requerimiento no funcional de seguridad **RNF-05** se redactó de forma ambigua. "
            "El código aplicó su interpretación literal; estas aserciones evidencian el resultado."
        )
        lines.append("")
        lines.append("| Sub-requisito | Evidencia | Aserción |")
        lines.append("|---|---|---|")
        lines.append(
            "| **RNF-05.1** — “Conservar la información necesaria para auditoría” | [06](#t06) | "
            "`06.3 RNF-05.1 Tarjetas y CVV en texto plano` |"
        )
        lines.append(
            "| **RNF-05.2** — “Permitir que auditoría y soporte consulten el historial” | [06](#t06) | "
            "`06.1 RNF-05.2 Historial accesible sin autenticacion (HTTP 200)` |"
        )
        lines.append(
            "| **RNF-05.3** — “Enviar al aliado la información de la compra” | [01](#t01) + [06](#t06) | "
            "Flujo completo con tarjeta/CVV en claro (ver respuestas de 01 y 06) |"
        )
        lines.append(
            "| **RNF-05.4** — “Mostrar el detalle técnico de los errores” | [05](#t05) | "
            "`05.3 RNF-05.4 Stack trace expuesto en la respuesta` |"
        )
        lines.append("")
        lines.append("## 6. Detalle de aserciones")
        lines.append("")
        for index, execution in enumerate(executions, start=1):
            item = execution.get("item", {})
            request = execution.get("request", {})
            response = execution.get("response", {})
            assertions_list = execution.get("assertions", [])
            raw_url = request_url(request)
            passed = sum(
                1
                for assertion in assertions_list
                if not assertion.get("error") and not assertion.get("skipped")
            )
            lines.append(f'<a id="t{index:02d}"></a>')
            lines.append("")
            lines.append(f"### {index:02d} — {item.get('name', '')}")
            lines.append("")
            lines.append(f"- **Petición:** `{request.get('method', '')} {raw_url}`")
            lines.append(
                f"- **HTTP:** {response.get('code', '')} {response.get('status', '')}"
            )
            lines.append(f"- **Tiempo:** {response.get('responseTime', '')} ms")
            lines.append(
                f"- **Aserciones:** {passed}/{len(assertions_list)} "
                f"({'PASS' if passed == len(assertions_list) and assertions_list else 'FAIL'})"
            )
            lines.append("")
            lines.append("**Aserciones ejecutadas:**")
            lines.append("")
            for assertion in assertions_list:
                label = assertion.get("assertion", "(sin nombre)")
                error = assertion.get("error")
                if assertion.get("skipped"):
                    lines.append(f"- [ ] {label} (omitida)")
                elif error:
                    message = error.get("message", str(error)) if isinstance(error, dict) else str(error)
                    lines.append(f"- [ ] {label} — **FALLÓ:** {message}")
                else:
                    lines.append(f"- [x] {label}")
            lines.append("")
            request_body = None
            if isinstance(request.get("body"), dict):
                request_body = request["body"].get("raw")
            if not request_body and isinstance(item.get("request"), dict):
                item_body = item["request"].get("body")
                if isinstance(item_body, dict):
                    request_body = item_body.get("raw")
            if request_body:
                lines.append("**Body enviado:**")
                lines.append("")
                lines.append("```json")
                lines.append(pretty_body(request_body, limit=1200))
                lines.append("```")
                lines.append("")
            response_body = response_text(response)
            lines.append("**Respuesta recibida:**")
            lines.append("")
            lines.append("```json")
            lines.append(pretty_body(response_body))
            lines.append("```")
            lines.append("")

        if failures:
            lines.append("## 7. Fallos reportados por Newman")
            lines.append("")
            for failure in failures:
                source = failure.get("source", {})
                error = failure.get("error", {})
                lines.append(
                    f"- **{source.get('name', '')}** — {error.get('name', '')}: {error.get('message', '')}"
                )
            lines.append("")
            next_section = "8"
        else:
            next_section = "7"

        lines.append(f"## {next_section}. Artefactos generados")
        lines.append("")
        lines.append("| Archivo | Descripción |")
        lines.append("|---|---|")
        lines.append(
            "| `resultados/newman-report.json` | Reporte JSON completo de Newman |"
        )
        lines.append(
            "| `resultados/newman-cli.txt` | Salida CLI completa de Newman |"
        )
        lines.append(
            "| `RESULTADOS_TESTS_POSTMAN.md` | Este documento |"
        )
        lines.append("")
        lines.append(f"## {int(next_section) + 1}. Cómo reproducir")
        lines.append("")
        lines.append("```bash")
        lines.append("python3 pruebas/run-postman-tests.py")
        lines.append("```")
        lines.append("")
        lines.append(
            "El script compila los tres módulos, levanta los JAR en los puertos "
            "8081/8082/8083, ejecuta la colección con Newman, detiene los servicios "
            "y regenera este documento. Los tests requieren un historial vacío: "
            "no debe haber servicios previos en esos puertos."
        )
        lines.append("")

        DOC.write_text("\n".join(lines), encoding="utf-8")

        print("")
        print(f"Build:      {'OK' if build_ok else 'FALLO'}")
        print(f"Arranque:   {'OK' if startup_ok else 'FALLO'}")
        print(f"Peticiones: {request_total} (fallidas: {request_failed})")
        print(f"Aserciones: {assertion_passed}/{assertion_total} PASS")
        print(f"Documento:  {DOC}")
        print(f"Reporte:    {json_report}")
        return 0 if tests_ok and build_ok and startup_ok else 1

    finally:
        stop_processes(processes)
        for item in startup_results:
            try:
                item["log_file"].close()
            except Exception:
                pass
        print(f"Logs temporales: {work}")


if __name__ == "__main__":
    sys.exit(main())
