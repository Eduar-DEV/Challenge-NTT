#!/usr/bin/env python3
# -*- coding: utf-8 -*-

from typing import List, Tuple
from collections import Counter
import time, tracemalloc
from emoji_utils import iter_ndjson, extract_emojis_list

def q2_time(file_path: str) -> List[Tuple[str, int]]:
    """
    Top 10 emojis más usados (optimizado para TIEMPO).
    - Un solo pase
    - Usa Counter.update(list) para minimizar overhead en Python
    Imprime tiempo total y memoria pico.
    """
    t0 = time.perf_counter()
    tracemalloc.start()

    counts = Counter()

    # Referencias locales (micro-optimización en bucle apretado)
    _iter = iter_ndjson
    _extract_list = extract_emojis_list
    _update = counts.update

    for obj in _iter(file_path):
        content = obj.get("content") or obj.get("text")
        if content:
            _update(_extract_list(content))

    top10 = counts.most_common(10)

    elapsed = time.perf_counter() - t0
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    print(f"[q2_time] tiempo: {elapsed:.4f}s | memoria pico: {peak/(1024*1024):.3f} MB")

    return top10

if __name__ == "__main__":
    ruta = "src/farmers-protest-tweets-2021-2-4.json"
    print("q2_time ->", q2_time(ruta))
