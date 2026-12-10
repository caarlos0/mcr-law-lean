"""Cross-reference resolver and formal fault detector."""

from __future__ import annotations

import csv
import json
from dataclasses import asdict, dataclass
from pathlib import Path

from scripts.desig import decode_artigo
from scripts.parse_norma import ParsedArtigo, ParsedNorma
from scripts.sources.sapl import NormaMeta


@dataclass
class Achado:
    id: str
    categoria: str
    grau: str  # "certo" | "provavel"
    urn_origem: str
    norma_origem: str
    url_origem: str
    urn_alvo: str
    norma_alvo: str
    url_alvo: str
    artigo: int
    paragrafo: int
    detalhe: str
    trecho: str
    teorema: str
    # Extra structured fields for Lean code generation
    payload: dict


def _is_leap(year: int) -> bool:
    return (year % 4 == 0 and year % 100 != 0) or year % 400 == 0


def _days_in_month(month: int, year: int) -> int:
    if month == 2:
        return 29 if _is_leap(year) else 28
    if month in (4, 6, 9, 11):
        return 30
    return 31


def _date_valid(day: int, month: int, year: int) -> bool:
    return 1 <= month <= 12 and 1 <= day <= _days_in_month(month, year)


def _iso_to_int(iso: str | None) -> int | None:
    if not iso or len(iso) < 10:
        return None
    digits = iso[:10].replace("-", "")
    if len(digits) == 8 and digits.isdigit():
        return int(digits)
    return None


def _norm_key(tipo_sigla: str, numero: str, ano: int) -> tuple[str, str, int]:
    clean_num = numero.replace(".", "").lstrip("0") or "0"
    return (tipo_sigla.upper(), clean_num, ano)


def analyze_corpus(
    catalog: list[NormaMeta],
    parsed_by_urn: dict[str, ParsedNorma],
) -> tuple[list[Achado], dict]:
    """Analyze parsed norms and return (findings, summary)."""
    by_key: dict[tuple[str, str, int], NormaMeta] = {}
    for meta in catalog:
        by_key[_norm_key(meta.tipo_sigla, meta.numero, meta.ano)] = meta

    # 1. Propagate explicit repeals across the corpus
    revogada_norma: dict[str, list[str]] = {}
    revogado_artigo: dict[tuple[str, int], list[str]] = {}

    for meta in catalog:
        parsed = parsed_by_urn.get(meta.urn)
        if not parsed:
            continue
        if parsed.self_revogada:
            revogada_norma.setdefault(meta.urn, []).append("cabecalho_oficial")
        for rev in parsed.revogacoes:
            target = by_key.get(_norm_key(rev.target_tipo, rev.target_numero, rev.target_ano))
            if not target or target.urn == meta.urn:
                continue
            if rev.artigo == 0:
                revogada_norma.setdefault(target.urn, []).append(meta.urn)
            else:
                revogado_artigo.setdefault((target.urn, rev.artigo), []).append(meta.urn)

    achados: list[Achado] = []
    seq = 0

    def next_id(prefix: str) -> tuple[str, str]:
        nonlocal seq
        seq += 1
        return f"MCR-{seq:05d}", f"{prefix}_{seq:05d}"

    for meta in catalog:
        parsed = parsed_by_urn.get(meta.urn)
        if not parsed:
            continue
        label_origem = f"{meta.tipo_sigla} {meta.numero}/{meta.ano}"

        # Skip broken-reference checks if the citing norm itself was repealed
        citing_repealed = meta.urn in revogada_norma

        # 2. Duplicate article numbering (skip consolidated texts that show historical redactions)
        seen: set[int] = set()
        dups: list[int] = []
        if not parsed.has_consolidated_history:
            for desig in parsed.artigos_ordem:
                if desig in seen and desig not in dups:
                    dups.append(desig)
                seen.add(desig)
        if dups:
            aid, thm = next_id("dup")
            achados.append(
                Achado(
                    id=aid,
                    categoria="numeracao_duplicada",
                    grau="provavel",
                    urn_origem=meta.urn,
                    norma_origem=label_origem,
                    url_origem=meta.url_norma,
                    urn_alvo=meta.urn,
                    norma_alvo=label_origem,
                    url_alvo=meta.url_norma,
                    artigo=dups[0],
                    paragrafo=0,
                    detalhe=f"Artigo duplicado: {', '.join(decode_artigo(d) for d in dups)}",
                    trecho=meta.ementa[:160],
                    teorema=thm,
                    payload={"artigos_ordem": parsed.artigos_ordem, "duplicados": dups},
                )
            )

        # 3. Impossible calendar dates & expired deadlines at publication
        pub_int = _iso_to_int(meta.data_publicacao or meta.data)
        for d in parsed.datas:
            if not _date_valid(d.dia, d.mes, d.ano):
                aid, thm = next_id("data_imp")
                achados.append(
                    Achado(
                        id=aid,
                        categoria="data_impossivel",
                        grau="certo",
                        urn_origem=meta.urn,
                        norma_origem=label_origem,
                        url_origem=meta.url_norma,
                        urn_alvo=meta.urn,
                        norma_alvo=label_origem,
                        url_alvo=meta.url_norma,
                        artigo=0,
                        paragrafo=0,
                        detalhe=f"Data inexistente: {d.dia:02d}/{d.mes:02d}/{d.ano}",
                        trecho=d.snippet,
                        teorema=thm,
                        payload={"dia": d.dia, "mes": d.mes, "ano": d.ano},
                    )
                )
            elif d.is_prazo and pub_int is not None:
                prazo_int = d.ano * 10000 + d.mes * 100 + d.dia
                if prazo_int < pub_int:
                    aid, thm = next_id("prazo")
                    achados.append(
                        Achado(
                            id=aid,
                            categoria="prazo_vencido_na_publicacao",
                            grau="provavel",
                            urn_origem=meta.urn,
                            norma_origem=label_origem,
                            url_origem=meta.url_norma,
                            urn_alvo=meta.urn,
                            norma_alvo=label_origem,
                            url_alvo=meta.url_norma,
                            artigo=0,
                            paragrafo=0,
                            detalhe=f"Prazo {prazo_int} anterior à publicação {pub_int}",
                            trecho=d.snippet,
                            teorema=thm,
                            payload={"prazo": prazo_int, "publicacao": pub_int},
                        )
                    )

        # 4. Repeated adjacent words
        for rep in parsed.repeticoes:
            aid, thm = next_id("rep")
            achados.append(
                Achado(
                    id=aid,
                    categoria="palavra_repetida",
                    grau="certo",
                    urn_origem=meta.urn,
                    norma_origem=label_origem,
                    url_origem=meta.url_norma,
                    urn_alvo=meta.urn,
                    norma_alvo=label_origem,
                    url_alvo=meta.url_norma,
                    artigo=0,
                    paragrafo=0,
                    detalhe=f'Palavra repetida: "{rep.palavra} {rep.palavra}"',
                    trecho=rep.snippet,
                    teorema=thm,
                    payload={"palavras": [rep.palavra, rep.palavra]},
                )
            )

        # 5. Cross-references (only for non-repealed citing norms and non-repeal clauses)
        if citing_repealed:
            continue
        seen_rem_keys: set[tuple[str, int]] = set()
        for rem in parsed.remissoes:
            if rem.is_repeal_clause:
                continue
            target = by_key.get(_norm_key(rem.target_tipo, rem.target_numero, rem.target_ano))
            if not target or target.urn == meta.urn:
                continue
            rem_dedup = (target.urn, rem.artigo)
            if rem_dedup in seen_rem_keys:
                continue
            seen_rem_keys.add(rem_dedup)
            label_alvo = f"{target.tipo_sigla} {target.numero}/{target.ano}"
            target_parsed = parsed_by_urn.get(target.urn)

            if target.urn in revogada_norma:
                aid, thm = next_id("rem_norma_rev")
                achados.append(
                    Achado(
                        id=aid,
                        categoria="remissao_norma_revogada",
                        grau="provavel",
                        urn_origem=meta.urn,
                        norma_origem=label_origem,
                        url_origem=meta.url_norma,
                        urn_alvo=target.urn,
                        norma_alvo=label_alvo,
                        url_alvo=target.url_norma,
                        artigo=rem.artigo,
                        paragrafo=rem.paragrafo,
                        detalhe=f"Remissão à norma revogada {label_alvo}",
                        trecho=rem.snippet,
                        teorema=thm,
                        payload={
                            "revogada": True,
                            "artigos": [],
                            "verificavel": True,
                            "anexos_opacos": False,
                            "remissao": {"artigo": rem.artigo, "paragrafo": rem.paragrafo, "inciso": 0},
                            "esperado": "normaRevogada",
                        },
                    )
                )
                continue

            if rem.artigo == 0 or not target_parsed or not target_parsed.artigos:
                continue

            art_map: dict[int, ParsedArtigo] = {a.desig: a for a in target_parsed.artigos}
            target_art = art_map.get(rem.artigo)
            art_revoked = (target.urn, rem.artigo) in revogado_artigo or (
                target_art is not None and target_art.revogado
            )

            art_records = [
                {
                    "num": a.desig,
                    "revogado": a.revogado or ((target.urn, a.desig) in revogado_artigo),
                    "paragrafos": sorted(set(a.paragrafos)),
                    "paragrafos_revogados": sorted(set(a.paragrafos_revogados)),
                }
                for a in sorted(target_parsed.artigos, key=lambda x: x.desig)
            ]

            max_art = max(art_map) if art_map else 0
            max_art_num = max_art // 100
            # Require high article-extraction coverage and exclude interior base-article
            # gaps (which come from SAPL's embedded OCR dropping e.g. "Art. 7°" -> "Art. r").
            well_parsed = max_art_num > 0 and len(art_map) >= max(1, int(max_art_num * 0.6))
            is_out_of_bounds = rem.artigo > max_art
            is_missing_suffix = (rem.artigo % 100) != 0 and ((rem.artigo // 100) * 100) in art_map
            if (
                target_art is None
                and not target_parsed.anexos_opacos
                and target_parsed.has_closing_clause
                and well_parsed
                and (is_out_of_bounds or is_missing_suffix)
            ):
                aid, thm = next_id("rem_art_inex")
                achados.append(
                    Achado(
                        id=aid,
                        categoria="remissao_artigo_inexistente",
                        grau="provavel",
                        urn_origem=meta.urn,
                        norma_origem=label_origem,
                        url_origem=meta.url_norma,
                        urn_alvo=target.urn,
                        norma_alvo=label_alvo,
                        url_alvo=target.url_norma,
                        artigo=rem.artigo,
                        paragrafo=rem.paragrafo,
                        detalhe=f"{decode_artigo(rem.artigo)} não encontrado em {label_alvo}",
                        trecho=rem.snippet,
                        teorema=thm,
                        payload={
                            "revogada": False,
                            "artigos": art_records,
                            "verificavel": True,
                            "anexos_opacos": False,
                            "remissao": {"artigo": rem.artigo, "paragrafo": rem.paragrafo, "inciso": 0},
                            "esperado": "artigoInexistente",
                        },
                    )
                )
            elif target_art is not None and art_revoked:
                aid, thm = next_id("rem_art_rev")
                achados.append(
                    Achado(
                        id=aid,
                        categoria="remissao_artigo_revogado",
                        grau="provavel",
                        urn_origem=meta.urn,
                        norma_origem=label_origem,
                        url_origem=meta.url_norma,
                        urn_alvo=target.urn,
                        norma_alvo=label_alvo,
                        url_alvo=target.url_norma,
                        artigo=rem.artigo,
                        paragrafo=rem.paragrafo,
                        detalhe=f"{decode_artigo(rem.artigo)} revogado em {label_alvo}",
                        trecho=rem.snippet,
                        teorema=thm,
                        payload={
                            "revogada": False,
                            "artigos": art_records,
                            "verificavel": True,
                            "anexos_opacos": False,
                            "remissao": {"artigo": rem.artigo, "paragrafo": rem.paragrafo, "inciso": 0},
                            "esperado": "artigoRevogado",
                        },
                    )
                )

    by_cat: dict[str, int] = {}
    for a in achados:
        by_cat[a.categoria] = by_cat.get(a.categoria, 0) + 1

    summary = {
        "normas_no_catalogo": len(catalog),
        "normas_com_texto": len(parsed_by_urn),
        "normas_revogadas_detectadas": len(revogada_norma),
        "total_achados": len(achados),
        "por_categoria": by_cat,
    }
    return achados, summary


def write_results(achados: list[Achado], summary: dict, out_dir: Path) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "achados.json").write_text(
        json.dumps([asdict(a) for a in achados], ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    (out_dir / "resumo.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    csv_fields = [
        "id",
        "categoria",
        "grau",
        "norma_origem",
        "url_origem",
        "norma_alvo",
        "url_alvo",
        "artigo",
        "paragrafo",
        "detalhe",
        "trecho",
        "teorema",
    ]
    with (out_dir / "achados.csv").open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=csv_fields)
        writer.writeheader()
        for a in achados:
            row = asdict(a)
            writer.writerow({k: row[k] for k in csv_fields})
