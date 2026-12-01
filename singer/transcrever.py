"""Transcricao simples de melodia (audio -> MIDI) com librosa pYIN."""

from __future__ import annotations

from pathlib import Path

import librosa
import numpy as np

from .midi_io import escrever_midi_simples


def estimar_bpm(caminho_audio: str | Path) -> float:
    y, sr = librosa.load(str(caminho_audio), sr=22050, mono=True)
    tempo, _ = librosa.beat.beat_track(y=y, sr=sr)
    if np.ndim(tempo):
        tempo = float(tempo[0]) if len(tempo) else 120.0
    if not tempo or tempo <= 0:
        tempo = 120.0
    return float(tempo)


def hz_para_midi(hz: float) -> int:
    return int(round(69 + 12 * np.log2(hz / 440.0)))


def transcrever_audio_para_notas(caminho_audio: str | Path, bpm: float | None = None) -> tuple[list[dict], float]:
    y, sr = librosa.load(str(caminho_audio), sr=22050, mono=True)
    if bpm is None:
        bpm = estimar_bpm(caminho_audio)
    f0, voiced_flag, voiced_prob = librosa.pyin(y, fmin=librosa.note_to_hz("C2"), fmax=librosa.note_to_hz("C7"), sr=sr)
    times = librosa.times_like(f0, sr=sr)
    # segmenta notas contiguas com mesmo pitch MIDI
    notas: list[dict] = []
    atual: dict | None = None
    for t, hz, v in zip(times, f0, voiced_flag):
        if not v or hz is None or np.isnan(hz):
            if atual is not None:
                notas.append(atual)
                atual = None
            continue
        midi = hz_para_midi(float(hz))
        if atual is not None and atual["pitch"] == midi and t - atual["_ultimo"] <= 0.12:
            atual["duracao"] = t + (times[1] - times[0]) - atual["inicio"]
            atual["_ultimo"] = t
        else:
            if atual is not None:
                notas.append(atual)
            atual = {"pitch": midi, "inicio": float(t), "duracao": float(times[1] - times[0]) if len(times) > 1 else 0.1, "velocidade": 80, "_ultimo": float(t)}
    if atual is not None:
        notas.append(atual)
    for n in notas:
        n.pop("_ultimo", None)
    # remove notas muito curtas
    notas = [n for n in notas if n["duracao"] >= 0.06]
    # quantiza para grade de semicolcheia (aprox)
    beat = 60.0 / bpm
    grid = beat / 4.0
    for n in notas:
        n["inicio"] = round(n["inicio"] / grid) * grid
        n["duracao"] = max(grid, round(n["duracao"] / grid) * grid)
    return notas, float(bpm)


def transcrever_audio_para_midi(caminho_audio: str | Path, saida: str | Path, bpm: float | None = None) -> tuple[Path, float, list[dict]]:
    notas, bpm_usado = transcrever_audio_para_notas(caminho_audio, bpm)
    saida = escrever_midi_simples(notas, saida, bpm_usado)
    return Path(saida), bpm_usado, notas
