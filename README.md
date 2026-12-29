# cartoon-chaos-video-editor

Skill para agentes de IA (compatible con Antigravity y cualquier flujo basado en `SKILL.md`) que edita videos estilo **talking-head** con:

1. **Capa 1 — Toma base** (16:9 o 9:16).
2. **Capa 2 — Caos de caricatura e íconos detrás del presentador** (segmentación de persona con MediaPipe + sprites vectoriales/supersampleados).
3. **Capa 3 — Overlays UI y Social Pills** (tarjetas checklist translúcidas animadas, comparativas, badges).
4. **Capa 4 — Subtítulos dinámicos** sincronizados palabra por palabra (`faster-whisper`).
5. **Diseño sonoro (SFX)** sincronizado y normalizado con `ffmpeg loudnorm (-14 LUFS)`.

## Requisitos

- **Python 3.10+**
- **FFmpeg / FFprobe** en el `PATH`
- **Node.js** (opcional, si usas HyperFrames)

Instalación de dependencias Python:

```bash
pip install -r requirements.txt
```

Para la máscara de persona (`make_matte.py`), descarga el modelo oficial `selfie_segmenter.tflite` de MediaPipe:

```bash
curl -L -o selfie_segmenter.tflite "https://storage.googleapis.com/mediapipe-models/image_segmenter/selfie_segmenter/float16/latest/selfie_segmenter.tflite"
```

## Instalación de la skill

Clona o copia esta carpeta dentro del directorio de skills de tu agente:

- **Windows (Antigravity):** `%USERPROFILE%\.gemini\config\skills\cartoon-chaos-video-editor\`
- **macOS / Linux:** `~/.gemini/config/skills/cartoon-chaos-video-editor/`

Después invócala en tu chat con:

```text
/cartoon-chaos-video-editor
```

## Scripts incluidos (`scripts/`)

- `transcribe.py` — Transcribe audio WAV 16 kHz mono con `faster-whisper` (evita errores de versión con PyAV) y exporta `transcript.json`, `subtitles.srt` y `subtitles.vtt`.
- `make_matte.py` — Genera `fg_matte.mp4` con `mediapipe.tasks` (`selfie_segmenter.tflite`) usando suavizado temporal EMA y cierre morfológico.
- `make_sfx.py` — Sintetiza un paquete base de 8 SFX cartoon/UI en WAV (`pop`, `whoosh`, `boing`, `ding`, `zap`, `thud`, `chime`, `slide_up`).

## Licencia

MIT
