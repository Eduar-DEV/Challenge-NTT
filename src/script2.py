#!/usr/bin/env python3
# -*- coding: utf-8 -*-

from typing import List, Tuple
from collections import Counter, defaultdict
from datetime import date
import json, time, tracemalloc

# --- Utilidad: iterador NDJSON (streaming) ---
def _iter_ndjson(file_path: str):
    with open(file_path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                yield json.loads(line)
            except json.JSONDecodeError:
                continue

# --- Parser rápido de fecha: 'YYYY-MM-DDThh:mm:ss±HH:MM' -> date(YYYY,MM,DD) ---
def _parse_date_only(dt_str: str) -> date:
    y, m, d = dt_str[:10].split("-")
    return date(int(y), int(m), int(d))

# =============================================================================
# q1_time: prioriza velocidad (un pase)
# =============================================================================
def q1_time(file_path: str) -> List[Tuple[date, str]]:
    """
    Top 10 fechas (más tweets) y usuario con más publicaciones por día.
    Devuelve: [(date, username_top), ...]
    Imprime: tiempo total y memoria pico de esta función.
    """
    t0 = time.perf_counter()
    tracemalloc.start()

    count_by_day = Counter()
    users_by_day = defaultdict(Counter)

    for obj in _iter_ndjson(file_path):
        dt = obj.get("date")
        if not isinstance(dt, str):
            continue
        day = _parse_date_only(dt)

        user = obj.get("user") or {}
        username = user.get("username")
        if not isinstance(username, str) or not username:
            username = "desconocido"

        count_by_day[day] += 1
        users_by_day[day][username] += 1

    top_days = [d for d, _ in count_by_day.most_common(10)]
    result: List[Tuple[date, str]] = []
    for d in top_days:
        top_user, _ = users_by_day[d].most_common(1)[0]
        result.append((d, top_user))

    elapsed = time.perf_counter() - t0
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    print(f"[q1_time] tiempo: {elapsed:.4f}s | memoria pico: {peak/(1024*1024):.3f} MB")

    return result

# =============================================================================
# q1_memory: prioriza menor memoria (dos pases)
# =============================================================================
def q1_memory(file_path: str) -> List[Tuple[date, str]]:
    """
    Top 10 fechas (más tweets) y usuario con más publicaciones por día.
    Devuelve: [(date, username_top), ...]
    Imprime: tiempo total y memoria pico de esta función.
    Diseñada para menor huella de memoria (dos pases).
    """
    t0 = time.perf_counter()
    tracemalloc.start()

    # Pase 1: contar por día
    count_by_day = Counter()
    for obj in _iter_ndjson(file_path):
        dt = obj.get("date")
        if not isinstance(dt, str):
            continue
        day = _parse_date_only(dt)
        count_by_day[day] += 1

    top_days = [d for d, _ in count_by_day.most_common(10)]
    top_set = set(top_days)

    # Pase 2: contar usuarios solo en días top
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

# --- Ejemplo de ejecución ---
if __name__ == "__main__":
    ruta = "src/farmers-protest-tweets-2021-2-4.json"

    r1 = q1_time(ruta)
    print("q1_time ->", r1)   # [(datetime.date(...), "usuario"), ...]

    r2 = q1_memory(ruta)
    print("q1_memory ->", r2) # [(datetime.date(...), "usuario"), ...]
