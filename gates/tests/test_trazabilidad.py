import os
import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import trazabilidad  # noqa: E402

SPEC = """# MDA-1 — Tickets

- **R1.** When x, the system shall y.
- **R2.** When z, the system shall w.
"""


@pytest.fixture
def repo(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    monkeypatch.delenv("GITHUB_ACTIONS", raising=False)
    monkeypatch.delenv("GITHUB_HEAD_REF", raising=False)
    (tmp_path / "specs/001-tickets").mkdir(parents=True)
    (tmp_path / "specs/001-tickets/spec.md").write_text(SPEC, encoding="utf-8")
    (tmp_path / "tests").mkdir()
    return tmp_path


def backlog(repo, marca):
    (repo / "specs/backlog.md").write_text(
        f"- [{marca}] [MDA-1](../README.md) Tickets → [spec](001-tickets/spec.md)\n"
        "- [ ] [MDA-2](../README.md) Asignar\n", encoding="utf-8")


def test_fase_tachada_sin_tests_frena(repo, capsys):
    backlog(repo, "x")
    (repo / "tests/test_mda1.py").write_text("def test_r1_crea():\n    pass\n", encoding="utf-8")
    assert trazabilidad.main() == 1
    assert "R2" in capsys.readouterr().out


def test_fase_tachada_con_todos_los_tests_pasa(repo):
    backlog(repo, "x")
    (repo / "tests/test_mda1.py").write_text(
        "def test_r1_crea():\n    assert 1 + 1 == 2\n\ndef test_r2_otra():\n    assert 2 + 2 == 4\n", encoding="utf-8")
    assert trazabilidad.main() == 0


def test_fase_sin_tachar_solo_avisa(repo, capsys):
    backlog(repo, " ")
    assert trazabilidad.main() == 0
    assert "sin test R1, R2" in capsys.readouterr().out


def test_avisa_si_falta_tachar_en_la_rama_de_la_fase(repo, capsys, monkeypatch):
    backlog(repo, " ")
    monkeypatch.setenv("GITHUB_HEAD_REF", "MDA-1-tickets")
    (repo / "tests/test_mda1.py").write_text(
        "def test_r1_crea():\n    assert 1 + 1 == 2\n\ndef test_r2_otra():\n    assert 2 + 2 == 4\n", encoding="utf-8")
    assert trazabilidad.main() == 0
    assert "sigue sin tachar" in capsys.readouterr().out


def test_spec_por_encabezado_sin_link(repo):
    (repo / "specs/backlog.md").write_text("- [x] MDA-1 Tickets\n", encoding="utf-8")
    assert trazabilidad.main() == 1


def test_sin_backlog_frena(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    assert trazabilidad.main() == 1


def test_otras_fases_no_cubren_criterios(repo):
    backlog(repo, "x")
    (repo / "tests/test_mda2.py").write_text("def test_r1_a(): assert 1\ndef test_r2_b(): assert 2\n")
    assert trazabilidad.main() == 1


@pytest.mark.parametrize("texto", [
    "- [] MDA-1 Tickets",
    "- [ ] MDA-1 Tickets\n- [ ] MDA-1 Tickets",
    "- [x] MDA-2 [spec](001-tickets/spec.md)",
    "- [x] MDA-1 [spec](999-inexistente/spec.md)",
    "# Backlog",
])
def test_no_perder_historias_por_error_de_formato(repo, texto):
    (repo / "specs/backlog.md").write_text(texto, encoding="utf-8")
    for n in (1, 2):
        (repo / f"tests/test_mda{n}.py").write_text("def test_r1_a(): assert 1\ndef test_r2_b(): assert 2\n")
    assert trazabilidad.main() == 1


@pytest.mark.parametrize("segunda,esperado", [
    ("def test_r2_real(): assert 2 + 2 == 4", 0),
    ("@pytest.mark.skip(reason='pendiente')\ndef test_r2_omitida(): assert 2 + 2 == 4", 1),
    ("def test_r2_vacia(): pass", 1),
    ("'''\ndef test_r2_texto(): assert 2 + 2 == 4\n'''", 1),
    ("@pytest.mark.parametrize('n', [1, 2])\ndef test_r2_parcial(n):\n"
     "    if n == 2: pytest.skip('pendiente')\n    assert n > 0", 1),
])
def test_exigir_ejecucion_por_criterio(repo, segunda, esperado):
    backlog(repo, "x")
    (repo / "tests/test_mda1.py").write_text(
        "import pytest\ndef test_r1_real(): assert 1 + 1 == 2\n" + segunda + "\n", encoding="utf-8")
    (repo / "tests/test_mda2.py").write_text("def test_r2_otra(): assert 2 + 2 == 4\n")
    proyecto = str(Path(trazabilidad.__file__).resolve().parents[1])
    entorno = dict(os.environ, PYTHONPATH=os.pathsep.join([proyecto, os.getenv("PYTHONPATH", "")]))
    resultado = subprocess.run(
        [sys.executable, "-m", "pytest", "-p", "no:cacheprovider", "-p", "gates.trazabilidad",
         "-q", "tests"], env=entorno, capture_output=True, text=True)
    salida = resultado.stdout + resultado.stderr
    assert resultado.returncode == esperado, salida
    if esperado:
        assert "MDA-1" in salida and "R2" in salida, salida
