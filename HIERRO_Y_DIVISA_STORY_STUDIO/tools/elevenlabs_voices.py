#!/usr/bin/env python3
"""
HIERRO Y DIVISA · síntesis de voz con ElevenLabs.

Subcomandos:
  check                 cuota de la cuenta frente a los caracteres necesarios
  cast [--alt]          añade a la cuenta las voces de la biblioteca elegidas en 05_AUDIO/voice_casting.json
                        (castellano peninsular / andaluz; requiere plan de pago y unas 21 plazas de voz: plan Creator)
  design [NOMBRE...]    alternativa: crea las voces con Voice Design a partir de VOICE_BIBLE.md
                        (guarda una muestra en 05_AUDIO/VOICE_PREVIEWS/ y el Voice ID en 05_AUDIO/voice_ids.json)
  synth [--chapter 01] [--limit N] [--only C01_E001_L001,...]
                        sintetiza las tomas pendientes de VOICE_RECORDING_TRACKER.csv
  fx                    genera las versiones con procesado (teléfono, grabadora, cinta VHS) en 05_AUDIO/FX/
  wav                   exporta todas las tomas a WAV 48 kHz / 24 bit / mono a −23 LUFS en 05_AUDIO/WAV/ (fuera de git)

La clave de la API no se guarda en ningún archivo: la inyecta el proxy del entorno
(cabecera xi-api-key). Si se ejecuta en otro sitio, exportar ELEVENLABS_API_KEY.
"""
import csv
import json
import os
import re
import subprocess
import sys
import time
import unicodedata
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parent.parent
AUDIO = ROOT / "05_AUDIO"
TRACKER = ROOT / "04_PRODUCTION_TRACKER" / "VOICE_RECORDING_TRACKER.csv"
VOICE_BIBLE = (ROOT / "00_BIBLE" / "VOICE_BIBLE.md").read_text(encoding="utf-8")
IDS = AUDIO / "voice_ids.json"
API = "https://api.elevenlabs.io"
KEY = os.environ.get("ELEVENLABS_API_KEY", "dummy-replaced-by-proxy")
H = {"xi-api-key": KEY}
MODEL_TTS = "eleven_v3"
MODEL_FALLBACK = "eleven_multilingual_v2"
TAG_RE = re.compile(r"\[[a-z ]+\]")


def norm(s: str) -> str:
    return unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().upper().strip()


def slug(s: str) -> str:
    return re.sub(r"[^A-Z0-9]+", "_", norm(s)).strip("_")


# ---------------------------------------------------------------- voice bible
def voice_specs() -> dict:
    """{CLAVE: {name, description, stability, similarity, style}} a partir de VOICE_BIBLE §4."""
    specs = {}
    for m in re.finditer(r"^### ([A-ZÁÉÍÓÚÑ ]+?) \(\d+\)\n(.*?)(?=^### |^## )", VOICE_BIBLE, re.M | re.S):
        name, body = m.group(1).strip(), m.group(2)
        desc = re.search(r'\*\*Voice Design:\*\* \*"(.+?)"\*', body)
        st = re.search(r"Stability (\d+\.\d+) · Similarity (\d+\.\d+) · Style (\d+\.\d+)", body) or \
             re.search(r"Stability (\d+\.\d+) · Similarity (\d+\.\d+)", body)
        if not desc:
            continue
        specs[slug(name)] = dict(name=name, description=desc.group(1),
                                 stability=float(st.group(1)) if st else 0.5,
                                 similarity=float(st.group(2)) if st else 0.8,
                                 style=float(st.group(3)) if st and st.lastindex >= 3 else 0.2)
    for m in re.finditer(r'^\| ([A-ZÁÉÍÓÚÑ ]+?) \(\d+\) \| \*"(.+?)"\*.*?\| Stab (\d+\.\d+) · Style (\d+\.\d+) \|$', VOICE_BIBLE, re.M):
        specs[slug(m.group(1))] = dict(name=m.group(1), description=m.group(2), stability=float(m.group(3)),
                                       similarity=0.8, style=float(m.group(4)))
    return specs


def spec_for(speaker: str, specs: dict):
    s = slug(speaker)
    if s in specs:
        return s
    words = set(s.split("_")) - {"DON", "EL", "LA", "PADRE"}
    for k in specs:
        if words & set(k.split("_")):
            return k
    raise SystemExit(f"Sin ficha de voz en VOICE_BIBLE para {speaker}")


def rows():
    return list(csv.DictReader(open(TRACKER, encoding="utf-8")))


def save_rows(rs):
    with open(TRACKER, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rs[0].keys()))
        w.writeheader()
        w.writerows(rs)


def load_ids() -> dict:
    return json.loads(IDS.read_text()) if IDS.exists() else {}


def api(method, path, retries=4, **kw):
    for i in range(retries):
        r = requests.request(method, API + path, headers={**H, **kw.pop("headers", {})}, timeout=180, **kw)
        if r.status_code in (429, 500, 502, 503, 504):
            time.sleep(2 ** i * 3)
            continue
        return r
    return r


# ---------------------------------------------------------------- commands
def cmd_check():
    r = api("GET", "/v1/user/subscription")
    if r.status_code != 200:
        print("No se puede leer la suscripción:", r.status_code, r.text[:300])
        return 1
    sub = r.json()
    used, limit = sub.get("character_count", 0), sub.get("character_limit", 0)
    pending = [x for x in rows() if x["estado"] != "SINTETIZADO"]
    need = sum(len(x["texto"]) for x in pending)
    print(f"Plan: {sub.get('tier')} · usados {used} de {limit} · disponibles {limit - used}")
    print(f"Tomas pendientes: {len(pending)} · caracteres necesarios ≈ {need}")
    print("Voces creadas:", len(load_ids()), "de", len({x['personaje'] for x in rows()}))
    return 0


def sample_text(speaker: str) -> str:
    lines = [TAG_RE.sub("", x["texto"]).strip() for x in rows() if x["personaje"] == speaker]
    txt = ""
    for l in sorted(lines, key=lambda x: abs(len(x) - 110)):
        if len(txt) + len(l) > 160:
            break
        txt = (txt + " " + l).strip()
    while len(txt) < 120:
        txt = (txt + " " + txt).strip()
    return txt[:1000]


def design_one(key: str, spec: dict, text: str):
    attempts = [
        ("/v1/text-to-voice/design", {"voice_description": spec["description"], "text": text, "model_id": "eleven_ttv_v3"}),
        ("/v1/text-to-voice/design", {"voice_description": spec["description"], "text": text}),
        ("/v1/text-to-voice/create-previews", {"voice_description": spec["description"], "text": text}),
    ]
    last = None
    for path, body in attempts:
        r = api("POST", path, json=body)
        if r.status_code == 200 and r.json().get("previews"):
            return r.json()["previews"][0]
        last = f"{path}: {r.status_code} {r.text[:300]}"
    raise RuntimeError(last)


def save_voice(key: str, spec: dict, gen_id: str) -> str:
    body = {"voice_name": f"HyD · {spec['name'].title()}", "voice_description": spec["description"], "generated_voice_id": gen_id}
    for path in ("/v1/text-to-voice", "/v1/text-to-voice/create-voice-from-preview"):
        r = api("POST", path, json=body)
        if r.status_code == 200 and r.json().get("voice_id"):
            return r.json()["voice_id"]
    raise RuntimeError(f"No se pudo guardar la voz {key}: {r.status_code} {r.text[:300]}")


def cmd_design(names):
    import base64
    specs, ids = voice_specs(), load_ids()
    (AUDIO / "VOICE_PREVIEWS").mkdir(parents=True, exist_ok=True)
    speakers = sorted({x["personaje"] for x in rows()})
    for spk in speakers:
        key = spec_for(spk, specs)
        if names and key not in [slug(n) for n in names]:
            continue
        if key in ids:
            continue
        spec = specs[key]
        print(f"Diseñando {spk} …", flush=True)
        prev = design_one(key, spec, sample_text(spk))
        if prev.get("audio_base_64"):
            (AUDIO / "VOICE_PREVIEWS" / f"{key}.mp3").write_bytes(base64.b64decode(prev["audio_base_64"]))
        ids[key] = {"voice_id": save_voice(key, spec, prev["generated_voice_id"]), "name": spec["name"],
                    "description": spec["description"]}
        IDS.write_text(json.dumps(ids, indent=2, ensure_ascii=False))
        print(f"  → {ids[key]['voice_id']}")
    return 0


def cmd_cast(args):
    """Añade a la cuenta las voces de la biblioteca elegidas en el casting."""
    role = "alternativa" if "--alt" in args else "principal"
    casting = json.loads((AUDIO / "voice_casting.json").read_text(encoding="utf-8"))
    specs, ids = voice_specs(), load_ids()
    for char, opts in casting.items():
        key = spec_for(char, specs)
        if key in ids:
            continue
        v = opts[role]
        r = api("POST", f"/v1/voices/add/{v['public_owner_id']}/{v['voice_id']}", json={"new_name": f"HyD · {char.title()}"})
        if r.status_code != 200:
            print(f"{char}: ERROR {r.status_code} {r.text[:200]}")
            return 1
        ids[key] = {"voice_id": r.json()["voice_id"], "name": char, "library_voice": v["name"], "role": role}
        IDS.write_text(json.dumps(ids, indent=2, ensure_ascii=False))
        print(f"{char} → {v['name']}")
    return 0


def v3_stability(x: float) -> float:
    return min((0.0, 0.5, 1.0), key=lambda v: abs(v - x))


def tts(voice_id: str, text: str, spec: dict) -> tuple:
    body = {"text": text, "model_id": MODEL_TTS,
            "voice_settings": {"stability": v3_stability(spec["stability"]), "similarity_boost": spec["similarity"],
                               "use_speaker_boost": True}}
    r = api("POST", f"/v1/text-to-speech/{voice_id}?output_format=mp3_44100_128", json=body)
    if r.status_code == 200:
        return r.content, MODEL_TTS
    v3_error = f"{r.status_code} {r.text[:200]}"
    body = {"text": TAG_RE.sub("", text).strip(), "model_id": MODEL_FALLBACK,
            "voice_settings": {"stability": spec["stability"], "similarity_boost": spec["similarity"],
                               "style": spec["style"], "use_speaker_boost": True}}
    r = api("POST", f"/v1/text-to-speech/{voice_id}?output_format=mp3_44100_128", json=body)
    if r.status_code == 200:
        return r.content, MODEL_FALLBACK
    raise RuntimeError(f"v3: {v3_error} · v2: {r.status_code} {r.text[:200]}")


def cmd_synth(args):
    chapter = args[args.index("--chapter") + 1] if "--chapter" in args else None
    limit = int(args[args.index("--limit") + 1]) if "--limit" in args else None
    only = set(args[args.index("--only") + 1].split(",")) if "--only" in args else None
    specs, ids, rs = voice_specs(), load_ids(), rows()
    done = 0
    for r in rs:
        if r["estado"] == "SINTETIZADO" or (chapter and r["capitulo"] != chapter) or (only and r["id"] not in only):
            continue
        key = spec_for(r["personaje"], specs)
        if key not in ids:
            print(f"Falta la voz de {r['personaje']}: ejecutar «design» antes.")
            return 1
        out = AUDIO / "DRY" / f"CHAPTER_{r['capitulo']}" / r["archivo_audio"].replace(".wav", ".mp3")
        out.parent.mkdir(parents=True, exist_ok=True)
        try:
            data, model = tts(ids[key]["voice_id"], r["texto"], specs[key])
        except RuntimeError as e:
            print(f"{r['id']}: ERROR {e}")
            r["notas"] = f"error: {str(e)[:120]}"
            save_rows(rs)
            return 1
        out.write_bytes(data)
        r.update(estado="SINTETIZADO", voice_id=ids[key]["voice_id"], toma_aprobada="",
                 notas=f"modelo {model}; archivo {out.relative_to(ROOT)}")
        done += 1
        if done % 10 == 0:
            save_rows(rs)
            print(f"  {done} tomas…", flush=True)
        if limit and done >= limit:
            break
    save_rows(rs)
    print(f"Tomas sintetizadas en esta ejecución: {done}")
    return 0


FX = {
    "teléfono": "highpass=f=300,lowpass=f=3400,acompressor=threshold=-18dB:ratio=4,volume=1.5",
    "grabadora": "highpass=f=250,lowpass=f=6000,aecho=0.6:0.3:12:0.15",
    "cinta": "highpass=f=200,lowpass=f=5500,vibrato=f=0.6:d=0.15,anoisesrc=d=0:c=pink:a=0.002[n];[0][n]amix=inputs=2:duration=first",
    "buzón": "highpass=f=300,lowpass=f=3400,acompressor=threshold=-18dB:ratio=4",
}


def fx_for(note: str):
    n = note.lower()
    if "vhs" in n or "cinta" in n:
        return "highpass=f=200,lowpass=f=5500,vibrato=f=0.6:d=0.15"
    if "grabadora" in n:
        return FX["grabadora"]
    if "teléfono" in n or "telefono" in n or "buzón" in n:
        return FX["teléfono"]
    return None


def cmd_fx():
    n = 0
    for r in rows():
        f = fx_for(r["fx"])
        src = AUDIO / "DRY" / f"CHAPTER_{r['capitulo']}" / r["archivo_audio"].replace(".wav", ".mp3")
        if not f or not src.exists():
            continue
        dst = AUDIO / "FX" / f"CHAPTER_{r['capitulo']}" / src.name
        dst.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(src), "-af", f, "-b:a", "128k", str(dst)], check=True)
        n += 1
    print(f"Tomas procesadas con FX: {n}")
    return 0


def cmd_wav():
    n = 0
    for sub in ("DRY", "FX"):
        for src in (AUDIO / sub).rglob("*.mp3"):
            dst = AUDIO / "WAV" / sub / src.relative_to(AUDIO / sub).with_suffix(".wav")
            dst.parent.mkdir(parents=True, exist_ok=True)
            subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(src), "-af", "loudnorm=I=-23:TP=-2:LRA=7",
                            "-ar", "48000", "-ac", "1", "-c:a", "pcm_s24le", str(dst)], check=True)
            n += 1
    print(f"WAV exportados: {n} (05_AUDIO/WAV, fuera de git)")
    return 0


def main():
    if len(sys.argv) < 2 or sys.argv[1] not in ("check", "cast", "design", "synth", "fx", "wav"):
        print(__doc__)
        return 1
    c, a = sys.argv[1], sys.argv[2:]
    cmds = {"check": cmd_check, "cast": lambda: cmd_cast(a), "design": lambda: cmd_design(a), "synth": lambda: cmd_synth(a), "fx": cmd_fx, "wav": cmd_wav}
    return cmds[c]()


if __name__ == "__main__":
    sys.exit(main())
