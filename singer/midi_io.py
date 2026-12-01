"""Leitura/escrita MIDI e utilidades de tempo."""

from __future__ import annotations

from pathlib import Path

import mido


def ler_midi(caminho: str | Path) -> mido.MidiFile:
    return mido.MidiFile(str(caminho))


def notas_do_midi(midi: mido.MidiFile) -> list[dict]:
    """Extrai notas com inicio/duracao em segundos e pitch MIDI."""
    ticks_por_beat = midi.ticks_per_beat
    notas: list[dict] = []
    for track in midi.tracks:
        tempo = 500000  # 120 BPM default
        tempo_abs = 0
        eventos: list[tuple[int, int, int, str]] = []
        for msg in track:
            tempo_abs += msg.time
            if msg.type == "set_tempo":
                tempo = msg.tempo
            elif msg.type == "note_on" and getattr(msg, "velocity", 0) > 0:
                eventos.append((tempo_abs, msg.note, msg.velocity, "on"))
            elif msg.type == "note_off" or (msg.type == "note_on" and getattr(msg, "velocity", 0) == 0):
                eventos.append((tempo_abs, msg.note, 0, "off"))
        # emparelha on/off por nota (simples, nao aninhado)
        abertos: dict[int, int] = {}
        for t, nota, vel, tipo in eventos:
            if tipo == "on":
                abertos[nota] = t
            elif tipo == "off" and nota in abertos:
                inicio_ticks = abertos.pop(nota)
                # converte ticks -> segundos usando tempo constante (aprox)
                inicio_s = mido.tick2second(inicio_ticks, ticks_por_beat, tempo)
                dur_s = mido.tick2second(t - inicio_ticks, ticks_por_beat, tempo)
                if dur_s > 0:
                    notas.append({"pitch": nota, "inicio": inicio_s, "duracao": dur_s, "velocidade": vel})
    notas.sort(key=lambda n: (n["inicio"], n["pitch"]))
    return notas


def bpm_do_midi(midi: mido.MidiFile) -> float:
    for track in midi.tracks:
        for msg in track:
            if msg.type == "set_tempo":
                return mido.tempo2bpm(msg.tempo)
    return 120.0


def escrever_midi_simples(notas: list[dict], saida: str | Path, bpm: float = 120.0) -> Path:
    """Escreve MIDI tipo 0 com notas (pitch, inicio, duracao em segundos)."""
    midi = mido.MidiFile()
    track = mido.MidiTrack()
    midi.tracks.append(track)
    track.append(mido.MetaMessage("set_tempo", tempo=mido.bpm2tempo(bpm), time=0))
    # converte segundos -> ticks
    ticks_por_beat = midi.ticks_per_beat
    tempo = mido.bpm2tempo(bpm)
    eventos: list[tuple[int, int, int]] = []  # (tick, tipo, pitch) tipo 1=on 0=off
    for n in notas:
        on = mido.second2tick(n["inicio"], ticks_por_beat, tempo)
        off = mido.second2tick(n["inicio"] + n["duracao"], ticks_por_beat, tempo)
        eventos.append((on, 1, n["pitch"]))
        eventos.append((off, 0, n["pitch"]))
    eventos.sort(key=lambda e: (e[0], e[1]))
    t_prev = 0
    for tick, tipo, pitch in eventos:
        delta = tick - t_prev
        if tipo == 1:
            track.append(mido.Message("note_on", note=pitch, velocity=80, time=delta))
        else:
            track.append(mido.Message("note_off", note=pitch, velocity=0, time=delta))
        t_prev = tick
    track.append(mido.MetaMessage("end_of_track", time=0))
    saida = Path(saida)
    saida.parent.mkdir(parents=True, exist_ok=True)
    midi.save(str(saida))
    return saida
