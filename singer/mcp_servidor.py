"""Servidor MCP (stdio) para outros agentes."""

from __future__ import annotations

import asyncio
import json
from pathlib import Path

from mcp.server.mcpserver import MCPServer
from mcp.server.stdio import stdio_server

from .bancos import listar_bancos, resolver_banco, phonemizer_para_idioma
from .cli import (cmd_align, cmd_list_voices, cmd_mix, cmd_pipeline, cmd_render,
                  cmd_separate, cmd_sing, cmd_transcribe)
from .entrada import garantir_pasta


mcp = MCPServer("singer")


def _args(**kw):
    class A: pass
    a = A()
    for k, v in kw.items():
        setattr(a, k, v)
    return a


@mcp.tool(description="Lista bancos de voz DiffSinger instalados.")
def list_voices() -> str:
    return json.dumps(listar_bancos(), ensure_ascii=False, indent=2)


@mcp.tool(description="Separa vocal/instrumental de um audio completo.")
def separate_vocals(input: str, output_dir: str = ".") -> str:
    a = _args(input=input, output_dir=output_dir)
    cmd_separate(a)
    return "ok"


@mcp.tool(description="Transcreve audio para MIDI.")
def transcribe_to_midi(input: str, output: str = "", output_dir: str = ".", bpm: float | None = None, separate: bool = False) -> str:
    a = _args(input=input, output=output or None, output_dir=output_dir, bpm=bpm, separate=separate)
    cmd_transcribe(a)
    return "ok"


@mcp.tool(description="Alinha letra (arquivo ou texto livre) a um MIDI/notas.")
def align_lyrics(input: str, lyrics_file: str | None = None, lyrics_text: str | None = None,
                 lang: str = "en", output: str | None = None, output_dir: str = ".", bpm: float | None = None) -> str:
    a = _args(input=input, lyrics_file=lyrics_file, lyrics_text=lyrics_text, lang=lang,
              output=output, output_dir=output_dir, bpm=bpm)
    cmd_align(a)
    return "ok"


@mcp.tool(description="Canta: MIDI/notas + letra -> WAV com DiffSinger.")
def sing(input: str, lyrics_file: str | None = None, lyrics_text: str | None = None, lang: str = "en",
         voice: str | None = None, output: str | None = None, output_dir: str = ".", bpm: float | None = None,
         lead_in: int = 4, no_natural_pitch: bool = False) -> str:
    a = _args(input=input, lyrics_file=lyrics_file, lyrics_text=lyrics_text, lang=lang, voice=voice,
              output=output, output_dir=output_dir, bpm=bpm, lead_in=lead_in, no_natural_pitch=no_natural_pitch)
    cmd_sing(a)
    return "ok"


@mcp.tool(description="Renderiza um .ustx para WAV.")
def render(input: str, output: str | None = None, no_natural_pitch: bool = False) -> str:
    a = _args(input=input, output=output, no_natural_pitch=no_natural_pitch)
    cmd_render(a)
    return "ok"


@mcp.tool(description="Mixa voz com instrumental.")
def mix(voice: str, instrumental: str | None = None, output: str | None = None, output_dir: str | None = None,
        voice_gain: float = 1.0, inst_gain: float = 0.7, no_normalize: bool = False, mp3: bool = False) -> str:
    a = _args(voice=voice, instrumental=instrumental, output=output, output_dir=output_dir,
              voice_gain=voice_gain, inst_gain=inst_gain, no_normalize=no_normalize, mp3=mp3)
    cmd_mix(a)
    return "ok"


@mcp.tool(description="Pipeline completo: MP3/MIDI + letra -> voz (+mix).")
def pipeline(input: str, lyrics_file: str | None = None, lyrics_text: str | None = None, lang: str = "en",
             voice: str | None = None, output_dir: str = ".", bpm: float | None = None, lead_in: int = 4,
             no_natural_pitch: bool = False, mix: bool = False, separate: bool = False,
             instrumental: str | None = None) -> str:
    a = _args(input=input, lyrics_file=lyrics_file, lyrics_text=lyrics_text, lang=lang, voice=voice,
              output_dir=output_dir, bpm=bpm, lead_in=lead_in, no_natural_pitch=no_natural_pitch,
              mix=mix, separate=separate, instrumental=instrumental)
    cmd_pipeline(a)
    return "ok"


async def main_async():
    await mcp.run_stdio_async()


def main():
    asyncio.run(main_async())


if __name__ == "__main__":
    main()