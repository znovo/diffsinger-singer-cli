"""CLI 'singer'."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from .alinhar import alinhar_texto_notas, salvar_alinhado
from .bancos import listar_bancos, resolver_banco, phonemizer_para_idioma
from .entrada import (slug_nome, tipo_entrada, normalizar_audio, garantir_pasta,
                      caminho_ou_render)
from .letra import ler_letra
from .midi_io import ler_midi, notas_do_midi, bpm_do_midi, escrever_midi_simples
from .mixar import mixar, exportar_mp3
from .render import renderizar_ustx
from .separar import separar_vocal
from .transcrever import transcrever_audio_para_midi, transcrever_audio_para_notas
from .ustx import construir_ustx


def _saida_base(entrada: str | None, pasta: Path) -> str:
    if entrada:
        return slug_nome(entrada)
    return "musica"


def cmd_list_voices(args):
    for b in listar_bancos():
        print(f"{b['id']}  idiomas={b['idiomas']}  cores={b['voice_colors']}")


def cmd_separate(args):
    res = separar_vocal(args.input, args.output_dir)
    print(res)


def cmd_transcribe(args):
    entrada = Path(args.input)
    pasta = garantir_pasta(args.output_dir)
    base = _saida_base(str(entrada), pasta)
    saida = Path(args.output) if args.output else pasta / f"{base}_melodia.mid"
    if tipo_entrada(entrada) == "midi":
        print("Entrada ja e MIDI; nada a transcrever.")
        return
    # normaliza audio
    norm = pasta / f"{base}_norm.wav"
    normalizar_audio(entrada, norm)
    # separacao opcional
    vocal = norm
    if args.separate:
        r = separar_vocal(norm, pasta)
        if r.get("vocal"):
            vocal = r["vocal"]
    bpm = args.bpm
    out, bpm_usado, notas = transcrever_audio_para_midi(vocal, saida, bpm)
    print(f"MIDI salvo: {out} (bpm={bpm_usado:.1f}, notas={len(notas)})")


def cmd_align(args):
    entrada = Path(args.input)
    pasta = garantir_pasta(args.output_dir)
    base = _saida_base(str(entrada), pasta)
    if entrada.suffix.lower() in {".mid", ".midi"}:
        midi = ler_midi(entrada)
        notas = notas_do_midi(midi)
        bpm = bpm_do_midi(midi)
    else:
        notas = json.loads(Path(entrada).read_text(encoding="utf-8"))
        bpm = args.bpm or 120.0
    texto = ler_letra(args.lyrics_file, args.lyrics_text)
    idioma = args.lang or "en"
    notas_alinhadas, avisos = alinhar_texto_notas(notas, texto, idioma)
    for a in avisos:
        print("AVISO:", a)
    saida = Path(args.output) if args.output else pasta / f"{base}_letras_alinhadas.json"
    salvar_alinhado(str(saida), notas_alinhadas)
    # salva bpm no projeto? apenas notas
    print(f"Alinhamento salvo: {saida} ({len(notas_alinhadas)} notas)")


def _carregar_notas(entrada, args):
    entrada = Path(entrada)
    if entrada.suffix.lower() in {".mid", ".midi"}:
        midi = ler_midi(entrada)
        notas = notas_do_midi(midi)
        bpm = bpm_do_midi(midi)
        return notas, bpm, entrada
    # json
    notas = json.loads(entrada.read_text(encoding="utf-8"))
    bpm = args.bpm or 120.0
    return notas, bpm, entrada


def cmd_sing(args):
    entrada = Path(args.input)
    pasta = garantir_pasta(args.output_dir)
    base = _saida_base(str(entrada), pasta)
    notas, bpm, _ = _carregar_notas(entrada, args)
    # alinhamento de letra se fornecida
    if args.lyrics_file or args.lyrics_text:
        texto = ler_letra(args.lyrics_file, args.lyrics_text)
        idioma = args.lang or "en"
        notas, avisos = alinhar_texto_notas(notas, texto, idioma)
        for a in avisos:
            print("AVISO:", a)
    else:
        for n in notas:
            n.setdefault("silaba", "-")
        idioma = args.lang or "en"
    banco = resolver_banco(args.voice)
    phon = phonemizer_para_idioma(banco, idioma)
    ustx = pasta / f"{base}.ustx"
    construir_ustx(notas, bpm, banco.name, phon, ustx, lead_in_beats=args.lead_in, nome=base)
    saida = Path(args.output) if args.output else pasta / f"{base}_voz.wav"
    renderizar_ustx(ustx, saida, natural_pitch=not args.no_natural_pitch)
    print(f"Voz salva: {saida}")
    # salva projeto
    proj = pasta / f"{base}_projeto.json"
    proj.write_text(json.dumps({"ustx": str(ustx), "wav": str(saida), "bpm": bpm, "voice": banco.name,
                                "lang": idioma, "phonemizer": phon}, ensure_ascii=False, indent=2), encoding="utf-8")


def cmd_render(args):
    saida = Path(args.output) if args.output else Path(args.input).with_suffix(".wav")
    renderizar_ustx(args.input, saida, natural_pitch=not args.no_natural_pitch)
    print(f"Render salvo: {saida}")


def cmd_mix(args):
    pasta = garantir_pasta(args.output_dir) if args.output_dir else Path(args.voice).parent
    base = slug_nome(args.voice)
    saida = Path(args.output) if args.output else pasta / f"{base}_mix.wav"
    mixar(args.voice, args.instrumental, saida, ganho_voz=args.voice_gain,
          ganho_inst=args.inst_gain, normalizar=not args.no_normalize)
    if args.mp3:
        exportar_mp3(saida, saida.with_suffix(".mp3"))
    print(f"Mix salvo: {saida}")


def cmd_pipeline(args):
    entrada = Path(args.input)
    pasta = garantir_pasta(args.output_dir)
    base = _saida_base(str(entrada), pasta)
    idioma = args.lang or "en"

    # 1) obter audio normalizado / midi
    if tipo_entrada(entrada) == "audio":
        norm = pasta / f"{base}_norm.wav"
        normalizar_audio(entrada, norm)
        vocal = norm
        instrumental = None
        if args.separate or args.mix:
            r = separar_vocal(norm, pasta)
            if r.get("vocal"):
                vocal = r["vocal"]
            instrumental = r.get("instrumental")
        # transcreve
        melodia = pasta / f"{base}_melodia.mid"
        transcrever_audio_para_midi(vocal, melodia, args.bpm)
        midi_path = melodia
    else:
        midi_path = entrada
        instrumental = Path(args.instrumental) if args.instrumental else None

    # 2) notas
    midi = ler_midi(midi_path)
    notas = notas_do_midi(midi)
    bpm = bpm_do_midi(midi) if args.bpm is None else args.bpm

    # 3) letra
    if args.lyrics_file or args.lyrics_text:
        texto = ler_letra(args.lyrics_file, args.lyrics_text)
        notas, avisos = alinhar_texto_notas(notas, texto, idioma)
        for a in avisos:
            print("AVISO:", a)
        alinhado = pasta / f"{base}_letras_alinhadas.json"
        salvar_alinhado(str(alinhado), notas)
    else:
        for n in notas:
            n.setdefault("silaba", "-")

    # 4) sing
    banco = resolver_banco(args.voice)
    phon = phonemizer_para_idioma(banco, idioma)
    ustx = pasta / f"{base}.ustx"
    construir_ustx(notas, bpm, banco.name, phon, ustx, lead_in_beats=args.lead_in, nome=base)
    voz = pasta / f"{base}_voz.wav"
    renderizar_ustx(ustx, voz, natural_pitch=not args.no_natural_pitch)

    # 5) mix
    if args.mix:
        inst = instrumental
        if inst is None and args.instrumental:
            inst = Path(args.instrumental)
        if inst is not None:
            mix = pasta / f"{base}_mix.wav"
            mixar(voz, inst, mix)
            print(f"Mix salvo: {mix}")
        else:
            print("Sem instrumental disponivel; mix nao gerado.")

    print(f"Voz salva: {voz}")


def cmd_serve_mcp(args):
    from .mcp_servidor import main as servir
    servir()


def main(argv=None):
    parser = argparse.ArgumentParser(prog="singer", description="Canto com DiffSinger (CLI)")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("list-voices")
    p.set_defaults(func=cmd_list_voices)

    p = sub.add_parser("separate")
    p.add_argument("input")
    p.add_argument("--output-dir", default=".")
    p.set_defaults(func=cmd_separate)

    p = sub.add_parser("transcribe")
    p.add_argument("input")
    p.add_argument("--output")
    p.add_argument("--output-dir", default=".")
    p.add_argument("--bpm", type=float)
    p.add_argument("--separate", action="store_true")
    p.set_defaults(func=cmd_transcribe)

    p = sub.add_parser("align")
    p.add_argument("input")
    p.add_argument("--lyrics-file")
    p.add_argument("--lyrics-text")
    p.add_argument("--lang", default="en")
    p.add_argument("--output")
    p.add_argument("--output-dir", default=".")
    p.add_argument("--bpm", type=float)
    p.set_defaults(func=cmd_align)

    p = sub.add_parser("sing")
    p.add_argument("input")
    p.add_argument("--lyrics-file")
    p.add_argument("--lyrics-text")
    p.add_argument("--lang", default="en")
    p.add_argument("--voice")
    p.add_argument("--output")
    p.add_argument("--output-dir", default=".")
    p.add_argument("--bpm", type=float)
    p.add_argument("--lead-in", type=int, default=4)
    p.add_argument("--no-natural-pitch", action="store_true")
    p.set_defaults(func=cmd_sing)

    p = sub.add_parser("render")
    p.add_argument("input")
    p.add_argument("--output")
    p.add_argument("--no-natural-pitch", action="store_true")
    p.set_defaults(func=cmd_render)

    p = sub.add_parser("mix")
    p.add_argument("voice")
    p.add_argument("--instrumental")
    p.add_argument("--output")
    p.add_argument("--output-dir")
    p.add_argument("--voice-gain", type=float, default=1.0)
    p.add_argument("--inst-gain", type=float, default=0.7)
    p.add_argument("--no-normalize", action="store_true")
    p.add_argument("--mp3", action="store_true")
    p.set_defaults(func=cmd_mix)

    p = sub.add_parser("pipeline")
    p.add_argument("input")
    p.add_argument("--lyrics-file")
    p.add_argument("--lyrics-text")
    p.add_argument("--lang", default="en")
    p.add_argument("--voice")
    p.add_argument("--output-dir", default=".")
    p.add_argument("--bpm", type=float)
    p.add_argument("--lead-in", type=int, default=4)
    p.add_argument("--no-natural-pitch", action="store_true")
    p.add_argument("--mix", action="store_true")
    p.add_argument("--separate", action="store_true")
    p.add_argument("--instrumental")
    p.set_defaults(func=cmd_pipeline)

    p = sub.add_parser("serve-mcp")
    p.set_defaults(func=cmd_serve_mcp)

    args = parser.parse_args(argv)
    args.func(args)


if __name__ == "__main__":
    main()
