#!/usr/bin/env python3
# -*- coding: utf-8 -*-

from typing import List, Tuple
from collections import Counter
import time, tracemalloc
from emoji_utils import iter_ndjson, extract_emojis_iter

def q2_memory(file_path: str) -> List[Tuple[str, int]]:
    """
    Top 10 emojis más usados (optimizado para MEMORIA).
    - Un solo pase
    - Evita listas intermedias: procesa emojis en streaming
    Imprime tiempo total y memoria pico.
    """
    t0 = time.perf_counter()
    tracemalloc.start()

    counts = Counter()

    # Referencias locales
    _iter = iter_ndjson
    _extract_iter = extract_emojis_iter

    for obj in _iter(file_path):
        content = obj.get("content") or obj.get("text")
        if not content:
            continue
        for e in _extract_iter(content):   # sin listas intermedias
            counts[e] += 1

    top10 = counts.most_common(10)

    elapsed = time.perf_counter() - t0
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    print(f"[q2_memory] tiempo: {elapsed:.4f}s | memoria pico: {peak/(1024*1024):.3f} MB")

    return top10

if __name__ == "__main__":
    ruta = "src/farmers-protest-tweets-2021-2-4.json"
    print("q2_memory ->", q2_memory(ruta))
