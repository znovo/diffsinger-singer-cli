import json
import tempfile
from pathlib import Path

from singer import bancos, cli
from singer.cli import cmd_align, cmd_list_voices


def test_list_voices(capsys, monkeypatch):
    monkeypatch.setattr(cli, "listar_bancos", lambda: [{"id": "X", "idiomas": ["en"], "voice_colors": ["C"]}])
    args = type("A", (), {})()
    cmd_list_voices(args)
    out = capsys.readouterr().out
    assert "X" in out


def test_align_midi(tmp_path, capsys):
    import mido
    mid = mido.MidiFile()
    tr = mido.MidiTrack()
    mid.tracks.append(tr)
    tr.append(mido.MetaMessage("set_tempo", tempo=mido.bpm2tempo(120), time=0))
    tr.append(mido.Message("note_on", note=60, velocity=80, time=0))
    tr.append(mido.Message("note_off", note=60, velocity=0, time=480))
    tr.append(mido.MetaMessage("end_of_track", time=0))
    midi_path = tmp_path / "t.mid"
    mid.save(str(midi_path))
    letra = tmp_path / "letra.txt"
    letra.write_text("la", encoding="utf-8")
    out = tmp_path / "alinhado.json"
    args = type("A", (), {})()
    args.input = str(midi_path)
    args.lyrics_file = str(letra)
    args.lyrics_text = None
    args.lang = "en"
    args.output = str(out)
    args.output_dir = str(tmp_path)
    args.bpm = None
    cmd_align(args)
    data = json.loads(out.read_text(encoding="utf-8"))
    assert data[0]["silaba"] == "la"
