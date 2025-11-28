#!/usr/bin/env python3
# -*- coding: utf-8 -*-

from typing import List, Tuple
from collections import Counter
from datetime import date
import json, time, tracemalloc

def _iter_ndjson(file_path: str):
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

def _parse_date_only(dt_str: str) -> date:
    """'YYYY-MM-DDThh:mm:ss±HH:MM' -> datetime.date(YYYY, MM, DD)."""
    y, m, d = dt_str[:10].split("-")
    return date(int(y), int(m), int(d))

def q1_memory(file_path: str) -> List[Tuple[date, str]]:
    """
    Top 10 fechas con más tweets y, por cada fecha, el usuario con más publicaciones.
    Versión orientada a menor uso de memoria (dos pasadas).
    Retorna: [(date, username_top), ...]
    También imprime tiempo total y memoria pico.
    """
    t0 = time.perf_counter()
    tracemalloc.start()

    # Pase 1: conteo por día
    count_by_day = Counter()
    for obj in _iter_ndjson(file_path):
        dt = obj.get("date")
        if not isinstance(dt, str):
            continue
        day = _parse_date_only(dt)
        count_by_day[day] += 1

    top_days = [d for d, _ in count_by_day.most_common(10)]
    top_set = set(top_days)

    # Pase 2: usuarios solo para días top
    users_by_day = {d: Counter() for d in top_days}
    for obj in _iter_ndjson(file_path):
        dt = obj.get("date")
        if not isinstance(dt, str):
            continue
        day = _parse_date_only(dt)
        if day not in top_set:
            continue

        user = obj.get("user") or {}
        username = user.get("username")
        if not isinstance(username, str) or not username:
            username = "desconocido"
        users_by_day[day][username] += 1

    result: List[Tuple[date, str]] = []
    for d in top_days:
        top_user, _ = users_by_day[d].most_common(1)[0]
        result.append((d, top_user))

    elapsed = time.perf_counter() - t0
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    print(f"[q1_memory] tiempo: {elapsed:.4f}s | memoria pico: {peak/(1024*1024):.3f} MB")

    return result

if __name__ == "__main__":
    ruta = "src/farmers-protest-tweets-2021-2-4.json"
    print("q1_memory ->", q1_memory(ruta))
