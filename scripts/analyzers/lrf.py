"""LRF art. 21 electoral-period personnel-expense detector."""

from __future__ import annotations

import re
from dataclasses import dataclass

from scripts.analyze import (
    LC173_EFFECTIVE_DATE,
    LRF_EFFECTIVE_DATE,
    STRICT_MONTHS_PT,
    Achado,
    catalog_field_evidence,
    decode_brl_value_strict,
    decode_sanction_date_strict,
    decode_written_date_dia_strict,
    is_sanction_formula_strict,
    text_span_evidence,
    violates_lrf_art21,
)
from scripts.parse_norma import ParsedNorma, TextSpan
from scripts.sources.sapl import NormaMeta
from scripts.text_utils import is_valid_ymd, normalize_ascii

_SANCTION_FORMULA_RE = re.compile(
    r"\b(?:sanciono\s+e\s+promulgo\s+a|sanciona\s+e\s+promulga\s+a|sanciono(?:\s+a)?|promulgo(?:\s+a)?)\s+seguinte\s+lei\b",
    re.IGNORECASE,
)
_BRL_VALUE_RE = re.compile(r"R\$\s*\d{1,3}(?:\.\d{3})*,\d{2}")
_WRITTEN_DATE_RE = re.compile(
    r"\b\d{1,2}\s*[º°]?\s+de\s+(?:janeiro|fevereiro|mar[çc]o|abril|maio|junho|julho|agosto|setembro|outubro|novembro|dezembro)\s+de\s+\d{4}\b",
    re.IGNORECASE,
)
_SIGNATURE_DATE_RE = re.compile(
    r"\bem\s+(\d{1,2})\s*[º°]?\s+de\s+([A-Za-zÀ-ÿ]+)\s+de\s+([0-9A-Za-z]{4})\b",
    re.IGNORECASE,
)
_SUBSIDY_LAW_RE = re.compile(r"\bsubs[íi]dios?\b", re.IGNORECASE)
_SUBSIDY_FIX_RE = re.compile(
    r"\b(?:fixa(?:do)?|define|estabelece|disp[õo]e\s+sobre\s+(?:a\s+fixa[çc][ãa]o\s+d)?os?\s+subs[íi]dios?)\b",
    re.IGNORECASE,
)
_EFFECT_CUE_RE = re.compile(
    r"(?:efeitos?(?:\s+financeiros)?|vigor(?:\s+a\s+partir)?|a\s+partir\s+de|a\s+contar\s+de|quadri[êe]nio|legislatura)",
    re.IGNORECASE,
)
_ROLE_PRIORITY: tuple[str, ...] = (
    "prefeito",
    "vereador",
    "secretario",
    "vice_prefeito",
)
_ROLE_LABELS: dict[str, str] = {
    "prefeito": "Prefeito",
    "vice_prefeito": "Vice-Prefeito",
    "secretario": "Secretários Municipais / PGM",
    "vereador": "Vereadores",
}
_ROLE_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    (
        "vice_prefeito",
        re.compile(r"\bvice[- ]prefeito(?:\s+municipal)?\b", re.IGNORECASE),
    ),
    (
        "prefeito",
        re.compile(r"(?<!vice-)(?<!vice )\bprefeito(?:\s+municipal)?\b", re.IGNORECASE),
    ),
    (
        "secretario",
        re.compile(
            r"\b(?:secret[áa]rios?\s+municipa(?:l|is)|procurador[- ]geral(?:\s+do\s+munic[íi]pio)?)\b",
            re.IGNORECASE,
        ),
    ),
    ("vereador", re.compile(r"\bvereador(?:es)?\b", re.IGNORECASE)),
)
_PRESIDENTE_CAMARA_RE = re.compile(
    r"\bpresidente\s+da\s+c[âa]mara\b|\bvereador\s+presidente\b|\bexerc[íi]cio\s+da\s+presid[êe]ncia\b",
    re.IGNORECASE,
)


@dataclass(frozen=True)
class _SubsidyRoleEntry:
    role: str
    valor: int
    span: TextSpan


@dataclass(frozen=True)
class _SubsidyLawFacts:
    meta: NormaMeta
    parsed: ParsedNorma
    data_sancao: int
    sanction_span: TextSpan
    data_eficacia: int
    eficacia_span: TextSpan | None
    roles: dict[str, _SubsidyRoleEntry]


def _signature_date_matches_catalog(text: str, data_sancao: int) -> bool:
    """Reject norms whose internal signature date cleanly contradicts SAPL `/data`."""
    s_ano, s_mes, s_dia = (
        data_sancao // 10000,
        (data_sancao // 100) % 100,
        data_sancao % 100,
    )
    tail_start = max(0, len(text) - 1200)
    matches = list(_SIGNATURE_DATE_RE.finditer(text, tail_start))
    if not matches:
        return True
    m = matches[-1]
    dia = int(m.group(1))
    mes = STRICT_MONTHS_PT.get(normalize_ascii(m.group(2)))
    raw_year = m.group(3)
    if mes is None:
        return True
    if raw_year.isascii() and raw_year.isdigit():
        ano = int(raw_year)
        if is_valid_ymd(ano, mes, dia):
            return (ano * 10000 + mes * 100 + dia) == data_sancao
        return True
    # OCR-glitched 4-character year (e.g. `Q020` for `2020`): require exact day/month and >=3/4 year chars.
    target_year = f"{s_ano:04d}"
    matched_chars = sum(
        1 for a, b in zip(raw_year, target_year, strict=False) if a == b
    )
    return dia == s_dia and mes == s_mes and matched_chars >= 3


def _infer_subsidy_role(context_before: str) -> str | None:
    """Identify the closest political-agent role immediately preceding a BRL value."""
    best_role: str | None = None
    best_pos = -1
    for role, pat in _ROLE_PATTERNS:
        for m in pat.finditer(context_before):
            if m.end() > best_pos:
                best_pos = m.end()
                best_role = role
    if best_role == "vereador":
        for pm in _PRESIDENTE_CAMARA_RE.finditer(context_before):
            if pm.end() >= best_pos:
                return None
    return best_role


def _extract_subsidy_law_facts(
    meta: NormaMeta,
    parsed: ParsedNorma,
) -> _SubsidyLawFacts | None:
    """Extract strictly verified subsidy facts from a sanctioned LO/LC norm."""
    if meta.tipo_sigla not in ("LO", "LC"):
        return None
    text = parsed._source_text
    if not text or not parsed.source_sha256:
        return None
    if not meta.data:
        return None
    data_ev = catalog_field_evidence(meta, "data", "data_norma")
    data_sancao = decode_sanction_date_strict(data_ev.trecho_exato)
    if data_sancao is None:
        return None

    sanction_match = _SANCTION_FORMULA_RE.search(text)
    if sanction_match is None:
        return None
    sanction_span = parsed.slice_span(sanction_match.start(), sanction_match.end())
    if sanction_span is None or not is_sanction_formula_strict(
        sanction_span.trecho_exato
    ):
        return None

    if not _signature_date_matches_catalog(text, data_sancao):
        return None

    head = f"{meta.ementa}\n{text[:1500]}"
    if not (_SUBSIDY_LAW_RE.search(head) and _SUBSIDY_FIX_RE.search(head)):
        return None

    body_start = sanction_match.end()
    roles: dict[str, _SubsidyRoleEntry] = {}
    for m in _BRL_VALUE_RE.finditer(text, body_start):
        val_span = parsed.slice_span(m.start(), m.end())
        if val_span is None:
            continue
        val = decode_brl_value_strict(val_span.trecho_exato)
        if val is None or val <= 0:
            continue
        ctx_start = max(body_start, m.start() - 260)
        ctx = text[ctx_start : m.start()]
        role = _infer_subsidy_role(ctx)
        if role is None:
            # Fallback to ementa when Art. 1º fixes a single role's subsidy without repeating the noun.
            role = _infer_subsidy_role(meta.ementa or "")
        if role is not None and role not in roles:
            roles[role] = _SubsidyRoleEntry(role=role, valor=val, span=val_span)

    if not roles:
        return None

    data_eficacia = 0
    eficacia_span: TextSpan | None = None
    best_eff_priority = -1
    for dm in _WRITTEN_DATE_RE.finditer(text, body_start):
        d_span = parsed.slice_span(dm.start(), dm.end())
        if d_span is None:
            continue
        d_int = decode_written_date_dia_strict(d_span.trecho_exato)
        if d_int is None or d_int < data_sancao:
            continue
        window = text[max(body_start, dm.start() - 160) : min(len(text), dm.end() + 80)]
        if not _EFFECT_CUE_RE.search(window):
            continue
        priority = (
            2
            if re.search(
                r"efeitos?|a\s+partir\s+de|a\s+contar\s+de", window, re.IGNORECASE
            )
            else 1
        )
        if priority > best_eff_priority or (
            priority == best_eff_priority and d_int > data_eficacia
        ):
            best_eff_priority = priority
            data_eficacia = d_int
            eficacia_span = d_span

    return _SubsidyLawFacts(
        meta=meta,
        parsed=parsed,
        data_sancao=data_sancao,
        sanction_span=sanction_span,
        data_eficacia=data_eficacia,
        eficacia_span=eficacia_span,
        roles=roles,
    )


def _format_brl(centavos: int) -> str:
    reais, cents = divmod(centavos, 100)
    return f"R$ {reais:,}".replace(",", ".") + f",{cents:02d}"


def _format_dia(d: int) -> str:
    return f"{d % 100:02d}/{(d // 100) % 100:02d}/{d // 10000:04d}"


def analyze_despesa_pessoal_periodo_eleitoral_lrf(
    catalog: list[NormaMeta],
    parsed_by_urn: dict[str, ParsedNorma],
) -> list[Achado]:
    """Detect electoral-period / post-mandate personnel-expense increases violating LRF art. 21, II–IV."""
    extracted: list[_SubsidyLawFacts] = []
    for meta in catalog:
        parsed = parsed_by_urn.get(meta.urn)
        if parsed is None:
            continue
        facts = _extract_subsidy_law_facts(meta, parsed)
        if facts is not None:
            extracted.append(facts)

    extracted.sort(
        key=lambda f: (f.data_sancao, f.meta.ano, f.meta.numero, f.meta.source_id)
    )
    latest_by_role: dict[str, tuple[_SubsidyLawFacts, _SubsidyRoleEntry]] = {}
    findings: list[Achado] = []

    for cur in extracted:
        matched_violations: list[
            tuple[
                str, _SubsidyRoleEntry, _SubsidyLawFacts, _SubsidyRoleEntry, bool, bool
            ]
        ] = []
        if cur.data_sancao >= LRF_EFFECTIVE_DATE:
            for role in _ROLE_PRIORITY:
                cur_entry = cur.roles.get(role)
                prev_pair = latest_by_role.get(role)
                if cur_entry is None or prev_pair is None:
                    continue
                prev_law, prev_entry = prev_pair
                if (
                    prev_law.meta.urn == cur.meta.urn
                    or prev_law.data_sancao >= cur.data_sancao
                ):
                    continue
                viola_ii, viola_iii_iv = violates_lrf_art21(
                    cur.data_sancao,
                    cur.data_eficacia,
                    prev_entry.valor,
                    cur_entry.valor,
                )
                if viola_ii or viola_iii_iv:
                    matched_violations.append(
                        (role, cur_entry, prev_law, prev_entry, viola_ii, viola_iii_iv)
                    )

        if matched_violations:
            role, cur_entry, prev_law, prev_entry, viola_ii, viola_iii_iv = (
                matched_violations[0]
            )
            data_ev = catalog_field_evidence(cur.meta, "data", "data_norma")
            prev_data_ev = catalog_field_evidence(
                prev_law.meta, "data", "data_norma_anterior"
            )
            if data_ev is not None and prev_data_ev is not None:
                regime = (
                    "pos_lc173"
                    if cur.data_sancao >= LC173_EFFECTIVE_DATE
                    else "pre_lc173"
                )
                if viola_ii and viola_iii_iv:
                    fundamento = "LRF art. 21, II, III e IV (redação LC 173/2020)"
                elif viola_iii_iv:
                    fundamento = "LRF art. 21, III e IV (redação LC 173/2020)"
                elif regime == "pos_lc173":
                    fundamento = "LRF art. 21, II (redação LC 173/2020)"
                else:
                    fundamento = "LRF art. 21, II (redação original da LC 101/2000)"

                prev_label = f"{prev_law.meta.tipo_sigla} {prev_law.meta.numero}/{prev_law.meta.ano}"
                role_label = _ROLE_LABELS.get(role, role)
                eficacia_txt = (
                    f", com efeitos a partir de {_format_dia(cur.data_eficacia)}"
                    if cur.eficacia_span is not None
                    else ""
                )
                extra_roles = [
                    f"{_ROLE_LABELS.get(r, r)} ({_format_brl(pe.valor)} -> {_format_brl(ce.valor)})"
                    for r, ce, _, pe, _, _ in matched_violations[1:]
                ]
                extra_txt = (
                    f" Também eleva {', '.join(extra_roles)}." if extra_roles else ""
                )
                detalhe = (
                    f"{cur.meta.tipo_sigla} {cur.meta.numero}/{cur.meta.ano} "
                    f"(sancionada em {_format_dia(cur.data_sancao)}{eficacia_txt}) eleva o subsídio de "
                    f"{role_label} de {_format_brl(prev_entry.valor)} ({prev_label}, "
                    f"{_format_dia(prev_law.data_sancao)}) para {_format_brl(cur_entry.valor)}, "
                    f"em potencial afronta ao {fundamento}.{extra_txt}"
                )
                evidencias = [
                    text_span_evidence(
                        cur.meta, cur.parsed, cur.sanction_span, "formula_sancao"
                    ),
                    data_ev,
                    text_span_evidence(
                        cur.meta, cur.parsed, cur_entry.span, "valor_novo"
                    ),
                    text_span_evidence(
                        prev_law.meta,
                        prev_law.parsed,
                        prev_entry.span,
                        "valor_anterior",
                    ),
                    prev_data_ev,
                ]
                if cur.eficacia_span is not None:
                    evidencias.append(
                        text_span_evidence(
                            cur.meta, cur.parsed, cur.eficacia_span, "data_eficacia"
                        )
                    )
                findings.append(
                    Achado(
                        prefixo="lrf",
                        categoria="despesa_pessoal_periodo_eleitoral_lrf",
                        grau="certo",
                        urn_origem=cur.meta.urn,
                        norma_origem=f"{cur.meta.tipo_sigla} {cur.meta.numero}/{cur.meta.ano}",
                        url_origem=cur.meta.url_norma,
                        urn_alvo=prev_law.meta.urn,
                        norma_alvo=prev_label,
                        url_alvo=prev_law.meta.url_norma,
                        artigo=1,
                        paragrafo=0,
                        detalhe=detalhe,
                        trecho=cur_entry.span.trecho_exato,
                        payload={
                            "cargo": role,
                            "data_sancao": cur.data_sancao,
                            "data_eficacia": cur.data_eficacia,
                            "valor_anterior": prev_entry.valor,
                            "valor_novo": cur_entry.valor,
                            "norma_anterior_urn": prev_law.meta.urn,
                            "norma_anterior_label": prev_label,
                            "data_norma_anterior": prev_law.data_sancao,
                            "viola_inciso_ii": viola_ii,
                            "viola_incisos_iii_iv": viola_iii_iv,
                            "regime": regime,
                        },
                        evidencias=evidencias,
                        extracao="verificada_no_kernel",
                    )
                )

        for role, entry in cur.roles.items():
            latest_by_role[role] = (cur, entry)

    return findings
