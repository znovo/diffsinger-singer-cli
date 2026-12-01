"""Renderizacao via ou-render (processo local, sem servidor MCP)."""

from __future__ import annotations

import subprocess
from pathlib import Path

from .entrada import executar_ou_render


def renderizar_ustx(ustx_path: str | Path, out_wav: str | Path, natural_pitch: bool = True) -> Path:
    u = Path(ustx_path)
    out = Path(out_wav)
    out.parent.mkdir(parents=True, exist_ok=True)
    args = []
    if natural_pitch:
        args.append("--tune")
    args += [str(u), str(out)]
    proc = executar_ou_render(args)
    if proc.returncode != 0:
        raise RuntimeError(f"ou-render falhou:\n{proc.stderr}\n{proc.stdout}")
    # ou-render grava <stem>_<track>.wav
    stem = out.stem
    pasta = out.parent
    candidatos = list(pasta.glob(f"{stem}*.wav"))
    if not candidatos:
        candidatos = list(pasta.glob("*.wav"))
    # prefere arquivo mais recente contendo stem
    escolhido = None
    for c in candidatos:
        if stem in c.stem:
            escolhido = c
            break
    if escolhido is None and candidatos:
        escolhido = max(candidatos, key=lambda p: p.stat().st_mtime)
    if escolhido is None:
        raise FileNotFoundError("Render nao gerou WAV.")
    if escolhido != out:
        escolhido.replace(out)
    return out
