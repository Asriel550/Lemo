# Lemo

Lemo 1.0.0 coordina planos, voz, sonido, subtítulos y entrega. Lemo Render 0.6.0 calcula geometría, luz y atmósfera. [Mapa para agentes](AGENTS.md) · [Motor 3D](LemoRender/README.md)

## Arranque

Linux x86-64 con AVX2, libgomp, Bash, Python 3.11+, FFmpeg y ffprobe. FFmpeg necesita libass, libx264 y AAC. Para acelerar voz se usa rubberband.

```bash
python3 -m pip install -r requirements.txt
bin/test
bin/lemo plan
bin/lemo build
```

El piloto [Pasillo 304](proyectos/304/montaje.json) reutiliza una toma incluida. Entrega `proyectos/304/out/render.mp4` a 720 × 1280 y 32 fps. Cada entrega reemplaza `out/`. Editar texto, voz o estilo puede consumir cuota de Gemini. Configura `GEMINI_API_KEY` solo en el entorno.

## Iterar

- `bin/lemo visual` genera solo imagen. `bin/lemo edit` remonta con caché válida.
- Para otra edición, copia el montaje a otro directorio, cambia `verificar_304` a `false` y usa `bin/lemo build proyectos/mi-corte`. Copia también `tomas/` para reutilizar la misma narración.
- El adaptador actual usa Pasillo 304. Los intervalos de plano excluyen el último índice y usan 16 fps. Para otro escenario hay que adaptar geometría, cámaras, sonido y validación.
- Conserva en Git el código y las entradas imprescindibles. Las cachés, renders y nuevas tomas quedan locales.
