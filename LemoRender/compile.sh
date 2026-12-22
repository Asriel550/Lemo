#!/bin/bash
set -eu
cd "$(dirname "$0")"
root=$(pwd)
C=${RATTLE:-$root/bin/rattle}
l=${RATTLE_LIB:-$root/rattle-main/rattle/library}
src=${1:-fork}
dest=${2:-bin/lemo-render}
[[ -x "$C" ]] || { echo "Define RATTLE con la ruta del compilador." >&2; exit 2; }
[[ -f "$l/std/src/lib.rt" ]] || { echo "Define RATTLE_LIB con la ruta de rattle/library." >&2; exit 2; }
args=(--unproved --threads 6 --library-crates core,os,access,heap,global,alloc,std "core=$l/core/src/lib.rt" "os=$l/os/src/lib.rt,core" "access=$l/access/src/lib.rt,core,os" "heap=$l/heap/src/lib.rt,core,access,os" "global=$l/global/src/lib.rt,core" "alloc=$l/alloc/src/lib.rt,core,global" "std=$l/std/src/lib.rt,core,os,access,heap,global,alloc")
"$C" build --crate-name bob_with_symbols --output "$dest.sym" -O3 --whole-program "${args[@]}" "kernel=$src/kernel/src/lib.rt,core,std" "bob_with_symbols=$src/src/main.rt,core,std,kernel"
if ! test -x "$root/bin/stripbob"; then "$C" build --crate-name strip --output "$root/bin/stripbob" "${args[@]}" "strip=$src/tools/strip/src/main.rt,core,std";fi
"$root/bin/stripbob" "$dest.sym" "$dest"
chmod +x "$dest"
"$dest" version
sha256sum "$dest"
