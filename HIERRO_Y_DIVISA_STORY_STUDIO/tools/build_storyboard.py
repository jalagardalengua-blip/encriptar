#!/usr/bin/env python3
"""
HIERRO Y DIVISA · storyboard con prompts por imagen de referencia.

Genera 06_STORYBOARD/CAPITULO_XX.md: para cada escena, qué se ve, todo su texto
(diálogo íntegro) y dos prompts pensados para herramientas que aceptan imágenes
de referencia de personaje (el personaje sale idéntico en todas las escenas):

  - PROMPT DE IMAGEN CON REFERENCIAS  → fotograma inicial de la escena
  - PROMPT DE VÍDEO CON REFERENCIAS   → vídeo que arranca de ese fotograma

Uso: python3 tools/build_storyboard.py
"""
import importlib.util
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("bvp", ROOT / "tools" / "build_visual_prompts.py")
bvp = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bvp)

OUT = ROOT / "06_STORYBOARD"
TAG_RE = re.compile(r"\[[a-z ]+\]")
SPEAKER_RE = re.compile(r"^\*\*([A-ZÁÉÍÓÚÑÜ][A-ZÁÉÍÓÚÑÜ ]+)\*\*(?:\s*\*\((.+)\)\*)?\s*$")

REF_NAMES = {  # nombre de archivo de referencia que el usuario sube
    "ALEJANDRO": "REF_ALEJANDRO", "ALEJANDRO_FINAL_C": "REF_ALEJANDRO_FINAL_C", "MANUEL": "REF_MANUEL",
    "RICARDO": "REF_RICARDO", "LUCIA": "REF_LUCIA", "JAVIER": "REF_JAVIER", "CARMEN": "REF_CARMEN",
    "ERNESTO": "REF_ERNESTO", "ERNESTO_41": "REF_ERNESTO_41", "MANUEL_38": "REF_MANUEL_38", "PILAR": "REF_PILAR",
}


def ref_name(lock):
    return REF_NAMES.get(lock, f"REF_{lock}")


def dialogue(chap: str, num: str):
    path = ROOT / "01_DIALOGUES" / f"CHAPTER_{chap}" / f"ESCENA_{num}.md"
    lines = path.read_text(encoding="utf-8").splitlines()
    out = []
    for i, ln in enumerate(lines):
        m = SPEAKER_RE.match(ln)
        if m and i + 2 < len(lines) and lines[i + 1].startswith("> "):
            meta = lines[i + 2]
            rama = re.search(r"Rama: ([^·`]+)", meta)
            txt = TAG_RE.sub("", lines[i + 1][2:]).replace("  ", " ").strip()
            out.append((m.group(1).strip(), txt, rama.group(1).strip() if rama else ""))
    return out


def subject(c):
    """Describe a un personaje sin rasgos físicos: la identidad la da la referencia."""
    w = bvp.wardrobe(c["wardrobe"]) if c.get("wardrobe") else ""
    parts = [f"the person from reference image {ref_name(c['lock'])}"]
    parts += [x for x in (w, c["pose"], c["expression"]) if x]
    return ", ".join(parts)


def image_prompt(s):
    refs = [ref_name(c["lock"]) for c in s["characters"]] + [f"REF_{a}" for a in s.get("animals_ref", [])]
    head = ("Use the attached reference images to keep every character and animal identical to their reference: "
            "same face, age, skin tone, hairstyle, facial hair, body build and distinguishing marks. "
            "Change only clothing, pose, expression and lighting as described. "
            f"References attached: {', '.join(refs) if refs else 'none'}.")
    chars = [f"{c['role']}: {subject(c)}." for c in s["characters"]]
    animals = []
    for a in s.get("animals", []):
        if a in s.get("animals_ref", []):
            animals.append(f"Animal: the animal from reference image REF_{a}, identical coat, horns and build.")
        else:
            animals.append(f"Animal: {bvp.lock('ANIMAL', a)}.")
    vehicles = [f"Vehicle: {bvp.lock('VEHICLE', v)}." for v in s.get("vehicles", [])]
    loc = bvp.lock("LOCATION", s["location_lock"])
    body = [head, "", f"Scene: {s['moment']}", *chars, *animals, *vehicles,
            f"Setting: {loc}. {s.get('setting_extra', '')}".strip(),
            f"Time and weather: {s['time_weather_en']}.", f"Composition: {s['composition']}.",
            f"Lighting: {s['lighting']}.", f"Camera: {s['shot']}, {s['lens']}, {s['dof']}.",
            f"Textures: {s['textures']}.", f"Mood: {s['mood']}.",
            f"Photorealistic cinematic film still from a Spanish drama feature, natural skin texture, subtle film grain, aspect ratio {s['aspect']}. "
            "No text, no letters, no subtitles, no logos, no watermark."]
    return "\n".join(body)


def video_prompt(s):
    v = s["video"]
    if v is None:
        return "(sin datos de vídeo)"
    refs = [ref_name(c["lock"]) for c in s["characters"]] + [ref_name(c["lock"]) for c in v.get("enter_characters", [])]
    lines = [f"Start frame: the approved image of {s['id']} (do not change it at frame one).",
             f"Character references: {', '.join(refs)} — keep faces, bodies and clothes identical for the whole clip.",
             f"Duration: {v['duration']}.", v["development_en"], f"Camera: {v['camera_en']}",
             f"Environment: {v['environment_en']}", f"End: {v['end_en']}",
             "Real-time natural motion, no morphing, no new people or objects, no text, no subtitles, no logos. "
             "Generate without speech; dialogue audio is added later."]
    for c in v.get("enter_characters", []):
        lines.insert(3, f"Entering the shot: the person from {ref_name(c['lock'])}, {bvp.wardrobe(c['wardrobe'])}, {c['pose']}.")
    return "\n".join(lines)


def main():
    OUT.mkdir(exist_ok=True)
    index = ["# STORYBOARD · HIERRO Y DIVISA", "",
             "Cada capítulo tiene, escena por escena: qué se ve en la imagen, todo el texto de esa parte y los prompts para imagen y vídeo usando las imágenes de referencia de los personajes.",
             "Lee primero [COMO_USAR_REFERENCIAS.md](COMO_USAR_REFERENCIAS.md).", "", "| Capítulo | Escenas |", "|---|---|"]
    for n in range(1, 13):
        chap = f"{n:02d}"
        scenes = bvp.load(chap)
        cap = (ROOT / "01_DIALOGUES" / f"CHAPTER_{chap}" / f"CAPITULO_{chap}.md").read_text(encoding="utf-8")
        title = cap.splitlines()[0].lstrip("# ").strip()
        md = [f"# STORYBOARD · {title}", "", "[← Índice](README.md) · [Cómo usar las referencias](COMO_USAR_REFERENCIAS.md)", ""]
        for s in scenes:
            num = s["id"].split("_E")[1]
            refs = [ref_name(c["lock"]) for c in s["characters"]] + [f"REF_{a}" for a in s.get("animals_ref", [])]
            md += [f"## {s['id']} · {s['title']}", "",
                   f"**Lugar:** {s['location_es']}  ", f"**Momento:** {s['time_weather_es']}  ",
                   f"**Referencias que hay que subir:** {', '.join(refs) if refs else 'ninguna'}", "",
                   "### La imagen (fotograma inicial)", "",
                   f"- **Qué se ve:** {s['frozen_es']}",
                   f"- **Quién aparece:** {s['visible_es']}",
                   f"- **Encuadre:** {s['shot_es']} {s['composition_es']}",
                   f"- **Luz:** {s['lighting_es']}",
                   f"- **Ambiente:** {s['mood_es']}", ""]
            if s.get("video"):
                md += ["### El vídeo", "", f"- **Duración:** {s['video']['duration']}",
                       f"- **Qué pasa:** {s['video']['development_es']}",
                       f"- **Cámara:** {s['video']['camera_es']}",
                       f"- **Termina con:** {s['video']['end_es']}", ""]
            md += ["### Texto de esta parte (diálogo íntegro)", ""]
            for spk, txt, rama in dialogue(chap, num):
                md.append(f"- **{spk}**{f' _(rama {rama})_' if rama else ''}: {txt}")
            md += ["", "### Prompt de imagen con referencias (copiar)", "", "```", image_prompt(s), "```", "",
                   "### Prompt de vídeo con referencias (copiar)", "", "```", video_prompt(s), "```", "", "---", ""]
        (OUT / f"CAPITULO_{chap}.md").write_text("\n".join(md), encoding="utf-8")
        index.append(f"| [{title}](CAPITULO_{chap}.md) | {len(scenes)} |")
    (OUT / "README.md").write_text("\n".join(index) + "\n", encoding="utf-8")
    print("Storyboard generado en 06_STORYBOARD/")


if __name__ == "__main__":
    main()
