# Lemo Render 0.6.0

Desde la raíz del repositorio, prueba cuatro encuadres en un directorio nuevo. La segunda orden reutiliza la geometría.

```bash
LemoRender/bin/lemo sequence --frames 6,50,79,119 --width 162 --spp 2 --out out/base
LemoRender/bin/lemo sequence --frames 6,50,79,119 --from-plates out/base/plates --preset deep --out out/luz
```

Revisa `beauty/` en ambas salidas. Elige el personaje con `--actor` al generar la base. Para cambiar de decorado revisa el prefijo fijo de `air/sequence.py`, el plano del suelo y las máscaras de reflejo en `air/plates.py`.

## Recompilar solo si cambia el motor

La distribución incluye ambos ejecutables Linux. Para la atmósfera usa `bash LemoRender/air/build.sh` con g++ y OpenMP. Para el trazador usa [Rattle](https://github.com/anthropics/rattle/tree/3237c1496bb7566637d2bacf51c67d8c984d4e56) externo.

```bash
RATTLE=/ruta/al/compilador/rattle RATTLE_LIB=/ruta/al/repo/rattle/library bash LemoRender/compile.sh
bin/test render
```

El trazador deriva de [Bob 1.0.2](https://github.com/Bndrwe/bob) con adaptaciones de UV y visibilidad de passeth y johnson020202. Licencias en `fork/LICENSE` y `rattle-main/`. Solo la comparación opcional `bin/lemo-actor --original` requiere el ejecutable original indicado en `BOB_ORIGINAL`.
