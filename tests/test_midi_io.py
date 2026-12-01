import tempfile
from pathlib import Path

from singer.midi_io import escrever_midi_simples, ler_midi, notas_do_midi, bpm_do_midi


def test_escrever_e_ler_midi():
    notas = [{"pitch": 60, "inicio": 0.0, "duracao": 0.5},
             {"pitch": 62, "inicio": 0.5, "duracao": 0.5}]
    with tempfile.TemporaryDirectory() as d:
        p = Path(d) / "t.mid"
        escrever_midi_simples(notas, p, 120.0)
        midi = ler_midi(p)
        assert bpm_do_midi(midi) == 120.0
        lidas = notas_do_midi(midi)
        assert len(lidas) == 2
        assert {n["pitch"] for n in lidas} == {60, 62}
