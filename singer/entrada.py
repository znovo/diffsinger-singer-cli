"""Entrada: deteccao de formato, normalizacao de audio e nomes de saida."""

from __future__ import annotations

import os
import re
import shutil
import subprocess
from pathlib import Path

EXTENSOES_AUDIO = {".mp3", ".wav", ".flac", ".ogg", ".m4a", ".aac"}
EXTENSOES_MIDI = {".mid", ".midi"}


def tipo_entrada(caminho: str | Path) -> str:
    ext = Path(caminho).suffix.lower()
    if ext in EXTENSOES_MIDI:
        return "midi"
    if ext in EXTENSOES_AUDIO:
        return "audio"
    raise ValueError(f"Formato nao suportado: {ext}")


def slug_nome(caminho: str | Path) -> str:
    base = Path(caminho).stem
    base = re.sub(r"[^\w\-]+", "_", base, flags=re.UNICODE)
    base = re.sub(r"_+", "_", base).strip("_")
    return base or "musica"


def normalizar_audio(entrada: str | Path, saida: str | Path, sr: int = 44100) -> Path:
    entrada = Path(entrada)
    saida = Path(saida)
    saida.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        "ffmpeg", "-nostdin", "-y", "-i", str(entrada),
        "-vn", "-ac", "1", "-ar", str(sr), "-f", "wav", str(saida),
    ]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return saida


def garantir_pasta(pasta: str | Path) -> Path:
    p = Path(pasta)
    p.mkdir(parents=True, exist_ok=True)
    return p


def caminho_ou_render() -> Path:
    env = os.environ.get("OU_RENDER_EXE")
    if env:
        p = Path(env)
        if p.exists():
            return p
    found = shutil.which("ou-render") or shutil.which("ou-render.exe")
    if found:
        return Path(found)
    openutau_dir = os.environ.get("OPENUTAU_DIR")
    candidatos = []
    if openutau_dir:
        candidatos.append(Path(openutau_dir) / "bin" / "ou-render.exe")
        candidatos.append(Path(openutau_dir) / "ou-render.exe")
    candidatos.append(Path("ou-render.exe"))
    for c in candidatos:
        if c.exists():
            return c
    raise FileNotFoundError(
        "ou-render.exe nao encontrado. Defina OU_RENDER_EXE ou OPENUTAU_DIR."
    )


def dotnet_root() -> str | None:
    return os.environ.get("DOTNET_ROOT")


def executar_ou_render(args: list[str]) -> subprocess.CompletedProcess:
    exe = caminho_ou_render()
    env = dict(os.environ)
    dr = dotnet_root()
    if dr:
        env["DOTNET_ROOT"] = dr
    return subprocess.run([str(exe), *args], env=env, capture_output=True, text=True)
