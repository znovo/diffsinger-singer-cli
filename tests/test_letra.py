import tempfile
from pathlib import Path

from singer.letra import ler_letra, silabificar_texto, silabificar_palavra
from singer.alinhar import alinhar_texto_notas, salvar_alinhado


def test_ler_letra_arquivo():
    with tempfile.TemporaryDirectory() as d:
        p = Path(d) / "letra.txt"
        p.write_text("hel lo world", encoding="utf-8")
        assert ler_letra(str(p)) == "hel lo world"


def test_ler_letra_texto_livre():
    assert ler_letra(None, "a b c") == "a b c"


def test_silabificar_texto_espacos():
    assert silabificar_texto("hel lo world", "en") == ["hel", "lo", "world"]


def test_silabificar_palavra_portugues():
    assert silabificar_palavra("casa", "pt") == ["ca", "sa"]


def test_alinhar_texto_notas():
    notas = [{"pitch": 60, "inicio": 0.0, "duracao": 0.5},
             {"pitch": 62, "inicio": 0.5, "duracao": 0.5}]
    alinhadas, avisos = alinhar_texto_notas(notas, "hel lo", "en")
    assert [n["silaba"] for n in alinhadas] == ["hel", "lo"]
    assert avisos == []


def test_salvar_alinhado(tmp_path):
    notas = [{"pitch": 60, "silaba": "la"}]
    out = tmp_path / "out.json"
    salvar_alinhado(str(out), notas)
    assert out.read_text(encoding="utf-8").strip().startswith("[")
