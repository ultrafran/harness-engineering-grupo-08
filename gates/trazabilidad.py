"""Gate de trazabilidad: una fase tachada en el backlog tiene un test por criterio.

Uso: python gates/trazabilidad.py
Lee specs/backlog.md. Para cada fase tachada ([x]) busca su spec y exige un test test_r<n>_... por
cada criterio R<n>. Si falta alguno, sale con 1: la casilla dice «terminado» y los tests no.
Las fases sin tachar no frenan: se informa su cobertura como aviso.

Es el mismo chequeo de nombres que hace cerrar-fase (verificar_cierre.py), corrido en el CI para
todos y no solo cuando alguien se acuerda de llamar la skill. Vincula por nombre: que el test de
verdad cubra el criterio lo sigue mirando una persona en el PR.
"""
import os
import re
import sys
from pathlib import Path

BACKLOG = Path("specs/backlog.md")
FASE = re.compile(r"^\s*[-*]\s+\[(?P<marca>[ xX])\]\s+(?P<resto>.*)$", re.M)
CLAVE = re.compile(r"MDA-\d+", re.I)
LINK_SPEC = re.compile(r"\]\(([^)]*spec\.md)\)")
CRITERIO = re.compile(r"^\s*(?:[-*]\s+)?(?:\*\*)?R(\d+)(?:\*\*|\s*[.:)–—-])", re.M | re.I)
TEST_POR_NOMBRE = re.compile(r"^\s*(?:async\s+)?def\s+test_r(\d+)(?:_|\()", re.M | re.I)


def anotar(nivel, mensaje):
    """Anotación de GitHub Actions (aparece en el PR); en local, una línea legible."""
    if os.environ.get("GITHUB_ACTIONS"):
        print(f"::{nivel}::{mensaje}")
    else:
        print(f"[{nivel}] {mensaje}")


def fases(backlog):
    for m in FASE.finditer(backlog):
        clave = CLAVE.search(m.group("resto"))
        if clave:
            link = LINK_SPEC.search(m.group("resto"))
            yield clave.group(0).upper(), m.group("marca").lower() == "x", link.group(1) if link else None


def spec_de(clave, link):
    """El spec de la fase: el del link del backlog o el que nombra la clave en su encabezado."""
    raiz = BACKLOG.parent.resolve()
    propia = re.compile(rf"(?<![\w-]){clave}(?!\d)", re.I)
    candidatos = [(raiz / link).resolve()] if link else raiz.glob("*/spec.md")
    for spec in candidatos:
        if not spec.is_relative_to(raiz) or not spec.is_file():
            continue
        titulo = spec.read_text(encoding="utf-8").lstrip().split("\n", 1)[0]
        if propia.search(titulo):
            return spec
    return None


def tests_por_criterio(clave):
    numero = clave.split("-")[1]
    archivo = Path(f"tests/test_mda{numero}.py")
    if not archivo.is_file():
        return set()
    return {int(n) for n in TEST_POR_NOMBRE.findall(archivo.read_text(encoding="utf-8"))}


def lista(numeros):
    return ", ".join(f"R{n}" for n in sorted(numeros)) or "ninguno"


def main():
    if not BACKLOG.exists():
        anotar("error", "Falta specs/backlog.md")
        return 1
    rama = os.environ.get("GITHUB_HEAD_REF", "")
    fallas = 0
    contenido = BACKLOG.read_text(encoding="utf-8")
    items = list(fases(contenido))
    if not items:
        anotar("error", "Backlog sin historias reconocibles")
        return 1
    for linea in contenido.splitlines():
        if re.match(r"^\s*[-*]\s+", linea) and CLAVE.search(linea) and not FASE.match(linea):
            anotar("error", "Casilla inválida en el backlog")
            fallas += 1
    vistas = set()
    for clave, tachada, link in items:
        if clave in vistas:
            anotar("error", f"Historia repetida: {clave}")
            fallas += 1
        vistas.add(clave)
        spec = spec_de(clave, link)
        if spec is None:
            if tachada or link:
                anotar("error", f"{clave} sin spec válido para esta historia.")
                fallas += 1
            continue
        criterios = {int(n) for n in CRITERIO.findall(spec.read_text(encoding="utf-8", errors="ignore"))}
        cubiertos = tests_por_criterio(clave)
        if tachada and not criterios:
            anotar("error", f"{clave} sin criterios")
            fallas += 1
            continue
        faltan = criterios - cubiertos
        if tachada and faltan:
            anotar("error", f"{clave} está tachada y le faltan tests: {lista(faltan)}.")
            fallas += 1
        elif tachada:
            print(f"{clave}: tachada, {len(criterios)} criterios con test.")
        elif criterios and not faltan and clave.lower() in rama.lower():
            anotar("warning", f"{clave}: todos los criterios tienen test y la casilla sigue sin tachar. "
                              "Si este PR cierra la fase, se tacha en el mismo PR.")
        elif criterios:
            anotar("notice", f"{clave} (sin tachar): con test {lista(criterios - faltan)}; sin test {lista(faltan)}.")
    return 1 if fallas else 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
