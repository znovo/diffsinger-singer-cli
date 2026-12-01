"""Alinhamento de silabas a notas."""

from __future__ import annotations

from .letra import silabificar_texto


def alinhar_silabas_notas(notas: list[dict], silabas: list[str]) -> tuple[list[dict], list[str]]:
    """Atribui uma silaba por nota, na ordem. Restos viram 'R'/'-'. Avisa truncamento/excesso."""
    avisos: list[str] = []
    if len(silabas) > len(notas):
        avisos.append(f"Mais silabas ({len(silabas)}) do que notas ({len(notas)}): truncando.")
        silabas = silabas[: len(notas)]
    if len(silabas) < len(notas):
        avisos.append(f"Menos silabas ({len(silabas)}) do que notas ({len(notas)}): completando com '-'.")
    resultado = []
    for i, n in enumerate(notas):
        copia = dict(n)
        if i < len(silabas):
            copia["silaba"] = silabas[i]
        else:
            copia["silaba"] = "-"
        resultado.append(copia)
    return resultado, avisos


def alinhar_texto_notas(notas: list[dict], texto: str, idioma: str = "en") -> tuple[list[dict], list[str]]:
    silabas = silabificar_texto(texto, idioma)
    return alinhar_silabas_notas(notas, silabas)


from pathlib import Path
import json

def salvar_alinhado(caminho: str, notas: list[dict]) -> None:
    Path(caminho).write_text(json.dumps(notas, ensure_ascii=False, indent=2), encoding="utf-8")
