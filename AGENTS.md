# Lemo · entrada para agentes

Lee solo la fila de tu tarea. Las rutas de Render parten de `LemoRender/`.
Consulta `git log -1 --oneline` para recuperar el último cambio.

| Tarea | Empieza aquí | Amplía si hace falta |
|---|---|---|
| Montaje y tiempos | `proyectos/304/montaje.json` | `core/plan.py`, `lemo.py` |
| Voz, mezcla o subtítulos | `core/speech.py`, `core/audio.py` o `core/subs.py` | `tts/`, `core/v13/words.py` |
| Exportación o control | `core/finish.py` | `core/director/regional.py` |
| Cámara, luz o escenario | `air/scene.py` | `air/volume.py`, `demo/model/pasillo.py` |
| Personaje | `casting/profiles/` | `casting/motion.py`, `actor/performer.py` |
| Rendimiento | `core/visual.py` | `air/sequence.py`, luego `fork/src/render.rt` |

Busca símbolos antes de abrir archivos grandes. Omite binarios, licencias, tomas y huellas salvo que la tarea los requiera.
Prueba con `bin/test` o `bin/test render` desde la raíz. Conserva el piloto de referencia y trabaja en una copia para otros montajes.
Al guardar, resume cambio, prueba y pendientes reales en el commit. Mantén secretos y resultados fuera de Git.
