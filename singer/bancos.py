"""Bancos de voz DiffSinger (instalados)."""

from __future__ import annotations

import os
from pathlib import Path

import yaml

PHONEMIZER_POR_IDIOMA = {
    "en": "OpenUtau.Core.DiffSinger.DiffSingerEnglishPhonemizer",
    "pt": "OpenUtau.Core.DiffSinger.DiffSingerPortuguesePhonemizer",
    "es": "OpenUtau.Core.DiffSinger.DiffSingerSpanishPhonemizer",
    "it": "OpenUtau.Core.DiffSinger.DiffSingerItalianPhonemizer",
    "ru": "OpenUtau.Core.DiffSinger.DiffSingerRussianPhonemizer",
    "de": "OpenUtau.Core.DiffSinger.DiffSingerGermanPhonemizer",
    "fr": "OpenUtau.Core.DiffSinger.DiffSingerFrenchMillfeuillePhonemizer",
    "ja": "OpenUtau.Core.DiffSinger.DiffSingerJapanesePhonemizer",
    "ko": "OpenUtau.Core.DiffSinger.DiffSingerKoreanPhonemizer",
    "zh": "OpenUtau.Core.DiffSinger.DiffSingerChinesePhonemizer",
}


def pasta_bancos() -> Path:
    env = os.environ.get("SINGER_BANKS_DIR")
    if env:
        return Path(env)
    openutau_dir = os.environ.get("OPENUTAU_DIR")
    if openutau_dir:
        for rel in ("Singers", "bin/Singers"):
            p = Path(openutau_dir) / rel
            if p.exists():
                return p
    candidatos = [
        Path.home() / "Documents" / "OpenUtau" / "Singers",
        Path.home() / "OpenUtau" / "Singers",
        Path("Singers"),
    ]
    for c in candidatos:
        if c.exists():
            return c
    return Path.home() / "Documents" / "OpenUtau" / "Singers"


def listar_bancos() -> list[dict]:
    raiz = pasta_bancos()
    out = []
    if not raiz.exists():
        return out
    for d in sorted(raiz.iterdir()):
        if not d.is_dir():
            continue
        char_file = d / "character.yaml"
        info = {"id": d.name, "path": str(d), "voice_colors": [], "idiomas": [], "phonemizer_padrao": None}
        if char_file.exists():
            try:
                c = yaml.safe_load(char_file.read_text(encoding="utf-8"))
                info["voice_colors"] = [sb.get("color") for sb in c.get("subbanks", []) if sb.get("color")]
                info["phonemizer_padrao"] = c.get("default_phonemizer")
            except Exception:
                pass
        dsdur = d / "dsdur"
        if dsdur.exists():
            info["idiomas"] = sorted({p.stem.replace("dsdict-", "") for p in dsdur.glob("dsdict-*.yaml")})
        out.append(info)
    return out


def resolver_banco(nome: str | None) -> Path:
    if nome is None:
        bancos = listar_bancos()
        if not bancos:
            raise FileNotFoundError("Nenhum banco de voz encontrado. Defina SINGER_BANKS_DIR.")
        return Path(bancos[0]["path"])
    raiz = pasta_bancos()
    if raiz.exists():
        for d in raiz.iterdir():
            if d.is_dir() and (nome.lower() in d.name.lower()):
                return d
    raise FileNotFoundError(f"Banco nao encontrado: {nome}")


def phonemizer_para_idioma(banco: Path, idioma: str) -> str:
    idioma = idioma.lower()
    if idioma in PHONEMIZER_POR_IDIOMA:
        return PHONEMIZER_POR_IDIOMA[idioma]
    char_file = banco / "character.yaml"
    if char_file.exists():
        c = yaml.safe_load(char_file.read_text(encoding="utf-8"))
        if c.get("default_phonemizer"):
            return c["default_phonemizer"]
    return "OpenUtau.Core.DiffSinger.DiffSingerPhonemizer"


def voice_colors(banco: Path) -> list[str]:
    char_file = banco / "character.yaml"
    if not char_file.exists():
        return []
    c = yaml.safe_load(char_file.read_text(encoding="utf-8"))
    return [sb.get("color") for sb in c.get("subbanks", []) if sb.get("color")]
