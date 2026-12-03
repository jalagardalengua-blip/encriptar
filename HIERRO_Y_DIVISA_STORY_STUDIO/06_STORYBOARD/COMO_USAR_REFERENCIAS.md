# CÓMO USAR LAS IMÁGENES DE REFERENCIA

El objetivo: que Alejandro, Manuel, Lucía y los demás salgan **idénticos en todas las escenas**. Para eso cada personaje tiene **una sola imagen de referencia**, que se crea una vez, se aprueba y no se vuelve a cambiar.

## Paso 1 · Crear las referencias (una vez)

1. Abre la ficha del personaje en `02_IMAGE_PROMPTS/00_CHARACTER_SHEETS/` (por ejemplo `ALEJANDRO_SHEET.txt`).
2. Copia el **PROMPT 2 · TRES VISTAS** (frente, tres cuartos y perfil en una sola imagen, fondo gris). Es la mejor referencia: la herramienta ve la cara desde varios ángulos.
3. Genera varias opciones y quédate con la que más te guste. Comprueba las marcas que no pueden faltar: la cicatriz en la ceja izquierda de Alejandro, el bigote gris y el dedo anular corto de Manuel, las pecas y la coleta baja de Lucía…
4. Guárdala con el nombre exacto de la tabla (`REF_ALEJANDRO.png`, etc.).
5. **No la regeneres nunca.** Si una escena sale mal, se rehace la escena, no la referencia.

Para los toros y caballos, igual: `LUCERO_SHEET.txt` → `REF_LUCERO.png`.

### Referencias necesarias (ordenadas por número de escenas)

| Archivo | Ficha para crearla | Escenas | Primeras escenas |
|---|---|---|---|
| `REF_ALEJANDRO.png` | `02_IMAGE_PROMPTS/00_CHARACTER_SHEETS/ALEJANDRO_SHEET.txt` | 53 | C01_E001, C01_E002, C01_E003, C01_E004 … |
| `REF_MANUEL.png` | `02_IMAGE_PROMPTS/00_CHARACTER_SHEETS/MANUEL_SHEET.txt` | 36 | C01_E002, C01_E003, C01_E005, C01_E006 … |
| `REF_JAVIER.png` | `02_IMAGE_PROMPTS/00_CHARACTER_SHEETS/JAVIER_SHEET.txt` | 14 | C03_E001, C03_E002, C03_E003, C03_E004 … |
| `REF_LUCIA.png` | `02_IMAGE_PROMPTS/00_CHARACTER_SHEETS/LUCIA_SHEET.txt` | 12 | C02_E001, C02_E005, C02_E006, C03_E002 … |
| `REF_TONO.png` | `02_IMAGE_PROMPTS/00_CHARACTER_SHEETS/TONO_SHEET.txt` | 6 | C02_E003, C02_E004, C03_E005, C04_E004 … |
| `REF_RICARDO.png` | `02_IMAGE_PROMPTS/00_CHARACTER_SHEETS/RICARDO_SHEET.txt` | 5 | C03_E004, C08_E002, C10_E002, C12_E001 … |
| `REF_LUCERO.png` | `02_IMAGE_PROMPTS/00_CHARACTER_SHEETS/LUCERO_SHEET.txt` | 4 | C01_E008, C02_E001, C08_E001, C11_E003 |
| `REF_MORO.png` | `02_IMAGE_PROMPTS/00_CHARACTER_SHEETS/MORO_SHEET.txt` | 3 | C01_E005, C06_E003, C09_E004 |
| `REF_RUBIO.png` | `02_IMAGE_PROMPTS/00_CHARACTER_SHEETS/RUBIO_SHEET.txt` | 3 | C03_E004, C08_E002, C11_E001 |
| `REF_CARMEN.png` | `02_IMAGE_PROMPTS/00_CHARACTER_SHEETS/CARMEN_SHEET.txt` | 3 | C04_E002, C10_E001, C10_E004 |
| `REF_CANELA.png` | `02_IMAGE_PROMPTS/00_CHARACTER_SHEETS/CANELA_SHEET.txt` | 2 | C01_E005, C06_E003 |
| `REF_LERMA.png` | `02_IMAGE_PROMPTS/00_CHARACTER_SHEETS/LERMA_SHEET.txt` | 2 | C07_E001, C07_E002 |
| `REF_BENITEZ.png` | `02_IMAGE_PROMPTS/00_CHARACTER_SHEETS/BENITEZ_SHEET.txt` | 1 | C02_E003 |
| `REF_ARRANZ.png` | `02_IMAGE_PROMPTS/00_CHARACTER_SHEETS/ARRANZ_SHEET.txt` | 1 | C02_E006 |
| `REF_REMEDIOS.png` | `02_IMAGE_PROMPTS/00_CHARACTER_SHEETS/REMEDIOS_SHEET.txt` | 1 | C02_E007 |
| `REF_ORTEGA.png` | `02_IMAGE_PROMPTS/00_CHARACTER_SHEETS/ORTEGA_SHEET.txt` | 1 | C04_E001 |
| `REF_DANI.png` | `02_IMAGE_PROMPTS/00_CHARACTER_SHEETS/DANI_SHEET.txt` | 1 | C04_E003 |
| `REF_ERNESTO_41.png` | `02_IMAGE_PROMPTS/00_CHARACTER_SHEETS/ERNESTO_41_SHEET.txt` | 1 | C05_E002 |
| `REF_ERNESTO.png` | `02_IMAGE_PROMPTS/00_CHARACTER_SHEETS/ERNESTO_SHEET.txt` | 1 | C09_E003 |
| `REF_BARQUERO.png` | `02_IMAGE_PROMPTS/00_CHARACTER_SHEETS/BARQUERO_SHEET.txt` | 1 | C10_E003 |
| `REF_SALAZAR.png` | `02_IMAGE_PROMPTS/00_CHARACTER_SHEETS/SALAZAR_SHEET.txt` | 1 | C12_E001 |
| `REF_BENAVIDES.png` | `02_IMAGE_PROMPTS/00_CHARACTER_SHEETS/BENAVIDES_SHEET.txt` | 1 | C12_E001 |
| `REF_ALEJANDRO_FINAL_C.png` | `02_IMAGE_PROMPTS/00_CHARACTER_SHEETS/ALEJANDRO_FINAL_C_SHEET.txt` | 1 | C12_E004 |

Los secundarios que salen una sola vez se pueden generar sin referencia (su descripción completa está en el prompt normal de `02_IMAGE_PROMPTS/`).

## Paso 2 · Crear la imagen de cada escena

1. Abre `06_STORYBOARD/CAPITULO_XX.md` y busca la escena.
2. Mira **«Referencias que hay que subir»** y sube esas imágenes a la herramienta, en ese mismo orden.
3. Si la herramienta pide decir qué imagen es quién, escribe antes del prompt: *«Imagen 1 = REF_ALEJANDRO, imagen 2 = REF_MANUEL»*.
4. Copia el **Prompt de imagen con referencias** y genera.
5. Comprueba que caras, ropa y animales coinciden con la ficha. Si un personaje sale cambiado, vuelve a generar: no lo corrijas a mano.
6. Guarda la buena como `C01_E001_IMAGE.png` (el ID de la escena).

**Consejo:** con tres personajes o más, muchas herramientas mezclan las caras. En esos planos genera primero la imagen con los dos protagonistas y, si hace falta, añade al tercero en una segunda pasada de edición («añade a la persona de REF_TONO detrás, a la derecha»).

## Paso 3 · Crear el vídeo de cada escena

1. Usa una herramienta de **imagen a vídeo** y sube como **fotograma inicial** la imagen aprobada del paso 2.
2. Si la herramienta admite también referencias de personaje, súbelas: así no cambian las caras al moverse.
3. Copia el **Prompt de vídeo con referencias** del storyboard.
4. Genera **sin voz**: el diálogo se monta después con las voces (carpeta `05_AUDIO`).
5. Guarda como `C01_E001_VIDEO.mp4`.

## Qué tipo de herramienta sirve

- **Imagen:** cualquier generador que acepte **varias imágenes de referencia de personaje** junto al texto. Funcionan mejor las que permiten «editar» o «componer» a partir de imágenes, porque respetan la cara de la referencia.
- **Vídeo:** cualquier generador de **imagen a vídeo** (fotograma inicial + texto). Si además admite referencias de personaje, mejor todavía.
- Si una herramienta solo admite **una** referencia, usa la del protagonista del plano y deja que el resto lo describa el prompt normal de `02_IMAGE_PROMPTS/`, que incluye la descripción física completa.

## Reglas para que todo salga igual

- Una referencia por personaje, siempre la misma.
- Mismo formato en todas las imágenes: **2.39:1** (panorámico de cine). Si la herramienta no lo tiene, usa **16:9** y recorta arriba y abajo.
- **Nunca texto dentro de las imágenes ni de los vídeos.** El diálogo de cada parte va en el doblaje (voces) y, si quieres, en subtítulos del juego. Las IA escriben mal las letras y estropean el plano.
- Primero todas las imágenes de un capítulo, se revisan juntas para ver que la luz y la ropa encajan, y después los vídeos.
- La ropa de cada escena viene en el prompt (bloques de vestuario de la biblia visual). No la cambies entre escenas del mismo día.
