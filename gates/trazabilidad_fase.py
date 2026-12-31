"""Trazabilidad acotada a una fase; evita contar los R de otras fases."""
import argparse
from pathlib import Path

from gates.trazabilidad import CRITERIO, TEST_POR_NOMBRE


def faltantes(spec: Path, tests: Path) -> set[int]:
    requeridos = {int(n) for n in CRITERIO.findall(spec.read_text(encoding="utf-8"))}
    if not requeridos or not tests.is_dir():
        raise ValueError("Se requieren un spec con criterios y una carpeta de tests existente")
    cubiertos = set()
    for archivo in tests.rglob("test_*.py"):
        cubiertos.update(int(n) for n in TEST_POR_NOMBRE.findall(archivo.read_text(encoding="utf-8")))
    return requeridos - cubiertos


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("spec", type=Path)
    parser.add_argument("tests", type=Path)
    args = parser.parse_args(argv)
    try:
        sin_test = faltantes(args.spec, args.tests)
    except (OSError, ValueError) as error:
        parser.error(str(error))
    if sin_test:
        print("Sin test en esta fase: " + ", ".join(f"R{n}" for n in sorted(sin_test)))
        return 1
    print(f"{args.spec}: todos los criterios tienen test en {args.tests}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
