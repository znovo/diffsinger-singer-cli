"""Leitura e preparacao de letra (arquivo ou texto livre)."""

from __future__ import annotations

import re
from pathlib import Path

VOWELS = "aeiouáéíóúâêôãõüöäïëÿyAEIOUÁÉÍÓÚÂÊÔÃÕÜÖÄÏËŸY"


def ler_letra(caminho_ou_texto: str | None, texto_livre: str | None = None) -> str:
    if texto_livre:
        return texto_livre
    if caminho_ou_texto:
        p = Path(caminho_ou_texto)
        if p.exists():
            return p.read_text(encoding="utf-8")
        return caminho_ou_texto
    return ""


def ler_lrc(caminho: str | Path) -> list[tuple[float, str]]:
    """Le LRC simples: [mm:ss.xx] texto."""
    out = []
    for line in Path(caminho).read_text(encoding="utf-8").splitlines():
        m = re.match(r"\[(\d+):(\d+(?:\.\d+)?)\]\s*(.*)", line.strip())
        if m:
            mm, ss, txt = m.groups()
            t = int(mm) * 60 + float(ss)
            out.append((t, txt))
    return out


def silabificar_palavra(palavra: str, idioma: str = "en") -> list[str]:
    # idiomas CJK: um caractere por "silaba"
    if idioma in {"ja", "ko", "zh"}:
        return list(palavra)
    # Latin: divide em grupos vogal+consoantes (heuristica simples)
    grupos: list[str] = []
    atual = ""
    for ch in palavra:
        atual += ch
        if ch in VOWELS:
            grupos.append(atual)
            atual = ""
    if atual:
        if grupos:
            grupos[-1] += atual
        else:
            grupos.append(atual)
    return grupos or [palavra]


def silabificar_texto(texto: str, idioma: str = "en") -> list[str]:
    silabas: list[str] = []
    for linha in texto.splitlines():
        linha = linha.strip()
        if not linha:
            continue
        for token in linha.split():
            # se o usuario ja separou com espacos, mantem
            if " " in token:
                silabas.extend(token.split())
            else:
                silabas.extend(silabificar_palavra(token, idioma))
    return silabas