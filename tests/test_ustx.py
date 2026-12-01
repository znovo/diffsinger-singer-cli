import tempfile
from pathlib import Path

import yaml

from singer.ustx import construir_ustx


def test_construir_ustx():
    notas = [{"pitch": 60, "inicio": 0.0, "duracao": 0.5, "silaba": "la"}]
    with tempfile.TemporaryDirectory() as d:
        p = Path(d) / "t.ustx"
        construir_ustx(notas, 120.0, "BANCO", "OpenUtau.Core.DiffSinger.DiffSingerEnglishPhonemizer", p)
        data = yaml.safe_load(p.read_text(encoding="utf-8"))
        assert data["bpm"] == 120.0
        assert data["tracks"][0]["singer"] == "BANCO"
        assert data["voice_parts"][0]["notes"][0]["lyric"] == "la"
