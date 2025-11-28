#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import json
import re
from typing import Iterator, Any, Dict, List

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

# Regex robusto para emojis (incluye banderas, variation selectors y secuencias ZWJ)
EMOJI_RE = re.compile(
    r'(?:'
    r'[\U0001F1E6-\U0001F1FF]{2}'            # banderas (pares RI)
    r'|[\U0001F600-\U0001F64F]'              # emoticonos
    r'|[\U0001F300-\U0001F5FF]'              # símbolos/pictogramas
    r'|[\U0001F680-\U0001F6FF]'              # transporte
    r'|[\U0001F700-\U0001F77F]'              # alquimia
    r'|[\U0001F780-\U0001F7FF]'              # geom. extendida
    r'|[\U0001F800-\U0001F8FF]'              # flechas supl. C
    r'|[\U0001F900-\U0001F9FF]'              # pictos supl.
    r'|[\U0001FA00-\U0001FAFF]'              # pictos supl. A
    r'|[\U0001FB00-\U0001FBFF]'              # símbolos extendidos
    r'|[\u2600-\u26FF]'                      # misceláneos
    r'|[\u2700-\u27BF]'                      # dingbats
    r')'
    r'(?:\uFE0F|\uFE0E)?'                    # variation selector opcional
    r'(?:\u200D(?:'                          # secuencias con ZWJ
    r'[\U0001F600-\U0001F64F]|[\U0001F300-\U0001F5FF]|'
    r'[\U0001F680-\U0001F6FF]|[\U0001F700-\U0001F77F]|'
    r'[\U0001F780-\U0001F7FF]|[\U0001F800-\U0001F8FF]|'
    r'[\U0001F900-\U0001F9FF]|[\U0001FA00-\U0001FAFF]|'
    r'[\u2600-\u26FF]|[\u2700-\u27BF]'
    r')(?:\uFE0F|\uFE0E)?)*'
)

def extract_emojis_list(text: str) -> List[str]:
    """Devuelve una LISTA de emojis (incluyendo secuencias) encontrados en el texto."""
    if not isinstance(text, str) or not text:
        return []
    return EMOJI_RE.findall(text)

def extract_emojis_iter(text: str):
    """Generador que rinde emojis uno a uno (evita crear listas)."""
    if not isinstance(text, str) or not text:
        return
    # finditer proporciona Match objects; .group(0) es el emoji completo
    for m in EMOJI_RE.finditer(text):
        yield m.group(0)
