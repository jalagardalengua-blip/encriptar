#!/usr/bin/env python3
"""
HIERRO Y DIVISA · voces PROVISIONALES sin clave de API (Piper TTS, modelos libres es_ES).

Sirven como pista temporal (temp track) para montar, medir tiempos y probar en Unity
mientras no estén las voces definitivas de ElevenLabs. No sustituyen a la interpretación
final: Piper no entiende las etiquetas de emoción y solo hay tres timbres base de hombre
y uno de mujer, que se diferencian por personaje con tono y velocidad.

Salidas (MP3 mono, 64 kbps):
  05_AUDIO/PROVISIONAL/CHAPTER_XX/<ID>_<PERSONAJE>.mp3   una toma por intervención (con FX si procede)
  05_AUDIO/PROVISIONAL/ESCENAS/<ESCENA>.mp3              escena montada, intervenciones en orden

Modelos (descarga, no se suben a git):
  .piper_voices/es_ES-{davefx-medium,sharvard-medium,carlfm-x_low}.onnx[.json]
  desde huggingface.co/rhasspy/piper-voices (es/es_ES/...)

Uso: python3 tools/provisional_voices.py [--chapter 01]
"""
import csv
import re
import subprocess
import sys
import tempfile
import wave
from pathlib import Path

from piper import PiperVoice
from piper.config import SynthesisConfig

ROOT = Path(__file__).resolve().parent.parent
MODELS = ROOT / ".piper_voices"
OUT = ROOT / "05_AUDIO" / "PROVISIONAL"
TRACKER = ROOT / "04_PRODUCTION_TRACKER" / "VOICE_RECORDING_TRACKER.csv"

# personaje: (modelo, speaker_id, tono, duración de fonema: >1 más lento)
CAST = {
    "ALEJANDRO":         ("davefx-medium",   None, 1.03, 0.95),
    "MANUEL":            ("sharvard-medium", 0,    0.88, 1.12),
    "RICARDO":           ("davefx-medium",   None, 0.93, 1.06),
    "DON ERNESTO":       ("sharvard-medium", 0,    0.82, 1.15),
    "JAVIER":            ("davefx-medium",   None, 1.10, 0.86),
    "LUCÍA":             ("sharvard-medium", 1,    1.00, 0.95),
    "CARMEN":            ("sharvard-medium", 1,    0.90, 0.90),
    "REMEDIOS":          ("sharvard-medium", 1,    1.06, 0.88),
    "ARRANZ":            ("sharvard-medium", 1,    0.93, 1.05),
    "PILAR":             ("sharvard-medium", 1,    1.12, 0.95),
    "MARTA IBARRA":      ("sharvard-medium", 1,    0.96, 0.86),
    "TOÑO":              ("sharvard-medium", 0,    1.08, 1.05),
    "BENÍTEZ":           ("carlfm-x_low",    None, 0.95, 1.10),
    "PADRE JULIÁN":      ("sharvard-medium", 0,    0.85, 1.20),
    "LERMA":             ("carlfm-x_low",    None, 0.85, 1.00),
    "EL RUBIO":          ("davefx-medium",   None, 0.86, 1.00),
    "ORTEGA":            ("carlfm-x_low",    None, 1.05, 1.00),
    "DANI":              ("davefx-medium",   None, 1.12, 0.85),
    "ALCALDE GASPAR":    ("sharvard-medium", 0,    0.92, 0.95),
    "NOTARIO BENAVIDES": ("davefx-medium",   None, 0.90, 1.20),
    "SALAZAR":           ("carlfm-x_low",    None, 1.00, 0.90),
}

FX = {
    "telefono": "highpass=f=300,lowpass=f=3400,acompressor=threshold=-18dB:ratio=4",
    "grabadora": "highpass=f=250,lowpass=f=6000,aecho=0.6:0.3:12:0.15",
    "cinta": "highpass=f=200,lowpass=f=5500,vibrato=f=0.6:d=0.15",
}


def fx_chain(note: str):
    n = note.lower()
    if "vhs" in n or "cinta" in n:
        return FX["cinta"]
    if "grabadora" in n:
        return FX["grabadora"]
    if "teléfono" in n or "telefono" in n or "buzón" in n:
        return FX["telefono"]
    return None


def clean(text: str) -> str:
    t = text.replace("[short pause]", "…").replace("[long pause]", "… …")
    t = re.sub(r"\[[a-z ]+\]", "", t)
    return re.sub(r"\s{2,}", " ", t).strip()


def main():
    chapter = sys.argv[sys.argv.index("--chapter") + 1] if "--chapter" in sys.argv else None
    rows = list(csv.DictReader(open(TRACKER, encoding="utf-8")))
    voices = {}
    scenes = {}
    tmp = Path(tempfile.mkdtemp())
    for i, r in enumerate(rows, 1):
        if chapter and r["capitulo"] != chapter:
            continue
        name = r["archivo_audio"].replace("_T01.wav", "")
        dst = OUT / f"CHAPTER_{r['capitulo']}" / f"{name}.mp3"
        if dst.exists() and "--force" not in sys.argv:
            scenes.setdefault(r["escena"], []).append((r["id"], dst))
            continue
        model, spk, pitch, length = CAST[r["personaje"]]
        if model not in voices:
            voices[model] = PiperVoice.load(str(MODELS / f"es_ES-{model}.onnx"))
        raw = tmp / "raw.wav"
        with wave.open(str(raw), "wb") as w:
            voices[model].synthesize_wav(clean(r["texto"]), w,
                                         syn_config=SynthesisConfig(speaker_id=spk, length_scale=length))
        dst.parent.mkdir(parents=True, exist_ok=True)
        af = [f"rubberband=pitch={pitch}"] if pitch != 1.0 else []
        if fx_chain(r["fx"]):
            af.append(fx_chain(r["fx"]))
        af += ["loudnorm=I=-20:TP=-2", "aresample=44100"]
        # si un filtro falla (p. ej. vibrato en tomas muy cortas), se reintenta sin él
        for chain in (af, [x.replace(",vibrato=f=0.6:d=0.15", "") for x in af], af[1:] if pitch != 1.0 else af):
            res = subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(raw), "-af", ",".join(chain),
                                  "-ac", "1", "-b:a", "64k", str(dst)])
            if res.returncode == 0:
                break
        else:
            raise SystemExit(f"ffmpeg falló en {r['id']}")
        scenes.setdefault(r["escena"], []).append((r["id"], dst))
        if i % 50 == 0:
            print(f"  {i} tomas…", flush=True)
    # escenas montadas: intervenciones en orden de ID, 0,45 s de silencio entre ellas
    sil = tmp / "sil.mp3"
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=mono",
                    "-t", "0.45", "-b:a", "64k", str(sil)], check=True)
    (OUT / "ESCENAS").mkdir(parents=True, exist_ok=True)
    for scene, items in scenes.items():
        lst = tmp / "list.txt"
        lines = []
        for _, p in sorted(items):
            lines += [f"file '{p}'", f"file '{sil}'"]
        lst.write_text("\n".join(lines))
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst),
                        "-ac", "1", "-b:a", "64k", str(OUT / "ESCENAS" / f"{scene}.mp3")], check=True)
    print(f"Tomas: {sum(len(v) for v in scenes.values())} · escenas montadas: {len(scenes)}")


if __name__ == "__main__":
    main()
