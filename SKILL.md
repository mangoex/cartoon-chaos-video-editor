---
name: cartoon-chaos-video-editor
description: Edita videos estilo talking-head con subtítulos dinámicos, efectos de caricatura en el fondo detrás del presentador, caos de íconos/imágenes animados, tarjetas UI flotantes y efectos de sonido (SFX) sincronizados, basado en el estilo de "What's new in Grok Bot".
---

# Cartoon Chaos & Talking-Head Video Editor

Skill de edición de video inspirada en el estilo de **talking-head + caos de caricatura en el fondo + tarjetas UI + SFX** (referencia: *What's new in Grok Bot*).

## 1. Arquitectura Visual (4 Capas)

Cada video editado con este estilo sigue una pila de 4 capas sincronizadas al milisegundo:

1. **Capa 1 — Toma base (Background Plate)**:
   - Video del presentador hablando a cámara (16:9 `1280×720` / `1920×1080` o 9:16 `1080×1920`), con cortes de B-roll o grabaciones de pantalla cuando se demuestra una función.
2. **Capa 2 — Caos de caricatura e íconos (Detrás del sujeto)**:
   - Elementos caricaturescos o surrealistas que ocurren **detrás del presentador** (personajes asomándose detrás del horizonte/objetos, íconos o imágenes cayendo del cielo y rebotando en el suelo, rayos láser, fuego/humo cartoon, dirigibles o pancartas cruzando el cielo).
   - **Regla clave de realismo**: Usar segmentación de persona (alpha matte) para que el presentador siempre quede **por delante** del caos, y seguimiento de movimiento (motion tracking / parallax) para que los objetos del fondo acompañen el movimiento de cámara.
3. **Capa 3 — Overlays UI y Social Pills (Primer plano)**:
   - **Tarjetas tipo checklist** (fondo blanco translúcido, esquinas redondeadas, título arriba y palomitas verdes animadas que aparecen al ritmo de la voz).
   - **Social / Author Pills** en esquina inferior izquierda (avatar circular + nombre + ícono + `@usuario`).
   - **Cortes limpios a B-roll** (demos de pantalla/app) sin perder el ritmo de la narración.
4. **Capa 4 — Subtítulos dinámicos**:
   - Transcripción automática con timestamps por palabra/frase (`VTT`/`SRT`/`ASS`) estilizada con alto contraste en la zona segura inferior (o centro-inferior en vertical).

## 2. Diseño Sonoro (Audio & SFX)

- **Voz principal**: Limpia y protagonista (normalizada con `loudnorm` alrededor de `-14 LUFS`, pico máximo `-1 dBTP`).
- **Capas de SFX sincronizadas por evento**:
  - *UI Pop / Tick*: Al aparecer cada ítem de la tarjeta checklist o social pill.
  - *Whoosh / Swish*: En transiciones a B-roll o entradas rápidas de tarjetas/imágenes.
  - *Cartoon / Chaos SFX*: Boings, impactos, láser/zap, explosiones suaves, fuego o sonidos cómicos exactamente en el frame donde ocurre cada gag del fondo.
  - *Mezcla*: Los SFX deben ir entre `-12 dB` y `-18 dB` por debajo de la voz (o con ducking) para nunca tapar el diálogo.

## 3. Pipeline de Producción (Windows PowerShell)

> En Windows PowerShell usa `npm.cmd` y `npx.cmd` (la política de ejecución puede bloquear `.ps1`), y `ffmpeg` / `ffprobe` para inspección, extracción y mezcla.

### Paso 1: Inspección y extracción de audio
```powershell
ffprobe -v error -show_entries format=duration,size -show_entries stream=codec_type,width,height,r_frame_rate -of default=noprint_wrappers=1 input.mp4
ffmpeg -y -i input.mp4 -vn -acodec pcm_s16le -ar 44100 -ac 2 voice.wav
```

### Paso 2: Subtítulos sincronizados (Whisper / Faster-Whisper)
Genera `subtitles.vtt` o `subtitles.srt` con timestamps exactos (preferiblemente por palabra o frases cortas de 3–5 palabras para lectura rápida):
- Si usas `faster-whisper` o `whisper`: exporta `.srt` / `.vtt` y conviértelo a `.ass` con tipografía bold, contorno oscuro y margen seguro, **o** inyéctalo en HyperFrames usando `voz.vtt`.

### Paso 3: Máscara del presentador (Segmentación de persona)
Para que el caos de caricatura e íconos quede **detrás** del presentador:
- Genera una máscara alfa del sujeto (`fg_matte.mp4`, blanco = persona, negro = fondo) usando `mediapipe` (SelfieSegmentation) o `rembg` frame a frame en Python.
- Compón en 3 pasos:
  1. `background_plate`
  2. `+ cartoon_chaos_layer` (con tracking/escala/rotación)
  3. `+ foreground_subject` (recortado con `alphamerge` usando `fg_matte.mp4`).

### Paso 4: Caos de íconos, tarjetas UI y efectos (HyperFrames o FFmpeg)
- **Opción A (HyperFrames — recomendada para UI + física de íconos + subtítulos animados)**:
  - Crea una escena transparente sobre el video base (o integra el video base + capa de caos + capa `fg_matte` en HTML/Canvas/Three.js).
  - Anima tarjetas checklist, social pills, lluvia/caos de íconos (2D Canvas / Matter.js / Three.js) y subtítulos sincronizados con `voz.vtt`.
  - Renderiza con `npx.cmd hyperframes render --output video_visual.mp4`.
- **Opción B (FFmpeg directo para composiciones rápidas)**:
  - Usa `overlay` con expresiones `t` (tiempo) para entradas/rebotes de PNGs/WebMs con transparencia, `subtitles=subtitles.ass` para subtítulos y `alphamerge` para mantener al sujeto al frente.

### Paso 5: Mezcla de SFX y render final
Coloca cada SFX en su timestamp exacto (en milisegundos) usando `adelay` + `amix` en `ffmpeg`:
```powershell
ffmpeg -y -i video_visual.mp4 -i voice.wav -i sfx_pop.wav -i sfx_zap.wav `
  -filter_complex "[2:a]adelay=39000|39000,volume=0.35[s1];[3:a]adelay=40500|40500,volume=0.40[s2];[1:a][s1][s2]amix=inputs=3:duration=first:normalize=0,loudnorm=I=-14:TP=-1.0:LRA=11[aout]" `
  -map 0:v -map "[aout]" -c:v libx264 -pix_fmt yuv420p -c:a aac -b:a 192k video_final.mp4
```

### Paso 6: Verificación (QA)
1. Verifica resolución, duración y pistas con `ffprobe` sobre `video_final.mp4`.
2. Inspecciona fotogramas clave (inicio, entradas de caos en el fondo, tarjetas UI, subtítulos y cortes a B-roll) para confirmar:
   - El presentador nunca queda tapado por el caos del fondo.
   - Los subtítulos son legibles y no se solapan con tarjetas UI o social pills.
   - Los SFX coinciden con los eventos visuales sin saturar la voz.
