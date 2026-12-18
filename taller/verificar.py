"""Ejecuta una actividad del taller y conserva la evidencia de cada intento."""
import argparse
import re
import shutil
import subprocess
from datetime import datetime, timezone
from html import escape
from pathlib import Path
from string import Template
from tempfile import TemporaryDirectory, mkdtemp

BASE = Path(__file__).resolve().parent
ACTIVIDADES = {
    "1": ("Carrera", "Carrera", "Dos validaciones y un sobregiro",
          "¿En qué estado todavía hay $100 pero ambos retiros ya están autorizados? "
          "Compara la ruta del error con una que termine en $20."),
    "2": ("Atomico", "Atomico", "Comprobación y débito atómicos",
          "¿Qué condición cambiaste? Explica cómo responde la segunda solicitud "
          "y qué ocurre si los fondos alcanzan exactamente para ambas."),
    "3": ("Atomico", "Progreso", "Respuesta a las dos solicitudes",
          "¿Qué comportamiento permite la espera indefinida? Justifica la hipótesis "
          "que usaste y explica por qué recibir una respuesta puede significar un rechazo."),
}


def leer_traza(salida):
    filas = []
    for bloque in re.split(r"^State ", salida, flags=re.M)[1:]:
        cabecera = bloque.splitlines()[0]
        numero, accion = cabecera.split(": ", 1)
        if "Stuttering" in accion and filas:
            filas.append([numero, "Repetición indefinida", *filas[-1][2:]])
            continue
        nombre = accion.strip("<>").split(" line ")[0]
        datos = dict(re.findall(r'^\s*/\\ (saldo|a|b) = "?(-?\w+)"?', bloque, re.M))
        filas.append([numero, "Inicio" if numero == "1" else nombre,
                      *(datos.get(k, "—") for k in ("saldo", "a", "b"))])
    return filas


def crear_grafo(dot, destino):
    # El archivo original de TLC se conserva. Solo se da estilo a la copia visual.
    lineas = []
    for linea in dot.read_text().splitlines():
        if re.match(r"^-?\d+ \[label=", linea):
            color = "#edf3fb"
            if 'style = filled' in linea:
                color = "#c9dfff"
            elif "saldo = -" in linea:
                color = "#ffcbd1"
            elif linea.split("tooltip")[0].count("autorizado") == 2:
                color = "#ffe8a1"
            elif "pendiente" not in linea and "autorizado" not in linea:
                color = "#c8f1db"
            linea = linea.rstrip("];") + f',style="rounded,filled",fillcolor="{color}"];'
        lineas.append(linea)
    subprocess.run(["dot", "-Tsvg", "-Nfontname=DejaVu Sans", "-Ncolor=#52617a",
                    "-Efontname=DejaVu Sans", "-Efontsize=12", "-Granksep=0.6",
                    "-o", destino], input="\n".join(lineas), text=True, check=True)


def informe(directorio, nombre, pregunta, resultado, salida, modulo, config):
    filas = leer_traza(salida)
    tabla = ""
    if filas:
        tabla = ("<h2>Contraejemplo</h2><table><thead><tr><th>Estado</th>"
                 "<th>Acción</th><th>Saldo</th><th>A</th><th>B</th></tr></thead><tbody>")
        for fila in filas:
            tabla += "<tr>" + "".join(f"<td>{escape(c)}</td>" for c in fila) + "</tr>"
        tabla += "</tbody></table>"
        (directorio / "traza.md").write_text(
            "| Estado | Acción | Saldo | A | B |\n|---|---|---|---|---|\n" +
            "".join("| " + " | ".join(fila) + " |\n" for fila in filas))
    metricas = ""
    for patron, etiqueta in [(r"(\d+) states generated", "Generados"),
                             (r"(\d+) distinct states found", "Distintos"),
                             (r"(\d+) states left on queue", "Pendientes"),
                             (r"graph search is (\d+)", "Profundidad")]:
        valor = re.search(patron, salida)
        if valor:
            metricas += f"<div><b>{valor[1]}</b>{etiqueta}</div>"
    svg = directorio / "grafo.svg"
    grafico = ""
    if svg.exists():
        alcance = "Exploración completa" if resultado == "ok" else "Grafo registrado hasta el diagnóstico"
        grafico = (f'<article><h2>{alcance}</h2><p>Las flechas indican acciones. '
                   'Cada nodo muestra el saldo y las fases de A y B.</p>'
                   '<a href="grafo.svg"><img src="grafo.svg" alt="Estados y transiciones de TLC"></a>'
                   '<a href="grafo.dot" download>Descargar DOT de TLC</a></article>')
    titulo = {"ok": "TLC completó la búsqueda sin errores",
              "fallo": "TLC encontró un contraejemplo",
              "error": "Revisa el diagnóstico de TLC"}[resultado]
    resumen = "\n".join(linea for linea in salida.splitlines() if linea.startswith(
        ("Error:", "Model checking completed", "The depth", "Finished in")) or
        re.match(r"^\d+ states generated", linea))
    pagina = Template((BASE / "informe.html").read_text()).substitute(
        nombre=nombre, titulo=titulo, resultado=resultado, metricas=metricas,
        resumen=escape(resumen or salida[-600:]), salida=escape(salida),
        pregunta=pregunta, tabla=tabla, grafico=grafico, modulo=modulo, config=config)
    (directorio / "informe.html").write_text(pagina)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("actividad", choices=ACTIVIDADES)
    numero = parser.parse_args().actividad
    modulo, config, nombre, pregunta = ACTIVIDADES[numero]
    fecha = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S")
    destino = Path(mkdtemp(prefix=f"{numero}-{fecha}-", dir=BASE / "evidencias"))
    # El usuario del equipo anfitrión debe poder leer las evidencias en Linux.
    destino.chmod(0o755)
    print(f"Actividad {numero} · {nombre}")
    with TemporaryDirectory() as tmp:
        for archivo in (modulo + ".tla", config + ".cfg"):
            shutil.copyfile(BASE / "modelos" / archivo, destino / archivo)
            shutil.copyfile(destino / archivo, Path(tmp) / archivo)
        comando = ["java", "-XX:+UseParallelGC", "-Xmx512m", "-cp", "/opt/tla2tools.jar",
                   "tlc2.TLC", "-workers", "1", "-noGenerateSpecTE", "-dump",
                   "dot,actionlabels", "grafo.dot", "-config", config + ".cfg", modulo]
        proceso = subprocess.run(comando, cwd=tmp, text=True, stdout=subprocess.PIPE,
                                 stderr=subprocess.STDOUT)
        salida = proceso.stdout
        print(salida)
        (destino / "tlc.txt").write_text(salida)
        resultado = "error"
        if proceso.returncode == 0 and "No error has been found" in salida:
            resultado = "ok"
        elif re.search(r"Error: (Invariant .+ is violated|Temporal property .+ was violated)", salida):
            resultado = "fallo"
        dot = Path(tmp) / "grafo.dot"
        if dot.is_file() and resultado != "error":
            shutil.copyfile(dot, destino / "grafo.dot")
            crear_grafo(dot, destino / "grafo.svg")
        informe(destino, nombre, pregunta, resultado, salida, modulo, config)
    print(f"Abre taller/evidencias/{destino.name}/informe.html")
    if resultado == "fallo":
        print("La traza muestra la infracción. Sigue las indicaciones de la actividad.")
    if resultado == "error":
        raise SystemExit(proceso.returncode or 1)


if __name__ == "__main__":
    main()
