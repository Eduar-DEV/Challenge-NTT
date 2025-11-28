#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import json
from collections import Counter, defaultdict
import time, tracemalloc

def top10_fechas_y_usuarios(ruta):
    """
    Lee NDJSON y muestra:
      - Top 10 fechas (YYYY-MM-DD) con más tweets
      - Para cada fecha, el username con más publicaciones ese día
    Asume:
      obj['date'] -> 'YYYY-MM-DDTHH:MM:SS±HH:MM'
      obj['user']['username'] -> string
    """
    print(f"📂 Analizando: {ruta}")
    inicio = time.perf_counter()
    tracemalloc.start()

    conteo_por_dia = Counter()
    usuarios_por_dia = defaultdict(Counter)

    with open(ruta, "r", encoding="utf-8") as f:
        for i, linea in enumerate(f, 1):
            linea = linea.strip()
            if not linea:
                continue
            try:
                obj = json.loads(linea)
            except json.JSONDecodeError:
                # línea inválida, seguir
                continue

            # --- fecha (solo día) ---
            fecha_str = obj.get("date")
            if not isinstance(fecha_str, str):
                continue
            # formato: '2021-02-12T01:36:49+00:00' -> '2021-02-12'
            if "T" in fecha_str:
                dia = fecha_str.split("T", 1)[0]
            else:
                dia = fecha_str[:10]  # fallback

            # --- username ---
            user = obj.get("user") or {}
            username = user.get("username")
            if not isinstance(username, str) or not username:
                username = "desconocido"

            conteo_por_dia[dia] += 1
            usuarios_por_dia[dia][username] += 1

    # métricas
    tiempo = time.perf_counter() - inicio
    _, mem_pico = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    print(f"\n✅ Listo en {tiempo:.3f}s | Memoria pico: {mem_pico/(1024*1024):.2f} MB\n")

    # --- Top 10 fechas ---
    print("📅 Top 10 fechas con más tweets:")
    for dia, total in conteo_por_dia.most_common(10):
        top_user, n = usuarios_por_dia[dia].most_common(1)[0]
        print(f"{dia}: {total} tweets — usuario más activo: {top_user} ({n})")

if __name__ == "__main__":
    # Cambia la ruta si tu archivo está en otro lugar
    top10_fechas_y_usuarios("src/farmers-protest-tweets-2021-2-4.json")
