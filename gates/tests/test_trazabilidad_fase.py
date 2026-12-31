"""La evidencia de otra fase no puede satisfacer requisitos locales."""
from pathlib import Path

import pytest

from gates.trazabilidad_fase import faltantes, main


@pytest.fixture
def fase(tmp_path):
    spec = tmp_path / "spec.md"
    spec.write_text("- **R1.** When x, the system shall y.\n- **R2.** When z, the system shall w.\n", encoding="utf-8")
    tests = tmp_path / "tests" / "mda2"
    tests.mkdir(parents=True)
    (tests / "test_local.py").write_text("def test_r1_local(): pass\n", encoding="utf-8")
    (tests.parent / "test_otra_fase.py").write_text("def test_r2_otra(): pass\n", encoding="utf-8")
    return spec, tests


def test_no_cuenta_requisitos_de_otra_fase(fase):
    assert faltantes(*fase) == {2}
    assert main([str(p) for p in fase]) == 1


def test_todos_los_requisitos_locales_pasan(fase):
    spec, tests = fase
    (tests / "test_otra.py").write_text("def test_r2_local(): pass\n", encoding="utf-8")
    assert main([str(spec), str(tests)]) == 0


def test_rechaza_carpeta_inexistente(fase):
    with pytest.raises(ValueError):
        faltantes(fase[0], Path("no-existe-esta-carpeta"))
