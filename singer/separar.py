"""Separacao vocal/instrumental (opcional)."""

from __future__ import annotations

import shutil
import subprocess
from pathlib import Path


def demucs_disponivel() -> bool:
    return shutil.which("demucs") is not None


def separar_vocal(caminho_audio: str | Path, pasta_saida: str | Path) -> dict[str, Path | None]:
    """Tenta separar com demucs. Se indisponivel, retorna None e avisa."""
    caminho_audio = Path(caminho_audio)
    pasta_saida = Path(pasta_saida)
    pasta_saida.mkdir(parents=True, exist_ok=True)
    if not demucs_disponivel():
        return {"vocal": None, "instrumental": None, "aviso": "demucs nao encontrado; usando audio original."}
    cmd = ["demucs", "-o", str(pasta_saida), str(caminho_audio)]
    subprocess.run(cmd, check=True)
    # demucs cria pasta com nome do modelo
    candidatos = list(pasta_saida.rglob("vocals.wav"))
    if not candidatos:
        return {"vocal": None, "instrumental": None, "aviso": "demucs nao gerou vocals.wav."}
    vocal = candidatos[0]
    instrumental = vocal.parent / "no_vocals.wav"
    if not instrumental.exists():
        instrumental = None
    return {"vocal": vocal, "instrumental": instrumental, "aviso": None}
