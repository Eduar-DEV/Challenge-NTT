# src/ndjson_reader.py
from typing import Iterator, Any, Callable
import json

try:
    import orjson  # opcional, acelera bastante
    _loads_fast: Callable[[bytes], Any] = orjson.loads
except ImportError:
    _loads_fast = None  # fallback a json.loads

def iter_tweets_time(file_path: str) -> Iterator[dict]:
    """Parser rápido: usa orjson si está disponible."""
    if _loads_fast is None:
        loader = json.loads  # str -> dict
        open_mode = "r"
    else:
        loader = _loads_fast  # bytes -> dict
        open_mode = "rb"
    with open(file_path, open_mode) as fh:
        for line in fh:
            if not line.strip():
                continue
            yield loader(line)

def iter_tweets_memory(file_path: str) -> Iterator[dict]:
    """Parser mínimo en memoria: usa json std y evita crear copias."""
    with open(file_path, "r") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            yield json.loads(line)


def _print_samples(file_path: str, limit: int = 5) -> None:
    """Muestra en consola los primeros tweets parseados."""
    print(f"Mostrando {limit} tweets parseados desde {file_path}:")
    for idx, tweet in enumerate(iter_tweets_time(file_path), start=1):
        print(tweet)
        if idx >= limit:
            break


if __name__ == "__main__":
    import argparse
    import time
    import tracemalloc

    parser = argparse.ArgumentParser(description="Parsea un NDJSON de tweets y muestra ejemplos.")
    parser.add_argument("file_path", help="Ruta al archivo NDJSON (.json) a parsear.")
    parser.add_argument(
        "--limit",
        type=int,
        default=5,
        help="Cantidad de tweets a mostrar (por defecto 5).",
    )
    parser.add_argument(
        "--measure",
        action="store_true",
        help="Mide tiempo y memoria parseando todo el archivo.",
    )
    args = parser.parse_args()
    _print_samples(args.file_path, args.limit)
    if args.measure:
        # Medir tiempo
        start_time = time.perf_counter()
        tweet_count = sum(1 for _ in iter_tweets_time(args.file_path))
        elapsed = time.perf_counter() - start_time
        print(f"\nTiempo total para parsear {tweet_count} tweets: {elapsed:.2f} segundos.")

        # Medir memoria
        tracemalloc.start()
        for _ in iter_tweets_memory(args.file_path):
            pass
        current, peak = tracemalloc.get_traced_memory()
        tracemalloc.stop()
        print(f"Memoria usada: {current / 10**6:.2f} MB; Pico de memoria: {peak / 10**6:.2f} MB.")
