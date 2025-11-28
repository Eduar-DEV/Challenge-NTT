#!/usr/bin/env python3
# -*- coding: utf-8 -*-

from typing import List, Tuple, Iterator, Dict, Any
from collections import Counter
from re import compile as re_compile
import json, time, tracemalloc

# --- Utilidades internas (self-contained) ---
def iter_ndjson(file_path: str) -> Iterator[Dict[str, Any]]:
    """Itera objetos JSON (uno por línea) desde un NDJSON sin cargar todo en memoria."""
    with open(file_path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                yield json.loads(line)
            except json.JSONDecodeError:
                continue

MENTION_RE = re_compile(r'@([A-Za-z0-9_]{1,15})')

def iter_mentions(text: str):
    """Generador que rinde menciones (handles en minúscula) una a una (sin listas intermedias)."""
    if not isinstance(text, str) or not text:
        return
    for m in MENTION_RE.finditer(text):
        yield m.group(1).lower()

# --- Función principal optimizada para memoria ---
def q3_memory(file_path: str) -> List[Tuple[str, int]]:
    """
    Top 10 histórico de usuarios más mencionados (optimizado para MEMORIA).
    - Un solo pase
    - Evita listas intermedias; procesa menciones en streaming
    Imprime tiempo total y memoria pico.
    Retorna: [(username, conteo), ...]
    """
    t0 = time.perf_counter()
    tracemalloc.start()

    counts = Counter()

    _iter = iter_ndjson
    _mentions = iter_mentions

    for obj in _iter(file_path):
        content = obj.get("content") or obj.get("text")
        if not content:
            continue
        for handle in _mentions(content):   # sin crear listas intermedias
            counts[handle] += 1

    top10 = counts.most_common(10)

    elapsed = time.perf_counter() - t0
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    print(f"[q3_memory] tiempo: {elapsed:.4f}s | memoria pico: {peak/(1024*1024):.3f} MB")

    return top10

if __name__ == "__main__":
    ruta = "src/farmers-protest-tweets-2021-2-4.json"
    print("q3_memory ->", q3_memory(ruta))
