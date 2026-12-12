"""Parser pass for unlawful delegation to executive Decreto (CF/88 art. 150, I / art. 5º, II)."""

from __future__ import annotations

import re
from typing import TYPE_CHECKING

from scripts.desig import encode_artigo, encode_inciso, encode_paragrafo
from scripts.text_utils import has_token_seq as _has_token_seq

if TYPE_CHECKING:
    from scripts.parse_norma import (
        ParsedArtigoOccurrence,
        ParsedDelegacaoDecreto,
        ParsedFineRange,
    )

_MAX_CODEPOINTS_DELEGACAO = 1024
_DELEGACAO_ASCII_MAP = str.maketrans(
    "ÁÀÂÃÄáàâãäÇçÉÈÊËéèêëÍÌÎÏíìîïÓÒÔÕÖóòôõöÚÙÛÜúùûü²",
    "aaaaaaaaaacceeeeeeeeiiiiiiiioooooooooouuuuuuuu2",
)
_RE_DECRETO_WORD = re.compile(r"\bdecreto\b", re.IGNORECASE)
_RE_CLAUSE_HEAD = re.compile(
    r"^(?:Art[\.,]?\s*\d|§|\$\s*\d|Par[áa]grafo\s+[úu]nico|[IVXLCDM]+\s*[-–—])",
    re.IGNORECASE,
)
_RE_ABBREV_DOT = re.compile(r"(?:Art|Par|Inc|n|nr|nº|n°|fls|p)\.$", re.IGNORECASE)

_DELEGACAO_INDICE_SINGLE = frozenset(
    {
        "inpc",
        "ipca",
        "igpm",
        "igp",
        "ufm",
        "ufir",
        "vr",
        "vrm",
        "ufesp",
        "selic",
        "tr",
        "ipc",
    }
)
_DELEGACAO_INDICE_SEQS = (
    ("correcao", "monetaria"),
    ("atualizacao", "monetaria"),
    ("indice", "oficial"),
    ("indices", "oficiais"),
    ("variacao", "inflacionaria"),
    ("variacao", "monetaria"),
    ("reajuste", "monetario"),
    ("valor", "de", "referencia"),
)
_DELEGACAO_FAIXA_WORDS = frozenset(
    {"minimo", "maximo", "piso", "teto", "faixa", "limites"}
)
_DELEGACAO_MULTA_VERBS = frozenset(
    {
        "fixado",
        "fixados",
        "fixada",
        "fixadas",
        "fixacao",
        "fixar",
        "definido",
        "definidos",
        "definida",
        "definidas",
        "definir",
        "estabelecido",
        "estabelecidos",
        "estabelecida",
        "estabelecidas",
        "estabelecer",
        "arbitrado",
        "arbitrados",
    }
)
_DELEGACAO_REDUCAO_WORDS = frozenset({"reducao", "reducoes", "desconto", "descontos"})
_DELEGACAO_REDUCAO_VERBS = frozenset(
    {
        "estabelecer",
        "conceder",
        "fixar",
        "definir",
        "instituir",
        "outorgar",
        "autorizado",
        "autorizada",
        "podera",
    }
)
_DELEGACAO_TRIBUTO_WORDS = frozenset(
    {
        "issqn",
        "iss",
        "iptu",
        "itbi",
        "taxa",
        "taxas",
        "tributo",
        "tributos",
        "imposto",
        "impostos",
    }
)
_DELEGACAO_ORCAMENTO_WORDS = frozenset(
    {"dotacao", "dotacoes", "orcamentaria", "orcamentarias", "empenho", "empenhos"}
)
_DELEGACAO_ATUALIZACAO_WORDS = frozenset(
    {
        "atualizacao",
        "atualizar",
        "atualizara",
        "atualizados",
        "atualizadas",
        "reajuste",
        "reajustar",
        "revisao",
        "revisar",
    }
)
_DELEGACAO_NUM_MARKERS = frozenset({"n", "no", "nr", "ng", "numero"})

_DELEGACAO_PROHIBITION_WORDS = frozenset(
    {
        "vedado",
        "vedada",
        "vedados",
        "vedadas",
        "proibido",
        "proibida",
        "proibidos",
        "proibidas",
        "defeso",
        "defesa",
    }
)
_DELEGACAO_NEGATED_VERBS = frozenset(
    {
        "podera",
        "poderao",
        "pode",
        "podem",
        "sera",
        "serao",
        "fica",
        "ficam",
        "cabe",
        "cabera",
        "autorizado",
        "autorizada",
        "permitido",
        "permitida",
        "admitido",
        "admitida",
        "fixar",
        "definir",
        "estabelecer",
        "conceder",
        "atualizar",
        "reajustar",
        "fara",
    }
)
_RE_REF_ARTIGO_DELEG = re.compile(
    r"\bart(?:igo)?s?\.?\s*(\d{1,4})(?:\s*[º°o])?(?:\s*-\s*([A-Za-z]))?\b",
    re.IGNORECASE,
)
_RE_ARTIGO_ANTERIOR_DELEG = re.compile(
    r"\bartigo\s+(?:anterior|precedente)\b",
    re.IGNORECASE,
)

_RE_CLAUSE_PAR_HEAD = re.compile(
    r"^\s*(?:Par[áa]grafo\s+[úu]nico|§\s*(\d{1,3})\s*(?:[º°o])?(?:\s*-\s*([A-Za-z]))?)\b",
    re.IGNORECASE,
)
_RE_CLAUSE_INC_HEAD = re.compile(
    r"^\s*([IVXLCDM]{1,8})(?:\s*-\s*([A-Za-z]))?\s*[-–—.)]\s+",
)
_RE_REF_PAR_DELEG = re.compile(
    r"(?:\bpar[áa]grafo\s+[úu]nico\b|(?:§|\bpar[áa]grafo)\s*(\d{1,3})(?:\s*[º°o])?(?:\s*-\s*([A-Za-z]))?)",
    re.IGNORECASE,
)
_RE_REF_INC_DELEG = re.compile(
    r"\binc(?:iso|\.)\s*([IVXLCDM]{1,8})(?:\s*-\s*([A-Za-z]))?\b",
    re.IGNORECASE,
)
_RE_CLAUSE_LEADING_HEAD = re.compile(
    r"^\s*(?:"
    r"Art\.?\s*\d{1,4}\s*[º°o]?(?:\s*-\s*[A-Za-z])?\.?\s+"
    r"|Par[áa]grafo\s+[úu]nico\.?\s+"
    r"|§\s*\d{1,3}\s*[º°o]?(?:\s*-\s*[A-Za-z])?\.?\s+"
    r"|[IVXLCDM]{1,8}(?:\s*-\s*[A-Za-z])?\s*[-–—.)]\s+"
    r")",
    re.IGNORECASE,
)


def _tokenize_delegacao(s: str) -> list[str]:
    folded = s.translate(_DELEGACAO_ASCII_MAP).lower()
    tokens: list[str] = []
    cur: list[str] = []
    for ch in folded:
        if ("a" <= ch <= "z") or ("0" <= ch <= "9"):
            cur.append(ch)
        elif cur:
            tokens.append("".join(cur))
            cur = []
    if cur:
        tokens.append("".join(cur))
    return tokens


def _has_delegation_decreto(toks: list[str]) -> bool:
    for i, t in enumerate(toks):
        if t != "decreto":
            continue
        if i + 1 < len(toks):
            nxt = toks[i + 1]
            if nxt in _DELEGACAO_NUM_MARKERS or nxt.isdigit():
                continue
        return True
    return False


def _has_inflation_index(toks: list[str]) -> bool:
    if any(t in _DELEGACAO_INDICE_SINGLE for t in toks):
        return True
    return any(_has_token_seq(toks, seq) for seq in _DELEGACAO_INDICE_SEQS)


def _skip_number_tokens(toks: list[str], idx: int) -> int | None:
    n = len(toks)
    if idx >= n or not toks[idx].isdigit():
        return None
    while idx < n and toks[idx].isdigit():
        idx += 1
    return idx


def _has_fine_range_tokens(toks: list[str]) -> bool:
    if any(t in _DELEGACAO_FAIXA_WORDS for t in toks):
        return True
    n = len(toks)
    for i, t in enumerate(toks):
        if t not in ("de", "entre"):
            continue
        j = i + 1
        if j < n and toks[j] in ("r", "rs"):
            j += 1
        j_after_n1 = _skip_number_tokens(toks, j)
        if j_after_n1 is None or j_after_n1 >= n:
            continue
        conn = toks[j_after_n1]
        if t == "de" and conn not in ("a", "ate"):
            continue
        if t == "entre" and conn != "e":
            continue
        k = j_after_n1 + 1
        if k < n and toks[k] in ("r", "rs"):
            k += 1
        if _skip_number_tokens(toks, k) is not None:
            return True
    return False


def _has_prohibition_delegacao(toks: list[str]) -> bool:
    n = len(toks)
    for i, t in enumerate(toks):
        if t in _DELEGACAO_PROHIBITION_WORDS:
            return True
        if t == "nao" and i + 1 < n:
            nxt = toks[i + 1]
            if nxt in _DELEGACAO_NEGATED_VERBS:
                return True
            if (
                nxt in ("e", "se")
                and i + 2 < n
                and toks[i + 2] in _DELEGACAO_NEGATED_VERBS
            ):
                return True
    return False


def decode_delegation_clause_strict(quote: str) -> tuple[str, str, bool] | None:
    """Strict Python mirror of Lean `BrLaw.Evidencia.decodificarClausulaDelegacao`.

    Returns `(materia, instrumento, possui_limite_inflacao_ou_faixa_legal)` or `None`.
    """
    if not quote or len(quote) > _MAX_CODEPOINTS_DELEGACAO:
        return None
    if quote[0] in " \t\n\r\u00a0" or quote[-1] in " \t\n\r\u00a0":
        return None
    toks = _tokenize_delegacao(quote)
    if not _has_delegation_decreto(toks) or _has_prohibition_delegacao(toks):
        return None
    tok_set = set(toks)
    tem_multa = bool(tok_set & {"multa", "multas"})
    tem_valor = bool(tok_set & {"valor", "valores"})
    tem_verbo_fix = bool(tok_set & _DELEGACAO_MULTA_VERBS)
    tem_reducao = bool(tok_set & _DELEGACAO_REDUCAO_WORDS)
    tem_verbo_red = bool(tok_set & _DELEGACAO_REDUCAO_VERBS)
    tem_tributo = bool(tok_set & _DELEGACAO_TRIBUTO_WORDS)
    tem_orcamento = bool(tok_set & _DELEGACAO_ORCAMENTO_WORDS)
    tem_atualizacao = bool(tok_set & _DELEGACAO_ATUALIZACAO_WORDS)
    tem_tabela_iptu = (
        _has_token_seq(toks, ("tabela", "de", "valores"))
        or (
            "valores" in tok_set
            and (
                bool(tok_set & {"m2", "iptu", "venal", "venais"})
                or _has_token_seq(toks, ("planta", "generica"))
            )
        )
        or ("valor" in tok_set and bool(tok_set & {"venal", "venais"}))
    )
    if tem_multa and tem_valor and tem_verbo_fix:
        return (
            "fixacaoMultaSemFaixa",
            "decreto",
            _has_inflation_index(toks) or _has_fine_range_tokens(toks),
        )
    if tem_reducao and tem_verbo_red and tem_tributo and not tem_orcamento:
        return ("reducaoTributaria", "decreto", False)
    if tem_atualizacao and tem_tabela_iptu and "descritivo" not in tok_set:
        return ("atualizacaoTabelaIptuSemIndice", "decreto", _has_inflation_index(toks))
    return None


def _delegation_clause_bounds(
    text: str, match_start: int, match_end: int, floor_start: int
) -> tuple[int, int]:
    """Find the enclosing sentence/clause boundaries around a `decreto` occurrence."""
    low = max(floor_start, match_start - 450)
    start = low
    i = match_start - 1
    while i >= low:
        ch = text[i]
        if ch == "\n":
            line_start = i + 1
            stripped = text[line_start : min(len(text), line_start + 40)].lstrip(
                " \t\u00a0"
            )
            if _RE_CLAUSE_HEAD.match(stripped):
                start = line_start
                break
            j = i - 1
            while j >= low and text[j] in " \t\r\u00a0":
                j -= 1
            if j >= low and text[j] == "\n":
                start = line_start
                break
        elif ch in ".;":
            if ch == ";" or not _RE_ABBREV_DOT.search(text[max(low, i - 10) : i + 1]):
                if i + 1 < len(text) and text[i + 1] in " \t\n\r\u00a0":
                    start = i + 1
                    break
        i -= 1

    high = min(len(text), match_end + 450)
    end = high
    k = match_end
    while k < high:
        ch = text[k]
        if ch == "\n":
            line_start = k + 1
            stripped = text[line_start : min(len(text), line_start + 40)].lstrip(
                " \t\u00a0"
            )
            if _RE_CLAUSE_HEAD.match(stripped):
                end = k
                break
            j = line_start
            while j < high and text[j] in " \t\r\u00a0":
                j += 1
            if j < high and text[j] == "\n":
                end = k
                break
        elif ch in ".;":
            if ch == ";":
                end = k + 1
                break
            is_digit_dot = (
                k > 0
                and k + 1 < len(text)
                and text[k - 1].isdigit()
                and text[k + 1].isdigit()
            )
            if not is_digit_dot and not _RE_ABBREV_DOT.search(
                text[max(start, k - 10) : k + 1]
            ):
                end = k + 1
                break
        k += 1

    while start < end and text[start] in " \t\n\r\u00a0":
        start += 1
    while end > start and text[end - 1] in " \t\n\r\u00a0":
        end -= 1
    return start, end


def _clause_subdivision(
    articles_text: str,
    art_start: int,
    c_start: int,
) -> tuple[int, int]:
    """Return `(paragrafo_desig, inciso_desig)` active at `c_start` within its article."""
    par_desig = 0
    inc_desig = 0
    slice_end = min(len(articles_text), c_start + 40)
    pos = art_start
    for line in articles_text[art_start:slice_end].splitlines(keepends=True):
        if pos > c_start:
            break
        pm = _RE_CLAUSE_PAR_HEAD.match(line)
        if pm:
            if pm.group(1) is None:
                par_desig = encode_paragrafo(unico=True)
            else:
                par_desig = encode_paragrafo(int(pm.group(1)), pm.group(2))
            inc_desig = 0
        else:
            im = _RE_CLAUSE_INC_HEAD.match(line)
            if im:
                enc = encode_inciso(im.group(1).upper(), im.group(2))
                if enc is not None:
                    inc_desig = enc
        pos += len(line)
    return par_desig, inc_desig


def _extract_cross_article_refs(
    quote: str,
    art_desig: int,
    artigo_ocorrencias: list[ParsedArtigoOccurrence],
) -> tuple[list[tuple[int, int, int]], list[tuple[int, int]]]:
    """Extract `(artigo, paragrafo, inciso)` tuples for cross-article references in `quote`
    and the `(start, end)` spans of subdivision tokens bound to those cross-article references.
    """
    refs: list[tuple[int, int, int]] = []
    consumed_spans: list[tuple[int, int]] = []
    head_m = _RE_CLAUSE_LEADING_HEAD.match(quote)
    body_start = head_m.end() if head_m else 0

    def _parse_subdiv(
        window: str, base_offset: int
    ) -> tuple[int, int, list[tuple[int, int]]]:
        par = 0
        inc = 0
        spans: list[tuple[int, int]] = []
        pm_list = list(_RE_REF_PAR_DELEG.finditer(window))
        if pm_list:
            pm = pm_list[-1]
            par = (
                encode_paragrafo(unico=True)
                if pm.group(1) is None
                else encode_paragrafo(int(pm.group(1)), pm.group(2))
            )
            spans.append((base_offset + pm.start(), base_offset + pm.end()))
        im_list = list(_RE_REF_INC_DELEG.finditer(window))
        if im_list:
            im = im_list[-1]
            enc = encode_inciso(im.group(1).upper(), im.group(2))
            if enc is not None:
                inc = enc
                spans.append((base_offset + im.start(), base_offset + im.end()))
        return par, inc, spans

    def _subdiv_for_match(m_start: int, m_end: int) -> tuple[int, int]:
        pre_start = max(body_start, m_start - 48)
        pre_window = quote[pre_start:m_start]
        par, inc, spans = _parse_subdiv(pre_window, pre_start)
        if par == 0 and inc == 0:
            post_window = quote[m_end : min(len(quote), m_end + 40)]
            post_head = re.split(
                r"[.;:]|\b(?:ser[áa]|ser[ãa]o|ter[áa]|ter[ãa]o|fica|poder[áa]|dever[áa]|desta|deste)\b",
                post_window,
                maxsplit=1,
                flags=re.IGNORECASE,
            )[0]
            par, inc, spans = _parse_subdiv(post_head, m_end)
        consumed_spans.extend(spans)
        return par, inc

    for m in _RE_REF_ARTIGO_DELEG.finditer(quote):
        if m.start() == 0:
            continue
        ref_desig = encode_artigo(int(m.group(1)), m.group(2))
        if ref_desig and ref_desig != art_desig:
            par, inc = _subdiv_for_match(m.start(), m.end())
            refs.append((ref_desig, par, inc))

    for m in _RE_ARTIGO_ANTERIOR_DELEG.finditer(quote):
        if not art_desig:
            continue
        prev_desig = 0
        for occ in artigo_ocorrencias:
            if occ.desig == art_desig:
                break
            prev_desig = occ.desig
        if prev_desig:
            par, inc = _subdiv_for_match(m.start(), m.end())
            refs.append((prev_desig, par, inc))

    return refs, consumed_spans


def _has_linked_fine_range(
    quote: str,
    art_desig: int,
    clause_paragrafo: int,
    clause_inciso: int,
    faixas_multa: list[ParsedFineRange],
    artigo_ocorrencias: list[ParsedArtigoOccurrence],
) -> bool:
    active_ranges = [fr for fr in faixas_multa if not fr.revogado]
    if not active_ranges:
        return False

    cross_refs, consumed_spans = _extract_cross_article_refs(
        quote, art_desig, artigo_ocorrencias
    )
    head_m = _RE_CLAUSE_LEADING_HEAD.match(quote)
    body_start = head_m.end() if head_m else 0

    def _is_consumed(s: int, e: int) -> bool:
        return any(cs < e and s < ce for cs, ce in consumed_spans)

    ref_pars: set[int] = set()
    for pm in _RE_REF_PAR_DELEG.finditer(quote, body_start):
        if _is_consumed(pm.start(), pm.end()):
            continue
        if pm.group(1) is None:
            ref_pars.add(encode_paragrafo(unico=True))
        else:
            ref_pars.add(encode_paragrafo(int(pm.group(1)), pm.group(2)))
    ref_incs: set[int] = set()
    for im in _RE_REF_INC_DELEG.finditer(quote, body_start):
        if _is_consumed(im.start(), im.end()):
            continue
        enc = encode_inciso(im.group(1).upper(), im.group(2))
        if enc is not None:
            ref_incs.add(enc)

    if art_desig:
        for fr in active_ranges:
            if fr.artigo != art_desig:
                continue
            if fr.paragrafo == 0 and fr.inciso == 0:
                return True
            if fr.inciso != 0:
                if (
                    clause_inciso == fr.inciso and clause_paragrafo == fr.paragrafo
                ) or fr.inciso in ref_incs:
                    return True
            elif fr.paragrafo != 0:
                if clause_paragrafo == fr.paragrafo or fr.paragrafo in ref_pars:
                    return True

    for ref_art, ref_par, ref_inc in cross_refs:
        for fr in active_ranges:
            if fr.artigo != ref_art:
                continue
            if fr.paragrafo == 0 and fr.inciso == 0:
                return True
            if fr.inciso == 0:
                if ref_par != 0 and fr.paragrafo == ref_par:
                    return True
            else:
                if ref_inc != 0 and fr.inciso == ref_inc and fr.paragrafo == ref_par:
                    return True
    return False


def _extract_delegacoes_decreto(
    *,
    full_text: str,
    articles_text: str,
    line_starts: list[int],
    artigo_ocorrencias: list[ParsedArtigoOccurrence],
    faixas_multa: list[ParsedFineRange],
) -> list[ParsedDelegacaoDecreto]:
    from scripts.parse_norma import (
        RE_CLAUSE_INACTIVE,
        ParsedDelegacaoDecreto,
        _make_span,
        _snippet,
    )

    floor_start = (
        artigo_ocorrencias[0].span.inicio
        if artigo_ocorrencias and artigo_ocorrencias[0].span
        else 0
    )
    results: list[ParsedDelegacaoDecreto] = []
    seen_spans: list[tuple[int, int]] = []
    for m in _RE_DECRETO_WORD.finditer(articles_text, floor_start):
        c_start, c_end = _delegation_clause_bounds(
            articles_text, m.start(), m.end(), floor_start
        )
        if c_start >= c_end or (c_end - c_start) > _MAX_CODEPOINTS_DELEGACAO:
            continue
        if any(s <= m.start() < e for s, e in seen_spans):
            continue
        quote = full_text[c_start:c_end]
        if RE_CLAUSE_INACTIVE.search(quote):
            continue
        decoded = decode_delegation_clause_strict(quote)
        if decoded is None:
            continue
        materia, instrumento, possui_limite = decoded
        if instrumento != "decreto" or possui_limite:
            continue
        art_desig = 0
        art_start = floor_start
        for occ in artigo_ocorrencias:
            if occ.span and occ.span.inicio <= c_start:
                art_desig = occ.desig
                art_start = occ.span.inicio
            else:
                break
        clause_paragrafo, clause_inciso = _clause_subdivision(
            articles_text, art_start, c_start
        )
        if materia == "fixacaoMultaSemFaixa" and _has_linked_fine_range(
            quote,
            art_desig,
            clause_paragrafo,
            clause_inciso,
            faixas_multa,
            artigo_ocorrencias,
        ):
            continue
        seen_spans.append((c_start, c_end))
        results.append(
            ParsedDelegacaoDecreto(
                materia=materia,
                artigo=art_desig,
                paragrafo=clause_paragrafo,
                snippet=_snippet(articles_text, c_start, c_end),
                span=_make_span(full_text, line_starts, c_start, c_end),
            )
        )
    return results
