"""Mixagem de voz com instrumental."""

from __future__ import annotations

import subprocess
from pathlib import Path

import numpy as np
import soundfile as sf


def carregar_wav(caminho: str | Path):
    data, sr = sf.read(str(caminho), dtype="float32", always_2d=True)
    return data, sr


def mixar(voz: str | Path, instrumental: str | Path | None, saida: str | Path,
          ganho_voz: float = 1.0, ganho_inst: float = 0.7, normalizar: bool = True) -> Path:
    v, srv = carregar_wav(voz)
    if instrumental:
        i, sri = carregar_wav(instrumental)
        if sri != srv:
            # reamostra simples via ffmpeg nao implementado; assume mesma sr
            pass
        n = max(len(v), len(i))
        if len(v) < n:
            v = np.pad(v, ((0, n - len(v)), (0, 0)))
        if len(i) < n:
            i = np.pad(i, ((0, n - len(i)), (0, 0)))
        mix = v * ganho_voz + i * ganho_inst
    else:
        mix = v * ganho_voz
    if normalizar:
        pico = np.max(np.abs(mix)) if mix.size else 1.0
        if pico > 0:
            mix = mix * (0.95 / pico)
    saida = Path(saida)
    saida.parent.mkdir(parents=True, exist_ok=True)
    sf.write(str(saida), mix.astype("float32"), srv, subtype="PCM_16")
    return saida


def exportar_mp3(wav: str | Path, mp3: str | Path) -> Path:
    wav = Path(wav); mp3 = Path(mp3)
    mp3.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["ffmpeg", "-y", "-i", str(wav), str(mp3)], check=True,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return mp3
