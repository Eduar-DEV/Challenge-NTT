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

# Twitter: usernames son [A-Za-z0-9_], típicamente hasta 15 chars.
MENTION_RE = re_compile(r'@([A-Za-z0-9_]{1,15})')

def extract_mentions_list(text: str):
    """Devuelve una LISTA de menciones (handles en minúscula) encontradas en el texto."""
    if not isinstance(text, str) or not text:
        return []
    return [m.lower() for m in MENTION_RE.findall(text)]

# --- Función principal optimizada para tiempo ---
def q3_time(file_path: str) -> List[Tuple[str, int]]:
    """
    Top 10 histórico de usuarios más mencionados (optimizado para TIEMPO).
    - Un solo pase
    - Usa Counter.update(list) para minimizar overhead de bucles en Python
    Imprime tiempo total y memoria pico.
    Retorna: [(username, conteo), ...]
    """
    t0 = time.perf_counter()
    tracemalloc.start()

    counts = Counter()

    # referencias locales (micro-optimización)
    _iter = iter_ndjson
    _extract = extract_mentions_list
    _update = counts.update

    for obj in _iter(file_path):
        content = obj.get("content") or obj.get("text")
        if content:
            _update(_extract(content))

    top10 = counts.most_common(10)

    elapsed = time.perf_counter() - t0
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    print(f"[q3_time] tiempo: {elapsed:.4f}s | memoria pico: {peak/(1024*1024):.3f} MB")

    return top10

if __name__ == "__main__":
    ruta = "src/farmers-protest-tweets-2021-2-4.json"
    print("q3_time ->", q3_time(ruta))
