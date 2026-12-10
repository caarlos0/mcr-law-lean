"""LexML URN helpers (municipal, estadual, federal).

Format follows LexML Brasil:
  urn:lex:br;parana;marechal.candido.rondon:municipal:lei.complementar:2025-12-16;167
  urn:lex:br;parana:estadual:lei:2026-11-25;23535
  urn:lex:br:federal:lei:1998-02-26;95
"""

from __future__ import annotations

import re
import unicodedata

TIPO_TO_LEXML = {
    "LO": "lei",
    "LC": "lei.complementar",
    "LOM": "lei.organica",
    "ELO": "emenda.lei.organica",
    "DL": "decreto.legislativo",
    "RI": "regimento.interno",
    "DEC": "decreto",
    "RES": "resolucao",
}


def slugify(text: str) -> str:
    norm = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode("ascii")
    norm = re.sub(r"[^a-zA-Z0-9]+", ".", norm.lower()).strip(".")
    return norm


def build_urn(
    esfera: str,
    tipo_sigla: str,
    data_iso: str,
    numero: str,
    estado: str | None = None,
    municipio: str | None = None,
) -> str:
    """Build a canonical LexML URN."""
    localidade = ["br"]
    if estado:
        localidade.append(slugify(estado))
    if municipio:
        localidade.append(slugify(municipio))

    esfera_map = {"M": "municipal", "E": "estadual", "F": "federal"}
    autoridade = esfera_map.get(esfera.upper(), esfera.lower())
    tipo = TIPO_TO_LEXML.get(tipo_sigla.upper(), slugify(tipo_sigla))
    num_clean = re.sub(r"[^0-9A-Za-z]+", "", str(numero))
    data_clean = data_iso or "0000-00-00"
    return f"urn:lex:{';'.join(localidade)}:{autoridade}:{tipo}:{data_clean};{num_clean}"


def lean_ident(urn: str) -> str:
    """Convert a URN into a valid Lean 4 identifier."""
    ident = re.sub(r"[^a-zA-Z0-9]+", "_", urn).strip("_").lower()
    if not ident or ident[0].isdigit():
        ident = "n_" + ident
    return ident
