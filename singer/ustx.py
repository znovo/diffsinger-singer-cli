"""Construcao de projeto .ustx (OpenUtau) a partir de notas."""

from __future__ import annotations

from pathlib import Path

import yaml


def construir_ustx(
    notas: list[dict],
    bpm: float,
    singer: str,
    phonemizer: str,
    saida_ustx: str | Path,
    lead_in_beats: int = 4,
    nome: str = "sing",
) -> Path:
    saida_ustx = Path(saida_ustx)
    saida_ustx.parent.mkdir(parents=True, exist_ok=True)
    resolution = 480
    beat_sec = 60.0 / bpm
    sec_to_tick = lambda s: int(round(s / beat_sec * resolution))

    lead_in_ticks = lead_in_beats * resolution
    max_end_sec = max((n["inicio"] + n["duracao"] for n in notas), default=0.0)
    total_ticks = sec_to_tick(max_end_sec) + lead_in_ticks + resolution * 2

    notes_ustx = []
    for n in notas:
        dur_ticks = max(1, sec_to_tick(n["duracao"]))
        pos_ticks = sec_to_tick(n["inicio"])
        notes_ustx.append({
            "position": pos_ticks,
            "duration": dur_ticks,
            "tone": int(n["pitch"]),
            "lyric": str(n.get("silaba", n.get("letra", "-"))),
            "pitch": {"data": [{"x": -25, "y": 0, "shape": "io"}, {"x": 25, "y": 0, "shape": "io"}], "snap_first": True},
            "vibrato": {"length": 0, "period": 175, "depth": 25, "in": 10, "out": 10, "shift": 0, "drift": 0, "vol_link": 0},
            "tuning": 0,
            "phoneme_expressions": [],
            "phoneme_overrides": [],
        })

    projeto = {
        "name": nome,
        "ustx_version": "0.10",
        "resolution": resolution,
        "bpm": bpm,
        "beat_per_bar": 4,
        "beat_unit": 4,
        "time_signatures": [{"bar_position": 0, "beat_per_bar": 4, "beat_unit": 4}],
        "tempos": [{"position": 0, "bpm": bpm}],
        "tracks": [{
            "singer": singer,
            "phonemizer": phonemizer,
            "renderer_settings": {},
            "track_name": "voice",
            "track_color": "Blue",
            "mute": False,
            "solo": False,
            "volume": 0,
            "pan": 0,
        }],
        "voice_parts": [{
            "duration": total_ticks,
            "name": nome,
            "comment": "",
            "track_no": 0,
            "position": lead_in_ticks,
            "notes": notes_ustx,
            "curves": [],
            "masked_curves": [],
        }],
        "wave_parts": [],
    }

    with saida_ustx.open("w", encoding="utf-8") as f:
        yaml.safe_dump(projeto, f, sort_keys=False, allow_unicode=True, default_flow_style=False)
    return saida_ustx
