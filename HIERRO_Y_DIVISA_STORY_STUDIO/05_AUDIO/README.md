# 05_AUDIO · Voces

## PROVISIONAL/ — voces provisionales (gratis, sin clave)

Generadas con Piper TTS y modelos libres en castellano (`es_ES` davefx, sharvard, carlfm) por `tools/provisional_voices.py`.

- `CHAPTER_XX/<ID>_<PERSONAJE>.mp3`: una toma por intervención (1.162). Las tomas de teléfono, grabadora y cinta VHS ya llevan el efecto aplicado.
- `ESCENAS/<ESCENA>.mp3`: cada escena montada con sus intervenciones en orden (55 escenas, ~76 min). En las escenas con ramas suenan todas las variantes seguidas.

**Son pistas temporales** para montar, medir tiempos y probar en Unity. No interpretan emociones (Piper ignora las etiquetas `[sighs]`, etc.) y solo hay tres timbres base de hombre y uno de mujer, diferenciados por personaje con tono y velocidad (tabla `CAST` del script).

Regenerar: `python3 tools/provisional_voices.py` (añade `--force` para rehacer las existentes; `--chapter 03` para un capítulo). Los modelos se descargan en `.piper_voices/` (fuera de git).

## Voces definitivas (ElevenLabs)

`tools/elevenlabs_voices.py` (check · design · synth · fx · wav). Requiere un plan de pago de ElevenLabs: el plan gratuito no permite usar por API las voces de la biblioteca en castellano peninsular, y su cuota (~10.000 caracteres/mes) no alcanza para los ~80.000 del guion. Las tomas definitivas irán en `DRY/` y `FX/`; los WAV de 48 kHz/24 bit en `WAV/` (fuera de git).
