"""Cross-reference resolver and formal fault detector."""

from __future__ import annotations

import csv
import json
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Literal

from scripts.desig import decode_alinea, decode_artigo, decode_inciso, decode_paragrafo
from scripts.parse_norma import ParsedArtigo, ParsedNorma
from scripts.quorum import (
    RULE_LABELS,
    QuorumConfig,
    eligible_approved_shortfall_rounds,
    evaluate_corpus_quorum,
    write_quorum_report,
)
from scripts.sources.sapl import NormaMeta

LC95_EFFECTIVE_DATE = 19980528

Evidencia = Literal["source_extracted", "structurally_checked", "kernel_verified"]
EVIDENCIA_VALUES: tuple[Evidencia, ...] = (
    "source_extracted",
    "structurally_checked",
    "kernel_verified",
)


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
    evidencia: Evidencia = "structurally_checked"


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


def _find_dups(seq: list[int]) -> list[int]:
    seen: set[int] = set()
    dups: list[int] = []
    for d in seq:
        if d in seen and d not in dups:
            dups.append(d)
        seen.add(d)
    return dups


def _find_bounded_gaps(seq: list[int], max_step: int = 10) -> list[tuple[int, int]]:
    if len(seq) < 2 or (seq[0] // 100) != 1:
        return []
    gaps: list[tuple[int, int]] = []
    for i in range(len(seq) - 1):
        a, b = seq[i], seq[i + 1]
        na, nb = a // 100, b // 100
        prev_n = (seq[i - 1] // 100) if i > 0 else 0
        next_n = (seq[i + 2] // 100) if i + 2 < len(seq) else 0
        if (prev_n and na < prev_n) or (next_n and next_n < nb):
            continue
        if na >= 1 and nb > na + 1 and (nb - na) <= max_step:
            gaps.append((a, b))
    return gaps


def _scope_label(art_desig: int, par_desig: int = 0, inc_desig: int = 0) -> str:
    parts = [decode_artigo(art_desig)]
    if par_desig:
        parts.append(decode_paragrafo(par_desig))
    if inc_desig:
        parts.append(f"inciso {decode_inciso(inc_desig)}")
    return ", ".join(parts)


def analyze_corpus(
    catalog: list[NormaMeta],
    parsed_by_urn: dict[str, ParsedNorma],
    quorum_config: QuorumConfig | dict | None = None,
    votacoes: list[dict] | dict | None = None,
    incomplete_materia_ids: list[int] | set[int] | None = None,
) -> tuple[list[Achado], dict]:
    """Analyze parsed norms and return (findings, summary)."""
    by_key: dict[tuple[str, str, int], NormaMeta] = {}
    for meta in catalog:
        by_key[_norm_key(meta.tipo_sigla, meta.numero, meta.ano)] = meta

    # 1. Propagate explicit repeals across the corpus
    revogada_norma: dict[str, list[str]] = {}
    revogada_norma_eventos: dict[str, list[tuple[int, NormaMeta, str]]] = {}
    revogado_artigo: dict[tuple[str, int], list[str]] = {}

    for meta in catalog:
        parsed = parsed_by_urn.get(meta.urn)
        if not parsed:
            continue
        if parsed.self_revogada:
            revogada_norma.setdefault(meta.urn, []).append("cabecalho_oficial")
        meta_date = _iso_to_int(meta.data) or 0
        for rev in parsed.revogacoes:
            target = by_key.get(_norm_key(rev.target_tipo, rev.target_numero, rev.target_ano))
            if not target or target.urn == meta.urn:
                continue
            if rev.artigo == 0:
                revogada_norma.setdefault(target.urn, []).append(meta.urn)
                revogada_norma_eventos.setdefault(target.urn, []).append((meta_date, meta, rev.snippet))
            else:
                revogado_artigo.setdefault((target.urn, rev.artigo), []).append(meta.urn)

    achados: list[Achado] = []
    seq = 0

    def next_id(prefix: str) -> tuple[str, str]:
        nonlocal seq
        seq += 1
        return f"MCR-{seq:05d}", f"{prefix}_{seq:05d}"

    def _hierarquia_lean(tipo_sigla: str) -> str | None:
        t = tipo_sigla.upper()
        if t == "LO":
            return "leiOrdinaria"
        if t == "LC":
            return "leiComplementar"
        if t in ("LOM", "ELO"):
            return "leiOrganica"
        return None

    def _fmt_brl(centavos: int) -> str:
        reais, cents = divmod(centavos, 100)
        return f"R$ {reais:_},{cents:02d}".replace("_", ".")

    def _fmt_pct(centesimos: int) -> str:
        inteiros, frac = divmod(centesimos, 100)
        return f"{inteiros:_},{frac:02d}%".replace("_", ".")

    def _fmt_fine(scaled: int, unit: str) -> str:
        if unit == "BRL":
            return _fmt_brl(scaled)
        whole, frac = divmod(scaled, 100)
        whole_str = f"{whole:_}".replace("_", ".")
        if frac == 0:
            return f"{whole_str} {unit}"
        return f"{whole_str},{frac:02d} {unit}"

    # Track explicit article-level amendments from non-repealed norms (superseded clauses)
    alterado_artigo: set[tuple[str, int]] = set()
    for meta in catalog:
        if meta.urn in revogada_norma:
            continue
        parsed = parsed_by_urn.get(meta.urn)
        if not parsed:
            continue
        for alt in parsed.artigos_alterados:
            target = by_key.get(_norm_key(alt.target_tipo, alt.target_numero, alt.target_ano))
            if target and target.urn != meta.urn:
                alterado_artigo.add((target.urn, alt.artigo))

    # 1b. Double repeals: a norm repealed in whole by two laws on strictly different dates
    for target_urn, events in revogada_norma_eventos.items():
        by_repealer: dict[str, tuple[int, NormaMeta, str]] = {}
        for ev_date, ev_meta, ev_snip in events:
            if ev_date > 0 and ev_meta.urn not in by_repealer:
                by_repealer[ev_meta.urn] = (ev_date, ev_meta, ev_snip)
        ordered = sorted(by_repealer.values(), key=lambda x: (x[0], x[1].urn))
        if len(ordered) >= 2:
            first_date, first_meta, _ = ordered[0]
            target_meta = next((m for m in catalog if m.urn == target_urn), None)
            if target_meta is None:
                continue
            label_alvo = f"{target_meta.tipo_sigla} {target_meta.numero}/{target_meta.ano}"
            label_first = f"{first_meta.tipo_sigla} {first_meta.numero}/{first_meta.ano}"
            for sec_date, sec_meta, sec_snip in ordered[1:]:
                if first_date < sec_date:
                    aid, thm = next_id("rev_dup")
                    label_sec = f"{sec_meta.tipo_sigla} {sec_meta.numero}/{sec_meta.ano}"
                    achados.append(
                        Achado(
                            id=aid,
                            categoria="revogacao_duplicada",
                            grau="certo",
                            urn_origem=sec_meta.urn,
                            norma_origem=label_sec,
                            url_origem=sec_meta.url_norma,
                            urn_alvo=target_meta.urn,
                            norma_alvo=label_alvo,
                            url_alvo=target_meta.url_norma,
                            artigo=0,
                            paragrafo=0,
                            detalhe=f"{label_alvo} já revogada por {label_first} ({first_date}) e revogada novamente em {sec_date}",
                            trecho=sec_snip,
                            teorema=thm,
                            payload={"primeira": first_date, "segunda": sec_date},
                        )
                    )

    for meta in catalog:
        parsed = parsed_by_urn.get(meta.urn)
        if not parsed:
            continue
        label_origem = f"{meta.tipo_sigla} {meta.numero}/{meta.ano}"
        data_sancao_int = _iso_to_int(meta.data)
        data_pub_int = _iso_to_int(meta.data_publicacao)

        # 1c. Publication date earlier than enactment/sanction date
        if data_sancao_int and data_pub_int and data_pub_int < data_sancao_int:
            aid, thm = next_id("pub_ant")
            achados.append(
                Achado(
                    id=aid,
                    categoria="publicacao_anterior_sancao",
                    grau="certo",
                    urn_origem=meta.urn,
                    norma_origem=label_origem,
                    url_origem=meta.url_norma,
                    urn_alvo=meta.urn,
                    norma_alvo=label_origem,
                    url_alvo=meta.url_norma,
                    artigo=0,
                    paragrafo=0,
                    detalhe=f"Publicação ({data_pub_int}) anterior à sanção ({data_sancao_int})",
                    trecho=meta.ementa[:160],
                    teorema=thm,
                    payload={"data_sancao": data_sancao_int, "data_publicacao": data_pub_int},
                )
            )

        # 1d. Generic repeal clause post-LC 107/2001 (2001-04-27)
        if parsed.clausula_revogacao_generica and data_sancao_int and data_sancao_int >= 20010427:
            aid, thm = next_id("rev_gen")
            achados.append(
                Achado(
                    id=aid,
                    categoria="clausula_revogacao_generica",
                    grau="certo",
                    urn_origem=meta.urn,
                    norma_origem=label_origem,
                    url_origem=meta.url_norma,
                    urn_alvo=meta.urn,
                    norma_alvo=label_origem,
                    url_alvo=meta.url_norma,
                    artigo=0,
                    paragrafo=0,
                    detalhe=f"Cláusula genérica de revogação vedada após LC 107/2001 ({data_sancao_int})",
                    trecho=parsed.clausula_revogacao_generica,
                    teorema=thm,
                    payload={"data_norma": data_sancao_int},
                )
            )

        # 1e. Norm hierarchy violation: Lei Ordinária repealing or amending Lei Complementar / Lei Orgânica
        h_orig = _hierarquia_lean(meta.tipo_sigla)
        if h_orig == "leiOrdinaria":
            seen_hier: set[str] = set()
            for rev in parsed.revogacoes:
                target = by_key.get(_norm_key(rev.target_tipo, rev.target_numero, rev.target_ano))
                if not target or target.urn in seen_hier:
                    continue
                h_alvo = _hierarquia_lean(target.tipo_sigla)
                if h_alvo in ("leiComplementar", "leiOrganica"):
                    seen_hier.add(target.urn)
                    aid, thm = next_id("hier")
                    label_alvo = f"{target.tipo_sigla} {target.numero}/{target.ano}"
                    achados.append(
                        Achado(
                            id=aid,
                            categoria="hierarquia_normativa",
                            grau="certo",
                            urn_origem=meta.urn,
                            norma_origem=label_origem,
                            url_origem=meta.url_norma,
                            urn_alvo=target.urn,
                            norma_alvo=label_alvo,
                            url_alvo=target.url_norma,
                            artigo=rev.artigo,
                            paragrafo=0,
                            detalhe=f"{label_origem} tenta revogar norma de hierarquia superior ({label_alvo})",
                            trecho=rev.snippet,
                            teorema=thm,
                            payload={"origem": h_orig, "alvo": h_alvo},
                        )
                    )
            for alt in parsed.alteracoes:
                target = by_key.get(_norm_key(alt.target_tipo, alt.target_numero, alt.target_ano))
                if not target or target.urn in seen_hier:
                    continue
                h_alvo = _hierarquia_lean(target.tipo_sigla)
                if h_alvo in ("leiComplementar", "leiOrganica"):
                    seen_hier.add(target.urn)
                    aid, thm = next_id("hier")
                    label_alvo = f"{target.tipo_sigla} {target.numero}/{target.ano}"
                    achados.append(
                        Achado(
                            id=aid,
                            categoria="hierarquia_normativa",
                            grau="certo",
                            urn_origem=meta.urn,
                            norma_origem=label_origem,
                            url_origem=meta.url_norma,
                            urn_alvo=target.urn,
                            norma_alvo=label_alvo,
                            url_alvo=target.url_norma,
                            artigo=0,
                            paragrafo=0,
                            detalhe=f"{label_origem} tenta alterar norma de hierarquia superior ({label_alvo})",
                            trecho=alt.snippet,
                            teorema=thm,
                            payload={"origem": h_orig, "alvo": h_alvo},
                        )
                    )

        # 1f. LC 95/1998 art. 10, II: Parágrafo único + numbered § in the same article
        if not parsed.has_consolidated_history:
            for art in parsed.artigos:
                if art.revogado:
                    continue
                active_pars = sorted({p for p in art.paragrafos if p not in art.paragrafos_revogados})
                if 1 in active_pars and any(p >= 100 for p in active_pars):
                    aid, thm = next_id("par_conf")
                    achados.append(
                        Achado(
                            id=aid,
                            categoria="paragrafo_unico_com_numerado",
                            grau="certo",
                            urn_origem=meta.urn,
                            norma_origem=label_origem,
                            url_origem=meta.url_norma,
                            urn_alvo=meta.urn,
                            norma_alvo=label_origem,
                            url_alvo=meta.url_norma,
                            artigo=art.desig,
                            paragrafo=1,
                            detalhe=f"{decode_artigo(art.desig)} declara Parágrafo único e parágrafo numerado (LC 95/1998, art. 10, II)",
                            trecho=meta.ementa[:160],
                            teorema=thm,
                            payload={"paragrafos": active_pars},
                        )
                    )

        # 1g. Budget credit arithmetic (Lei 4.320/1964, art. 43)
        for cred in parsed.creditos_orcamentarios:
            soma = sum(cred.parcelas)
            if soma != cred.declarado:
                aid, thm = next_id("cred_soma")
                achados.append(
                    Achado(
                        id=aid,
                        categoria="credito_adicional_soma_incorreta",
                        grau="provavel",
                        urn_origem=meta.urn,
                        norma_origem=label_origem,
                        url_origem=meta.url_norma,
                        urn_alvo=meta.urn,
                        norma_alvo=label_origem,
                        url_alvo=meta.url_norma,
                        artigo=0,
                        paragrafo=0,
                        detalhe=(
                            f"Soma das dotações ({_fmt_brl(soma)}) diverge do crédito "
                            f"declarado ({_fmt_brl(cred.declarado)})"
                        ),
                        trecho=cred.snippet,
                        teorema=thm,
                        payload={"declarado": cred.declarado, "parcelas": cred.parcelas},
                    )
                )

        # 1h. Written-out numerals vs numeric amounts (BRL and percentages)
        for num in parsed.numerais:
            if num.numerico != num.por_extenso:
                aid, thm = next_id("num_extenso")
                fmt = _fmt_brl if num.unidade == "centavos" else _fmt_pct
                achados.append(
                    Achado(
                        id=aid,
                        categoria="numeral_extenso_divergente",
                        grau="provavel",
                        urn_origem=meta.urn,
                        norma_origem=label_origem,
                        url_origem=meta.url_norma,
                        urn_alvo=meta.urn,
                        norma_alvo=label_origem,
                        url_alvo=meta.url_norma,
                        artigo=0,
                        paragrafo=0,
                        detalhe=(
                            f"Valor numérico ({fmt(num.numerico)}) diverge do valor "
                            f"por extenso ({fmt(num.por_extenso)})"
                        ),
                        trecho=num.snippet,
                        teorema=thm,
                        payload={
                            "unidade": num.unidade,
                            "numerico": num.numerico,
                            "por_extenso": num.por_extenso,
                            "par_original": num.par_original,
                        },
                    )
                )

        # Skip broken-reference checks if the citing norm itself was repealed
        citing_repealed = meta.urn in revogada_norma

        # 2. Duplicate article numbering (skip consolidated texts, double-scanned PDFs, and OCR misreads)
        seen: set[int] = set()
        dups: list[int] = []
        if not parsed.has_consolidated_history and not parsed.has_duplicate_scan:
            ordem = parsed.artigos_ordem
            filtered_ordem: list[int] = []
            for idx, desig in enumerate(ordem):
                n = desig // 100
                prev_n = (ordem[idx - 1] // 100) if idx > 0 else 0
                next_n = (ordem[idx + 1] // 100) if idx + 1 < len(ordem) else 0
                is_ocr_misread = False
                if (desig % 100) == 0:
                    if n >= 10 and (n % 10) in (0, 2, 8, 9):
                        base = n // 10
                        if (prev_n and base == prev_n + 1) or (next_n and base == next_n - 1):
                            is_ocr_misread = True
                        elif idx == 0 and base in (1, 4) and next_n and next_n <= 5:
                            is_ocr_misread = True
                    # Single-digit OCR confusion sandwiched cleanly between prev and prev+2 (e.g. 2, 8, 4 -> 3 misread as 8)
                    if prev_n > 0 and next_n == prev_n + 2 and n != prev_n + 1:
                        is_ocr_misread = True
                if not is_ocr_misread:
                    filtered_ordem.append(desig)
            # Keep only locally monotonic occurrences so out-of-order OCR digit misreads
            # (e.g. "Art. 1, Art. 9, Art. 6... Art. 9" or "Art. 35, 38, 38, 35") are not flagged.
            mono_ordem: list[int] = []
            for idx, desig in enumerate(filtered_ordem):
                n = desig // 100
                prev_n = (filtered_ordem[idx - 1] // 100) if idx > 0 else 0
                next_n = (filtered_ordem[idx + 1] // 100) if idx + 1 < len(filtered_ordem) else 0
                if (prev_n and n < prev_n) or (next_n and n > next_n):
                    continue
                mono_ordem.append(desig)
            all_desigs = set(parsed.artigos_ordem)
            for desig in mono_ordem:
                n = desig // 100
                if desig in seen and desig not in dups:
                    if n <= 1 or ((n - 1) * 100) in all_desigs:
                        dups.append(desig)
                seen.add(desig)
            ordem_for_lean = mono_ordem
        else:
            ordem_for_lean = parsed.artigos_ordem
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
                    payload={"artigos_ordem": ordem_for_lean, "duplicados": dups},
                )
            )

        # 2b. Expanded LC 95/1998 numbering & formatting checks (post-LC 95 norms with known date, confidence-gated)
        post_lc95 = data_sancao_int is not None and data_sancao_int >= LC95_EFFECTIVE_DATE
        clean_lc95_norm = (
            post_lc95
            and not parsed.has_consolidated_history
            and not parsed.has_duplicate_scan
            and not parsed.has_ocr_noise
        )
        if clean_lc95_norm:
            occs = parsed.artigo_ocorrencias

            # 2b.1 Article ordinal/cardinal formatting and Art. prefix (LC 95/1998, art. 10, I)
            seen_fmt: set[tuple[int, bool, bool]] = set()
            for occ in occs:
                if occ.suspect_ocr or occ.has_ocr_noise or occ.numero == 0:
                    continue
                valid_fmt = occ.usa_prefixo_art and (
                    (occ.numero <= 9 and occ.usa_ordinal) or (occ.numero >= 10 and not occ.usa_ordinal)
                )
                if valid_fmt:
                    continue
                fmt_key = (occ.desig, occ.usa_prefixo_art, occ.usa_ordinal)
                if fmt_key in seen_fmt:
                    continue
                seen_fmt.add(fmt_key)
                if not occ.usa_prefixo_art:
                    detalhe_fmt = (
                        f"{occ.raw_head}: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' "
                        f"em vez de '{occ.prefix}'"
                    )
                elif occ.numero <= 9:
                    detalhe_fmt = (
                        f"{occ.raw_head}: LC 95/1998, art. 10, I prevê numeração ordinal até o 9º"
                    )
                else:
                    detalhe_fmt = (
                        f"{occ.raw_head}: LC 95/1998, art. 10, I prevê numeração cardinal a partir do 10"
                    )
                aid, thm = next_id("fmt_art")
                achados.append(
                    Achado(
                        id=aid,
                        categoria="formatacao_artigo_lc95",
                        grau="provavel",
                        urn_origem=meta.urn,
                        norma_origem=label_origem,
                        url_origem=meta.url_norma,
                        urn_alvo=meta.urn,
                        norma_alvo=label_origem,
                        url_alvo=meta.url_norma,
                        artigo=occ.desig,
                        paragrafo=0,
                        detalhe=detalhe_fmt,
                        trecho=occ.snippet,
                        teorema=thm,
                        payload={
                            "numero": occ.numero,
                            "usa_prefixo_art": occ.usa_prefixo_art,
                            "usa_ordinal": occ.usa_ordinal,
                        },
                    )
                )

            # 2b.2 Bounded forward article gaps (adjacent increasing base pairs with trusted endpoints)
            if (
                not parsed.has_unparsed_artigo
                and not parsed.has_truncation
                and not parsed.anexos_opacos
                and len(occs) >= 2
                and occs[0].numero == 1
                and not occs[0].suspect_ocr
            ):
                art_seq = [o.desig for o in occs]
                for i in range(len(occs) - 1):
                    a_occ, b_occ = occs[i], occs[i + 1]
                    if (
                        a_occ.suspect_ocr
                        or b_occ.suspect_ocr
                        or a_occ.has_truncation
                        or a_occ.has_amendment_block
                        or a_occ.has_ocr_noise
                        or b_occ.has_ocr_noise
                    ):
                        continue
                    na, nb = a_occ.desig // 100, b_occ.desig // 100
                    prev_n = (occs[i - 1].desig // 100) if i > 0 else 0
                    next_n = (occs[i + 2].desig // 100) if i + 2 < len(occs) else 0
                    if (prev_n and na < prev_n) or (next_n and next_n < nb):
                        continue
                    if na >= 1 and nb > na + 1 and (nb - na) <= 20:
                        aid, thm = next_id("salto_art")
                        achados.append(
                            Achado(
                                id=aid,
                                categoria="salto_numeracao_artigo",
                                grau="provavel",
                                urn_origem=meta.urn,
                                norma_origem=label_origem,
                                url_origem=meta.url_norma,
                                urn_alvo=meta.urn,
                                norma_alvo=label_origem,
                                url_alvo=meta.url_norma,
                                artigo=b_occ.desig,
                                paragrafo=0,
                                detalhe=(
                                    f"Salto na numeração de artigos: {decode_artigo(a_occ.desig)} "
                                    f"seguido de {decode_artigo(b_occ.desig)}"
                                ),
                                trecho=b_occ.snippet,
                                teorema=thm,
                                payload={
                                    "sequencia": art_seq,
                                    "anterior": a_occ.desig,
                                    "posterior": b_occ.desig,
                                },
                            )
                        )

            # 2b.3 Per-occurrence child checks: lone § 1º, paragraph/inciso/alínea duplicates & gaps
            for occ in occs:
                if occ.has_ocr_noise or occ.has_amendment_block:
                    continue

                # Lone numbered paragraph (LC 95/1998, art. 10, II)
                if not occ.revogado and not occ.has_unparsed_paragrafo and not occ.has_truncation:
                    ativos = [p.desig for p in occ.paragrafos if not p.revogado]
                    revogados = [p.desig for p in occ.paragrafos if p.revogado]
                    if not revogados and (1 not in ativos) and ativos == [100]:
                        aid, thm = next_id("par_isolado")
                        achados.append(
                            Achado(
                                id=aid,
                                categoria="paragrafo_unico_numerado",
                                grau="provavel",
                                urn_origem=meta.urn,
                                norma_origem=label_origem,
                                url_origem=meta.url_norma,
                                urn_alvo=meta.urn,
                                norma_alvo=label_origem,
                                url_alvo=meta.url_norma,
                                artigo=occ.desig,
                                paragrafo=100,
                                detalhe=(
                                    f"{decode_artigo(occ.desig)} possui apenas § 1º; "
                                    f"LC 95/1998, art. 10, II prevê 'Parágrafo único'"
                                ),
                                trecho=occ.paragrafos[0].snippet,
                                teorema=thm,
                                payload={"ativos": ativos, "revogados": revogados},
                            )
                        )

                # Sibling paragraph duplicates & gaps (numbered paragraphs only; include revoked slots)
                num_pars = [p.desig for p in occ.paragrafos if p.desig >= 100]
                par_dups = _find_dups(num_pars)
                if par_dups:
                    aid, thm = next_id("par_dup")
                    achados.append(
                        Achado(
                            id=aid,
                            categoria="paragrafo_duplicado",
                            grau="provavel",
                            urn_origem=meta.urn,
                            norma_origem=label_origem,
                            url_origem=meta.url_norma,
                            urn_alvo=meta.urn,
                            norma_alvo=label_origem,
                            url_alvo=meta.url_norma,
                            artigo=occ.desig,
                            paragrafo=par_dups[0],
                            detalhe=(
                                f"Parágrafo duplicado em {decode_artigo(occ.desig)}: "
                                f"{', '.join(decode_paragrafo(d) for d in par_dups)}"
                            ),
                            trecho=occ.snippet,
                            teorema=thm,
                            payload={"sequencia": num_pars, "duplicados": par_dups},
                        )
                    )

                if not occ.has_unparsed_paragrafo and not occ.has_truncation and not parsed.has_truncation:
                    for a, b in _find_bounded_gaps(num_pars, max_step=10):
                        aid, thm = next_id("salto_par")
                        achados.append(
                            Achado(
                                id=aid,
                                categoria="salto_numeracao_paragrafo",
                                grau="provavel",
                                urn_origem=meta.urn,
                                norma_origem=label_origem,
                                url_origem=meta.url_norma,
                                urn_alvo=meta.urn,
                                norma_alvo=label_origem,
                                url_alvo=meta.url_norma,
                                artigo=occ.desig,
                                paragrafo=b,
                                detalhe=(
                                    f"Salto na numeração de parágrafos em {decode_artigo(occ.desig)}: "
                                    f"{decode_paragrafo(a)} seguido de {decode_paragrafo(b)}"
                                ),
                                trecho=occ.snippet,
                                teorema=thm,
                                payload={"sequencia": num_pars, "anterior": a, "posterior": b},
                            )
                        )

                # Inciso scopes: article caput + each paragraph separately
                inciso_scopes = [
                    (0, occ.incisos, occ.has_unparsed_inciso, occ.has_truncation, occ.has_ocr_noise, occ.snippet)
                ]
                for par in occ.paragrafos:
                    inciso_scopes.append(
                        (par.desig, par.incisos, par.has_unparsed_inciso, par.has_truncation, par.has_ocr_noise, par.snippet)
                    )

                for par_desig, scope_incs, scope_unparsed, scope_trunc, scope_ocr, scope_snip in inciso_scopes:
                    if scope_ocr:
                        continue
                    inc_seq = [inc.desig for inc in scope_incs]
                    scope_str = _scope_label(occ.desig, par_desig)

                    inc_dups = _find_dups(inc_seq)
                    if inc_dups:
                        aid, thm = next_id("inc_dup")
                        achados.append(
                            Achado(
                                id=aid,
                                categoria="inciso_duplicado",
                                grau="provavel",
                                urn_origem=meta.urn,
                                norma_origem=label_origem,
                                url_origem=meta.url_norma,
                                urn_alvo=meta.urn,
                                norma_alvo=label_origem,
                                url_alvo=meta.url_norma,
                                artigo=occ.desig,
                                paragrafo=par_desig,
                                detalhe=(
                                    f"Inciso duplicado em {scope_str}: "
                                    f"{', '.join(decode_inciso(d) for d in inc_dups)}"
                                ),
                                trecho=scope_snip,
                                teorema=thm,
                                payload={"sequencia": inc_seq, "duplicados": inc_dups},
                            )
                        )

                    if not scope_unparsed and not scope_trunc and not parsed.has_truncation:
                        for a, b in _find_bounded_gaps(inc_seq, max_step=10):
                            aid, thm = next_id("salto_inc")
                            achados.append(
                                Achado(
                                    id=aid,
                                    categoria="salto_numeracao_inciso",
                                    grau="provavel",
                                    urn_origem=meta.urn,
                                    norma_origem=label_origem,
                                    url_origem=meta.url_norma,
                                    urn_alvo=meta.urn,
                                    norma_alvo=label_origem,
                                    url_alvo=meta.url_norma,
                                    artigo=occ.desig,
                                    paragrafo=par_desig,
                                    detalhe=(
                                        f"Salto na numeração de incisos em {scope_str}: "
                                        f"{decode_inciso(a)} seguido de {decode_inciso(b)}"
                                    ),
                                    trecho=scope_snip,
                                    teorema=thm,
                                    payload={"sequencia": inc_seq, "anterior": a, "posterior": b},
                                )
                            )

                    # Alínea scopes: each inciso separately
                    for inc in scope_incs:
                        if inc.has_ocr_noise:
                            continue
                        ali_seq = [al.desig for al in inc.alineas]
                        inc_scope_str = _scope_label(occ.desig, par_desig, inc.desig)

                        ali_dups = _find_dups(ali_seq)
                        if ali_dups:
                            aid, thm = next_id("ali_dup")
                            achados.append(
                                Achado(
                                    id=aid,
                                    categoria="alinea_duplicada",
                                    grau="provavel",
                                    urn_origem=meta.urn,
                                    norma_origem=label_origem,
                                    url_origem=meta.url_norma,
                                    urn_alvo=meta.urn,
                                    norma_alvo=label_origem,
                                    url_alvo=meta.url_norma,
                                    artigo=occ.desig,
                                    paragrafo=par_desig,
                                    detalhe=(
                                        f"Alínea duplicada em {inc_scope_str}: "
                                        f"{', '.join(decode_alinea(d) for d in ali_dups)}"
                                    ),
                                    trecho=inc.snippet,
                                    teorema=thm,
                                    payload={"sequencia": ali_seq, "duplicados": ali_dups},
                                )
                            )

                        if not inc.has_unparsed_alinea and not inc.has_truncation and not parsed.has_truncation:
                            for a, b in _find_bounded_gaps(ali_seq, max_step=10):
                                aid, thm = next_id("salto_ali")
                                achados.append(
                                    Achado(
                                        id=aid,
                                        categoria="salto_numeracao_alinea",
                                        grau="provavel",
                                        urn_origem=meta.urn,
                                        norma_origem=label_origem,
                                        url_origem=meta.url_norma,
                                        urn_alvo=meta.urn,
                                        norma_alvo=label_origem,
                                        url_alvo=meta.url_norma,
                                        artigo=occ.desig,
                                        paragrafo=par_desig,
                                        detalhe=(
                                            f"Salto na numeração de alíneas em {inc_scope_str}: "
                                            f"{decode_alinea(a)} seguida de {decode_alinea(b)}"
                                        ),
                                        trecho=inc.snippet,
                                        teorema=thm,
                                        payload={"sequencia": ali_seq, "anterior": a, "posterior": b},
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
        self_repealed_targets: set[str] = set()
        for rem in parsed.remissoes:
            if rem.is_repeal_clause:
                t = by_key.get(_norm_key(rem.target_tipo, rem.target_numero, rem.target_ano))
                if t:
                    self_repealed_targets.add(t.urn)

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

            # Forward citation: unamended law cites a norm enacted in a later year
            target_date_int = _iso_to_int(target.data)
            snip_low = rem.snippet.lower()
            is_editorial_note = any(
                k in snip_low
                for k in ("(revogad", "(alterad", "(acrescid", "(incluíd", "(incluid", "(redação", "(redacao")
            )
            if (
                not parsed.has_consolidated_history
                and not is_editorial_note
                and target.ano > meta.ano
                and data_sancao_int
                and target_date_int
                and data_sancao_int < target_date_int
            ):
                aid, thm = next_id("rem_fut")
                achados.append(
                    Achado(
                        id=aid,
                        categoria="remissao_futura",
                        grau="provavel",
                        urn_origem=meta.urn,
                        norma_origem=label_origem,
                        url_origem=meta.url_norma,
                        urn_alvo=target.urn,
                        norma_alvo=label_alvo,
                        url_alvo=target.url_norma,
                        artigo=rem.artigo,
                        paragrafo=rem.paragrafo,
                        detalhe=f"Norma de {data_sancao_int} cita norma posterior {label_alvo} ({target_date_int})",
                        trecho=rem.snippet,
                        teorema=thm,
                        payload={"data_origem": data_sancao_int, "data_alvo": target_date_int},
                    )
                )

            if target.urn in revogada_norma:
                if meta.urn in revogada_norma[target.urn] or target.urn in self_repealed_targets:
                    continue
                if any(k in snip_low for k in ("revogad", "revoga ", "revoga-se", "revogam", "revogando")):
                    continue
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
            # Require at least 3 parsed articles and high coverage, exclude interior OCR gaps,
            # and exclude OCR ordinal misreads ("Art. 9º" -> "Art. 92", "art. 1º" -> "art. 19").
            well_parsed = max_art_num >= 3 and len(art_map) >= max(3, int(max_art_num * 0.6))
            is_out_of_bounds = rem.artigo > max_art
            is_missing_suffix = (rem.artigo % 100) != 0 and ((rem.artigo // 100) * 100) in art_map
            rem_num = rem.artigo // 100
            is_ocr_ref_ordinal = (
                (rem.artigo % 100) == 0
                and rem_num >= 10
                and (rem_num % 10) in (0, 2, 8, 9)
                and ((rem_num // 10) * 100) in art_map
                and f"{rem_num}º" not in rem.snippet
                and f"{rem_num}°" not in rem.snippet
            )
            if (
                target_art is None
                and not target_parsed.anexos_opacos
                and target_parsed.has_closing_clause
                and well_parsed
                and not is_ocr_ref_ordinal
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

    by_urn = {m.urn: m for m in catalog}
    quorum_summary: dict | None = None
    if quorum_config is not None or votacoes is not None:
        quorum_report = evaluate_corpus_quorum(
            catalog,
            quorum_config=quorum_config,
            votacoes=votacoes,
            incomplete_materia_ids=incomplete_materia_ids,
        )
        quorum_summary = quorum_report["resumo"]
        for entry in quorum_report["registros"]:
            meta = by_urn.get(entry["urn"])
            if meta is None:
                continue
            regra_label = RULE_LABELS.get(entry["regra"], str(entry["regra"]))
            for rnd in eligible_approved_shortfall_rounds(entry):
                aid, thm = next_id("quorum")
                payload = {
                    "regra": entry["regra"],
                    "membros": entry["membros"],
                    "sim": rnd["sim"],
                    "nao": rnd["nao"],
                    "abstencoes": rnd["abstencoes"],
                    "limiar": entry["limiar"],
                    "materia_id": entry["materia_id"],
                    "votacao_id": rnd["votacao_id"],
                }
                if rnd.get("turno"):
                    payload["turno"] = rnd["turno"]
                achados.append(
                    Achado(
                        id=aid,
                        categoria="quorum_insuficiente",
                        grau="certo",
                        urn_origem=meta.urn,
                        norma_origem=entry["norma"],
                        url_origem=meta.url_norma,
                        urn_alvo=meta.urn,
                        norma_alvo=entry["norma"],
                        url_alvo=meta.url_norma,
                        artigo=0,
                        paragrafo=0,
                        detalhe=(
                            f"Votação aprovada com {rnd['sim']} votos sim, abaixo do limiar de "
                            f"{entry['limiar']} ({regra_label}, {entry['membros']} membros)"
                        ),
                        trecho=(
                            f"SAPL ({rnd['resultado_sapl']}): sim={rnd['sim']}, "
                            f"nao={rnd['nao']}, abstencoes={rnd['abstencoes']} "
                            f"(matéria {entry['materia_id']}, votação {rnd['votacao_id']})"
                        ),
                        teorema=thm,
                        payload=payload,
                    )
                )

    # 6. Fine-range ordering and high-confidence incompatibility checks
    fine_audit_ranges: list[dict] = []
    fine_audit_pairs: list[dict] = []
    ordered_candidates: list[dict] = []
    inverted_count = 0
    ordered_count = 0

    for meta in catalog:
        parsed = parsed_by_urn.get(meta.urn)
        if not parsed or not parsed.faixas_multa:
            continue
        label_origem = f"{meta.tipo_sigla} {meta.numero}/{meta.ano}"
        norm_repealed = meta.urn in revogada_norma
        norm_verifiable = not parsed.has_duplicate_scan

        for fr in parsed.faixas_multa:
            clause_repealed = norm_repealed or fr.revogado or (meta.urn, fr.artigo) in revogado_artigo
            clause_superseded = (meta.urn, fr.artigo) in alterado_artigo
            operative = (not clause_repealed) and (not clause_superseded) and norm_verifiable
            ordered = fr.min_value <= fr.max_value

            offense_key: tuple[str, int, int, int] | None = None
            offense_key_str: str | None = None
            if fr.offense_ref is not None:
                ref = fr.offense_ref
                if ref["scope"] == "self":
                    offense_key = (meta.urn, ref["artigo"], ref["paragrafo"], ref["inciso"])
                else:
                    target = by_key.get(_norm_key(ref["target_tipo"], ref["target_numero"], ref["target_ano"]))
                    target_id = (
                        target.urn
                        if target is not None
                        else f"ext:{ref['target_tipo']}:{ref['target_numero']}/{ref['target_ano']}"
                    )
                    offense_key = (target_id, ref["artigo"], ref["paragrafo"], ref["inciso"])
                offense_key_str = (
                    f"{offense_key[0]}#art={offense_key[1]}&par={offense_key[2]}&inc={offense_key[3]}"
                )

            rec = {
                "urn": meta.urn,
                "norma": label_origem,
                "url": meta.url_norma,
                "artigo": fr.artigo,
                "paragrafo": fr.paragrafo,
                "inciso": fr.inciso,
                "min_value": fr.min_value,
                "max_value": fr.max_value,
                "unit": fr.unit,
                "raw_min": fr.raw_min,
                "raw_max": fr.raw_max,
                "raw_range": fr.raw_range,
                "clause_start": fr.clause_start,
                "clause_end": fr.clause_end,
                "range_start": fr.range_start,
                "range_end": fr.range_end,
                "start_line": fr.start_line,
                "end_line": fr.end_line,
                "offense_key": offense_key_str,
                "liable_party": fr.liable_party,
                "qualifiers": list(fr.qualifiers),
                "operative": operative,
                "ordered": ordered,
                "snippet": fr.snippet,
            }
            fine_audit_ranges.append(rec)

            if not operative:
                continue

            if not ordered:
                inverted_count += 1
                aid, thm = next_id("multa_inv")
                achados.append(
                    Achado(
                        id=aid,
                        categoria="multa_faixa_invertida",
                        grau="certo",
                        urn_origem=meta.urn,
                        norma_origem=label_origem,
                        url_origem=meta.url_norma,
                        urn_alvo=meta.urn,
                        norma_alvo=label_origem,
                        url_alvo=meta.url_norma,
                        artigo=fr.artigo,
                        paragrafo=fr.paragrafo,
                        detalhe=(
                            f"Faixa de multa invertida em {decode_artigo(fr.artigo)}: "
                            f"mínimo ({_fmt_fine(fr.min_value, fr.unit)}) maior que máximo "
                            f"({_fmt_fine(fr.max_value, fr.unit)})"
                        ),
                        trecho=fr.snippet,
                        teorema=thm,
                        payload={
                            "min_value": fr.min_value,
                            "max_value": fr.max_value,
                            "unit": fr.unit,
                            "raw_min": fr.raw_min,
                            "raw_max": fr.raw_max,
                            "clause_start": fr.clause_start,
                            "clause_end": fr.clause_end,
                            "range_start": fr.range_start,
                            "range_end": fr.range_end,
                            "start_line": fr.start_line,
                            "end_line": fr.end_line,
                            "inciso": fr.inciso,
                        },
                    )
                )
                continue

            ordered_count += 1
            if offense_key is not None and fr.liable_party is not None:
                ordered_candidates.append(
                    {
                        "rec": rec,
                        "offense_key": offense_key,
                        "match_key": (
                            offense_key,
                            fr.unit,
                            fr.liable_party,
                            tuple(sorted(set(fr.qualifiers))),
                        ),
                    }
                )

    grouped_candidates: dict[tuple, list[dict]] = {}
    for cand in ordered_candidates:
        grouped_candidates.setdefault(cand["match_key"], []).append(cand)

    compatible_pairs = 0
    incompatible_pairs = 0
    for group in grouped_candidates.values():
        if len(group) < 2:
            continue
        for i in range(len(group)):
            for j in range(i + 1, len(group)):
                r1 = group[i]["rec"]
                r2 = group[j]["rec"]
                clause_id1 = (r1["urn"], r1["artigo"], r1["paragrafo"], r1["inciso"], r1["clause_start"])
                clause_id2 = (r2["urn"], r2["artigo"], r2["paragrafo"], r2["inciso"], r2["clause_start"])
                if clause_id1 == clause_id2:
                    continue
                lo1, hi1 = r1["min_value"], r1["max_value"]
                lo2, hi2 = r2["min_value"], r2["max_value"]
                compatible = max(lo1, lo2) <= min(hi1, hi2)
                pair_rec = {
                    "urn1": r1["urn"],
                    "norma1": r1["norma"],
                    "artigo1": r1["artigo"],
                    "paragrafo1": r1["paragrafo"],
                    "inciso1": r1["inciso"],
                    "lo1": lo1,
                    "hi1": hi1,
                    "range_start1": r1["range_start"],
                    "range_end1": r1["range_end"],
                    "start_line1": r1["start_line"],
                    "end_line1": r1["end_line"],
                    "urn2": r2["urn"],
                    "norma2": r2["norma"],
                    "artigo2": r2["artigo"],
                    "paragrafo2": r2["paragrafo"],
                    "inciso2": r2["inciso"],
                    "lo2": lo2,
                    "hi2": hi2,
                    "range_start2": r2["range_start"],
                    "range_end2": r2["range_end"],
                    "start_line2": r2["start_line"],
                    "end_line2": r2["end_line"],
                    "unit": r1["unit"],
                    "offense_key": r1["offense_key"],
                    "liable_party": r1["liable_party"],
                    "qualifiers": r1["qualifiers"],
                    "compatible": compatible,
                }
                fine_audit_pairs.append(pair_rec)
                if compatible:
                    compatible_pairs += 1
                else:
                    incompatible_pairs += 1
                    aid, thm = next_id("multa_inc")
                    achados.append(
                        Achado(
                            id=aid,
                            categoria="multa_faixas_incompativeis",
                            grau="provavel",
                            urn_origem=r1["urn"],
                            norma_origem=r1["norma"],
                            url_origem=r1["url"],
                            urn_alvo=r2["urn"],
                            norma_alvo=r2["norma"],
                            url_alvo=r2["url"],
                            artigo=r1["artigo"],
                            paragrafo=r1["paragrafo"],
                            detalhe=(
                                f"Faixas de multa incompatíveis ({r1['unit']}, {r1['liable_party']}): "
                                f"{r1['norma']} ({decode_artigo(r1['artigo'])}) fixa "
                                f"{_fmt_fine(lo1, r1['unit'])} a {_fmt_fine(hi1, r1['unit'])}, "
                                f"enquanto {r2['norma']} ({decode_artigo(r2['artigo'])}) fixa "
                                f"{_fmt_fine(lo2, r2['unit'])} a {_fmt_fine(hi2, r2['unit'])}"
                            ),
                            trecho=f"{r1['snippet']} || {r2['snippet']}",
                            teorema=thm,
                            payload={
                                "lo1": lo1,
                                "hi1": hi1,
                                "lo2": lo2,
                                "hi2": hi2,
                                "unit": r1["unit"],
                                "offense_key": r1["offense_key"],
                                "liable_party": r1["liable_party"],
                                "qualifiers": r1["qualifiers"],
                                "range1": {
                                    "urn": r1["urn"],
                                    "artigo": r1["artigo"],
                                    "paragrafo": r1["paragrafo"],
                                    "inciso": r1["inciso"],
                                    "clause_start": r1["clause_start"],
                                    "clause_end": r1["clause_end"],
                                    "range_start": r1["range_start"],
                                    "range_end": r1["range_end"],
                                    "start_line": r1["start_line"],
                                    "end_line": r1["end_line"],
                                },
                                "range2": {
                                    "urn": r2["urn"],
                                    "artigo": r2["artigo"],
                                    "paragrafo": r2["paragrafo"],
                                    "inciso": r2["inciso"],
                                    "clause_start": r2["clause_start"],
                                    "clause_end": r2["clause_end"],
                                    "range_start": r2["range_start"],
                                    "range_end": r2["range_end"],
                                    "start_line": r2["start_line"],
                                    "end_line": r2["end_line"],
                                },
                            },
                        )
                    )

    by_cat: dict[str, int] = {}
    for a in achados:
        by_cat[a.categoria] = by_cat.get(a.categoria, 0) + 1

    revogadas_map: dict[str, str] = {}
    for target_urn, revokers in revogada_norma.items():
        target_meta = by_urn.get(target_urn)
        if not target_meta:
            continue
        labels: list[str] = []
        for rv in revokers:
            if rv == "cabecalho_oficial":
                labels.append("Cabeçalho oficial")
            elif rv in by_urn:
                rm = by_urn[rv]
                labels.append(f"{rm.tipo_sigla} {rm.numero}/{rm.ano}")
        revogadas_map[str(target_meta.source_id)] = ", ".join(dict.fromkeys(labels)) or "Revogada"

    fine_audit = {
        "total_ranges": len(fine_audit_ranges),
        "ordered_ranges": ordered_count,
        "inverted_ranges": inverted_count,
        "checked_pairs": len(fine_audit_pairs),
        "compatible_pairs": compatible_pairs,
        "incompatible_pairs": incompatible_pairs,
        "ranges": fine_audit_ranges,
        "pairs": fine_audit_pairs,
    }

    summary = {
        "normas_no_catalogo": len(catalog),
        "normas_com_texto": len(parsed_by_urn),
        "normas_revogadas_detectadas": len(revogada_norma),
        "total_achados": len(achados),
        "por_categoria": by_cat,
        "revogadas": revogadas_map,
        "faixas_multa": fine_audit,
    }
    if quorum_summary is not None:
        summary["quorum"] = quorum_summary
    return achados, summary


def write_results(
    achados: list[Achado],
    summary: dict,
    out_dir: Path,
    quorum_report: dict | None = None,
) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "achados.json").write_text(
        json.dumps([asdict(a) for a in achados], ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    summary_compact = dict(summary)
    fine_audit = summary.get("faixas_multa")
    if isinstance(fine_audit, dict):
        (out_dir / "faixas_multa.json").write_text(
            json.dumps(fine_audit, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        summary_compact["faixas_multa"] = {
            k: v for k, v in fine_audit.items() if k not in ("ranges", "pairs")
        }
    (out_dir / "resumo.json").write_text(
        json.dumps(summary_compact, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    if quorum_report is not None:
        write_quorum_report(quorum_report, out_dir)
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
        "evidencia",
    ]
    with (out_dir / "achados.csv").open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=csv_fields)
        writer.writeheader()
        for a in achados:
            row = asdict(a)
            writer.writerow({k: row[k] for k in csv_fields})
