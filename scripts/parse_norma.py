"""Parse Brazilian legislative text (LC 95/1998) into structured facts."""

from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass, field

from scripts.desig import encode_artigo, encode_paragrafo
from scripts.number_words import parse_brl_words, parse_percent_words

MONTHS_PT = {
    "janeiro": 1,
    "fevereiro": 2,
    "marco": 3,
    "abril": 4,
    "maio": 5,
    "junho": 6,
    "julho": 7,
    "agosto": 8,
    "setembro": 9,
    "outubro": 10,
    "novembro": 11,
    "dezembro": 12,
}

# Article heading at line start: "Art. 1º", "Art. 14-A.", "Artigo 10.", or OCR "Art. 11 O." / "Art. 24,"
# Suffix letters must be attached without spaces ("14-A"), never "18 - O Conselho".
RE_ARTIGO_HEAD = re.compile(
    r"(?m)^\s*Art(?:igo)?\.?\s*(\d{1,4})(?:\s+O(?=\.))?(?:\s*[º°o])?(?:-([A-Z])(?![A-Za-zÀ-ÖØ-öø-ÿ]))?[\.,\s\-–—]"
)

# Inline citation starting a table/page header line, e.g. "Art. 2º, Par. 1º, Alínea I da Lei 4.320/64"
RE_ARTIGO_REF_LINE = re.compile(
    r"^\s*Art(?:igo)?\.?\s*\d+[º°o]?\s*,\s*(?:Par\.?|§|inciso|al[íi]nea)(?=\s|\d|$)",
    re.IGNORECASE,
)
# Enacting / closing formulas; appearing 2+ times indicates a double-scanned or dual-copy PDF
RE_ENACTING_FORMULA = re.compile(
    r"\b(?:sanciono|promulg[ao])\s+as?\s+seguintes?\s+(?:projeto\s+de\s+)?(?:l[ei][it]|emendas?|resolu)\b",
    re.IGNORECASE,
)
RE_VIGOR_CLAUSE = re.compile(r"\besta\s+lei\s+entra(?:r[áa])?\s+em\s+vigor\b", re.IGNORECASE)
# Marker introducing quoted amended text of another law
RE_SEGUINTE_REDACAO = re.compile(r"seguinte\s+reda[çc][ãa]o\s*:", re.IGNORECASE)
RE_PLURAL_REDACAO = re.compile(
    r"(?:\bpassam\s+a\s+vigorar|\bartigos\s+\d+[^:]{0,120})[^:]{0,120}seguinte\s+reda[çc][ãa]o\s*:",
    re.IGNORECASE,
)
# Signature block marking the end of the law's enacting articles (before attached Estatutos/Protocolos)
RE_SIGNATURE_END = re.compile(
    r"(?im)^\s*['\".,;:|\-`]*\s*(?:Gabinete\s+do\s+Prefeito|Pa[çc]o\s+Municipal|Sala\s+das\s+Sess[õo]es)\b"
)

# Header marker in consolidated PDFs (e.g. Leis.org exports stored in SAPL)
RE_SELF_REVOGADA = re.compile(
    r"\(\s*Revogad[oa]\s+pela\s+(?:Lei\s+Complementar|Lei\s+Municipal|Lei\s+Ordin[áa]ria|Lei)\b",
    re.IGNORECASE,
)

RE_CONSOLIDATED_HISTORY = re.compile(
    r"Leis\.org\s*-|Download:\s*Anexo\s*-|"
    r"\(\s*(?:Reda[çc][ãa]o\s+(?:dada|acrescida)\s+pela|Vide\b|Par[áa]grafo\s+[Úú]nico\s+transformado|"
    r"(?:Revogad|Alterad|Acrescid|Inclu[íi]d)[oa]s?\s+pel[oa]s?\s+(?:Lei|Emenda))\b",
    re.IGNORECASE,
)

# Paragraph heading at line start: "§ 1º", "§ 2º-A", "Parágrafo único."
RE_PARAGRAFO_HEAD = re.compile(
    r"(?im)^\s*(?:(Par[áa]grafo\s+[úu]nico)|§\s*(\d{1,3})(?:\s*[º°o])?(?:\s*-\s*([A-Z]))?)\b"
)

# Explicit inline repeal marker on an article or paragraph
RE_REVOGADO_INLINE = re.compile(r"\(\s*(?:revogad[oa]|vetad[oa]|suprimid[oa])\b", re.IGNORECASE)

# Explicit norm-level repeal clause:
# "Fica revogada a Lei Complementar nº 12/2001"
# "Fica revogada, na íntegra, a Lei Municipal nº 5.471/2023"
# "revogadas as disposições em contrário, especialmente a Lei Complementar nº 10 de 23 de julho de 1996"
RE_REVOGA_NORMA = re.compile(
    r"\b(?:ficam?\s+revogad[ao]s?|revogam?-se|revogando-se|revoga|"
    r"(?:revogadas?|revogando(?:-se)?)\s+as\s+disposi[çc][õo]es\s+em\s+contr[áa]rio\s*,?\s*(?:em\s+especial|especialmente))\s*"
    r"(?:,?\s*(?:na\s+[íi]ntegra|integralmente|em\s+seu\s+inteiro\s+teor|em\s+sua\s+totalidade|totalmente)\s*,?\s*)?"
    r"(?:a\s+|o\s+)?(Lei\s+Complementar|Lei\s+Municipal|Lei\s+Ordin[áa]ria|Lei)\s+"
    r"(?:n[º°o\.]*\s*)?(\d{1,5}(?:\.\d{3})?)"
    r"(?:\s*/\s*(\d{2,4})|\s*,?\s*de\s+\d{1,2}\s+de\s+[a-zçáéíóúâêôãõ]+\s+de\s+(\d{4}))",
    re.IGNORECASE,
)

# Explicit article-level repeal clause:
# "Fica revogado o art. 5º da Lei nº 1.234/2010" / "revogando-se o art. 114, da Lei Complementar nº 141, de ..."
RE_REVOGA_ARTIGO = re.compile(
    r"\b(?:ficam?\s+revogad[ao]s?|revogam?-se|revogando-se|revoga)\s+"
    r"(?:o\s+|a\s+)?art(?:igo)?\.?\s*(\d{1,4})(?:\s*[º°o])?(?:\s*-\s*([A-Z]))?\s*,?\s+"
    r"da\s+(Lei\s+Complementar|Lei\s+Municipal|Lei\s+Ordin[áa]ria|Lei)\s+"
    r"(?:n[º°o\.]*\s*)?(\d{1,5}(?:\.\d{3})?)"
    r"(?:\s*/\s*(\d{2,4})|\s*,?\s*de\s+\d{1,2}\s+de\s+[a-zçáéíóúâêôãõ]+\s+de\s+(\d{4}))",
    re.IGNORECASE,
)

# Cross-reference to another municipal law (optionally citing an article and paragraph):
# "art. 12 da Lei Complementar nº 15/2002" or "Lei Municipal nº 4.351/2011"
RE_REMISSAO = re.compile(
    r"(?:(?:§\s*(\d{1,3})(?:\s*[º°o])?(?:\s*-\s*([A-Z]))?|(par[áa]grafo\s+[úu]nico))\s*,?\s*d[oa]\s+)?"
    r"(?:art(?:igo)?\.?\s*(\d{1,4})(?:\s*[º°o])?(?:\s*-\s*([A-Z]))?\s*,?\s*"
    r"(?:(?:§\s*(\d{1,3})(?:\s*[º°o])?(?:\s*-\s*([A-Z]))?|(par[áa]grafo\s+[úu]nico))\s*,?\s*)?"
    r"d[oa]\s+)?"
    r"(Lei\s+Complementar|Lei\s+Municipal|Lei\s+Ordin[áa]ria|Lei)\s+"
    r"(?:n[º°o\.]*\s*)?(\d{1,5}(?:\.\d{3})?)"
    r"(?:\s*/\s*(\d{2,4})|\s*,?\s*de\s+\d{1,2}\s+de\s+[a-zçáéíóúâêôãõ]+\s+de\s+(\d{4}))",
    re.IGNORECASE,
)

# Explicit active amendment clause targeting a Lei Complementar (for hierarchy checking)
RE_ALTERA_NORMA = re.compile(
    r"\b(?:altera(?:m)?|d[áa]\s+nova\s+reda[çc][ãa]o|acrescenta(?:m)?|modifica(?:m)?)\b"
    r"(?![^.;\n]{0,120}?\bpel[oa]\s+Lei\s+Complementar)[^.;\n]{0,120}?"
    r"\b(Lei\s+Complementar)\s+(?:n[º°o\.]*\s*)?(\d{1,5}(?:\.\d{3})?)"
    r"(?:\s*/\s*(\d{2,4})|\s*,?\s*de\s+\d{1,2}\s+de\s+[a-zçáéíóúâêôãõ]+\s+de\s+(\d{4}))",
    re.IGNORECASE,
)

# Generic repeal clause prohibited after LC 107/2001 (2001-04-27)
RE_REVOGACAO_GENERICA = re.compile(
    r"\brevog(?:am-se|adas?)\s+as\s+disposi[çc][õo]es\s+em\s+contr[áa]rio\b"
    r"(?!\s*,?\s*(?:em\s+especial|especialmente|notadamente|a\s+lei))",
    re.IGNORECASE,
)

# Budget credit opening (Lei 4.320/1964, art. 43)
RE_CREDITO_HEAD = re.compile(
    r"cr[ée]dito\s+adicional\s+(?:suplementar|especial)[^.;\n]{0,120}?"
    r"R\$\s*(\d{1,3}(?:\.\d{3})*,\d{2})",
    re.IGNORECASE,
)
RE_DOTACAO_LEAF = re.compile(
    r"(?m)^[ \t\f]*([34]\.\d\.\d{2}\.(?:[1-9]\d|\d[1-9])(?:\.\d{2,4})?)\b[^\n]*$"
)
RE_BRL_VAL = re.compile(r"R\$\s*(\d{1,3}(?:\.\d{3})*,\d{2})")
RE_TOTAL_LINE = re.compile(
    r"(?im)^\s*T\s*O\s*T\s*A\s*L\b[^\n]*R\$\s*(\d{1,3}(?:\.\d{3})*,\d{2})"
)

# Standalone BRL or percentage amount immediately followed by one flat parenthetical
# (horizontal whitespace and at most one soft newline between amount and '(')
RE_BRL_PARENS = re.compile(
    r"(?<![A-Za-zÀ-ÖØ-öø-ÿ\d\-+–—])"
    r"R\$[ \t]*((?:\d{1,3}(?:\.\d{3})+|\d+)(?:,\d{2})?)"
    r"[ \t]*(?:\r?\n[ \t]*)?\(([^()]{1,240})\)"
)
RE_PCT_PARENS = re.compile(
    r"(?<![A-Za-zÀ-ÖØ-öø-ÿ\d.,\-+–—/$%])"
    r"((?:\d{1,3}(?:\.\d{3})+|\d+)(?:,\d{1,2})?)[ \t]*%"
    r"[ \t]*(?:\r?\n[ \t]*)?\(([^()]{1,240})\)"
)
RE_SIGNED_PREFIX = re.compile(r"(?:^|[\s(])[-+–—][ \t]*$")
RE_RANGE_PREFIX = re.compile(r"\d(?:[.,]\d+)?[ \t]+(?:a|at[ée])[ \t]+$", re.IGNORECASE)
RE_BLANK_LINE = re.compile(r"\r?\n[ \t]*\r?\n")

# Written Portuguese dates: "31 de abril de 2022"
RE_DATA_PT = re.compile(
    r"\b(at[ée]\s+(?:o\s+dia\s+)?)?(\d{1,2})(?:\s*[º°])?\s+de\s+([A-Za-zçÇáéíóúâêôãõ]+)\s+de\s+(\d{4})\b",
    re.IGNORECASE,
)

# Forward-looking deadline verbs (excludes retroactive cutoffs like "vigente até" or "existentes até")
RE_PRAZO_VERB = re.compile(
    r"\b(?:no\s+prazo|prazo\s+(?:m[áa]ximo|limite|final)|entreg[ua]e?|apresentar|protocolar|"
    r"requerer|recolher|enviar|encaminhar|prestar\s+contas|vencer[áa])\s+(?:at[ée]|em)\s+(?:o\s+dia\s+)?$",
    re.IGNORECASE,
)

# Whitespace-bounded alphabetic tokens (avoids OCR-split words like "fun¢do do" or "ESTA.DO DO")
RE_WORD = re.compile(r"(?<!\S)[A-Za-zÀ-ÖØ-öø-ÿ]+(?!\S)")
# Short words (>=3 chars) worth flagging when repeated adjacently in prose.
# 2-letter prepositions are excluded because OCR word splits overwhelm genuine typos.
REPEAT_CANDIDATES = {
    "que", "com", "por", "dos", "das", "nos", "nas", "aos",
    "uma", "uns", "sem", "sob", "mas", "nem", "não", "nao", "seu", "sua",
}


def _strip_accents(s: str) -> str:
    return unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode("ascii").lower()


def _norm_tipo(label: str) -> str:
    low = _strip_accents(label)
    if "complementar" in low:
        return "LC"
    return "LO"


def _norm_num(num: str) -> str:
    return num.replace(".", "").lstrip("0") or "0"


def _norm_year(y1: str | None, y2: str | None) -> int | None:
    raw = y1 or y2
    if not raw:
        return None
    val = int(raw)
    if val < 100:
        return 1900 + val if val >= 50 else 2000 + val
    return val


def _brl_to_centavos(val: str) -> int:
    if "," in val:
        reais_s, cents_s = val.split(",", 1)
        return int(reais_s.replace(".", "")) * 100 + int(cents_s)
    return int(val.replace(".", "")) * 100


def _pct_to_centesimos(val: str) -> int:
    if "," in val:
        whole_s, frac_s = val.split(",", 1)
        frac = int(frac_s) * 10 if len(frac_s) == 1 else int(frac_s)
        return int(whole_s.replace(".", "")) * 100 + frac
    return int(val.replace(".", "")) * 100


def _snippet(text: str, start: int, end: int, radius: int = 80) -> str:
    lo = max(0, start - radius)
    hi = min(len(text), end + radius)
    return " ".join(text[lo:hi].split())


@dataclass
class ParsedArtigo:
    desig: int
    revogado: bool = False
    paragrafos: list[int] = field(default_factory=list)
    paragrafos_revogados: list[int] = field(default_factory=list)


@dataclass
class ParsedRemissao:
    target_tipo: str
    target_numero: str
    target_ano: int
    artigo: int  # 0 = whole norm
    paragrafo: int  # 0 = none
    snippet: str
    is_repeal_clause: bool = False


@dataclass
class ParsedRevogacao:
    target_tipo: str
    target_numero: str
    target_ano: int
    artigo: int  # 0 = whole norm
    snippet: str


@dataclass
class ParsedData:
    dia: int
    mes: int
    ano: int
    is_prazo: bool
    snippet: str


@dataclass
class ParsedRepeticao:
    palavra: str
    snippet: str


@dataclass
class ParsedAlteracao:
    target_tipo: str
    target_numero: str
    target_ano: int
    snippet: str


@dataclass
class ParsedCredito:
    declarado: int  # centavos
    parcelas: list[int]  # centavos
    snippet: str


@dataclass
class ParsedNumeralPair:
    unidade: str  # "centavos" | "centesimos_percentuais"
    numerico: int
    por_extenso: int
    par_original: str
    snippet: str


@dataclass
class ParsedNorma:
    artigos: list[ParsedArtigo] = field(default_factory=list)
    artigos_ordem: list[int] = field(default_factory=list)
    remissoes: list[ParsedRemissao] = field(default_factory=list)
    revogacoes: list[ParsedRevogacao] = field(default_factory=list)
    alteracoes: list[ParsedAlteracao] = field(default_factory=list)
    creditos_orcamentarios: list[ParsedCredito] = field(default_factory=list)
    numerais: list[ParsedNumeralPair] = field(default_factory=list)
    clausula_revogacao_generica: str | None = None
    datas: list[ParsedData] = field(default_factory=list)
    repeticoes: list[ParsedRepeticao] = field(default_factory=list)
    anexos_opacos: bool = False
    self_revogada: bool = False
    has_consolidated_history: bool = False
    has_duplicate_scan: bool = False
    has_closing_clause: bool = False


def parse_norma_text(text: str) -> ParsedNorma:
    """Parse a law's extracted text into structured articles, references, repeals, and text facts."""
    parsed = ParsedNorma()
    # Trim text at an uppercase ANEXO heading (avoid mid-sentence lowercase wraps like "anexo I da presente lei")
    anexo_match = re.search(r"(?m)^\s*ANEXO(?:\s+[IVXLCDM\d]+|\s*[-–—:]|\s*$)", text)
    parsed.anexos_opacos = bool(anexo_match)
    body_text = text[: anexo_match.start()] if anexo_match else text

    # Check header (first 800 chars) for explicit consolidated repeal notice
    parsed.self_revogada = bool(RE_SELF_REVOGADA.search(body_text[:800]))
    parsed.has_consolidated_history = bool(RE_CONSOLIDATED_HISTORY.search(text))
    tail_norm = _strip_accents(body_text[-1500:])
    parsed.has_closing_clause = any(k in tail_norm for k in ("vigor", "publica", "revog"))

    # 1. Articles and paragraphs (stop at signature block so attached Estatutos/Protocolos are not merged)
    sig_match = RE_SIGNATURE_END.search(body_text)
    articles_text = body_text[: sig_match.start()] if sig_match else body_text
    parsed.has_duplicate_scan = (
        len(RE_ENACTING_FORMULA.findall(articles_text)) >= 2
        or len(RE_VIGOR_CLAUSE.findall(articles_text)) >= 2
        or len(re.findall(r"seguinte\s+LEI\s*:", articles_text)) >= 2
    )
    matches = list(RE_ARTIGO_HEAD.finditer(articles_text))
    seen_artigos: dict[int, ParsedArtigo] = {}
    in_plural_amend = False
    for idx, m in enumerate(matches):
        # Skip if preceded by an opening quote on the same line (amended text block)
        line_start = articles_text.rfind("\n", 0, m.start()) + 1
        line_end = articles_text.find("\n", m.start())
        full_line = articles_text[line_start : (line_end if line_end != -1 else len(articles_text))]
        if RE_ARTIGO_REF_LINE.match(full_line):
            continue
        prefix = articles_text[line_start : m.start()]
        if '"' in prefix or "“" in prefix:
            continue
        # Skip mid-sentence line wraps (previous non-empty line ends with preposition/article)
        # and unquoted amended articles immediately following "seguinte redação:"
        prev_line = articles_text[max(0, line_start - 40) : line_start].rstrip()
        if re.search(r"\b(?:do|da|no|na|ao|pelo|pela|o|a|e|,)\s*$", prev_line, re.IGNORECASE):
            continue
        if RE_SEGUINTE_REDACAO.search(articles_text[max(0, line_start - 60) : line_start]):
            continue
        end = matches[idx + 1].start() if idx + 1 < len(matches) else len(articles_text)
        body = articles_text[m.start() : end]
        if in_plural_amend:
            if RE_VIGOR_CLAUSE.search(body[:160]) or RE_SEGUINTE_REDACAO.search(body):
                in_plural_amend = False
            else:
                continue
        if RE_PLURAL_REDACAO.search(body):
            in_plural_amend = True

        raw_match = m.group(0)
        num = int(m.group(1))
        if re.search(r"\d+\s+O\.", raw_match):
            num = num * 10
        suf = m.group(2)
        desig = encode_artigo(num, suf)
        parsed.artigos_ordem.append(desig)
        head_window = body[:180]
        revogado = bool(RE_REVOGADO_INLINE.search(head_window))

        art = seen_artigos.get(desig)
        if art is None:
            art = ParsedArtigo(desig=desig, revogado=revogado)
            seen_artigos[desig] = art
            parsed.artigos.append(art)

        # Truncate before "seguinte redação:" so paragraphs of quoted amended articles are not attributed here
        red_m = RE_SEGUINTE_REDACAO.search(body)
        own_body = body[: red_m.start()] if red_m else body
        for pm in RE_PARAGRAFO_HEAD.finditer(own_body):
            p_line_start = own_body.rfind("\n", 0, pm.start()) + 1
            p_prefix = own_body[p_line_start : pm.start()]
            if '"' in p_prefix or "“" in p_prefix:
                continue
            p_prev_line = own_body[max(0, p_line_start - 40) : p_line_start].rstrip()
            if re.search(r"\b(?:do|da|no|na|ao|pelo|pela|o|a|e|,)\s*$", p_prev_line, re.IGNORECASE):
                continue
            if pm.group(1):
                p_after = own_body[pm.end() : pm.end() + 16].lstrip()
                if re.match(r"^(?:d[oa]s?|dest[ea]s?)\b", p_after, re.IGNORECASE):
                    continue
                pdesig = encode_paragrafo(unico=True)
            else:
                pdesig = encode_paragrafo(int(pm.group(2)), pm.group(3))
            if pdesig not in art.paragrafos:
                art.paragrafos.append(pdesig)
            p_win = own_body[pm.start() : pm.start() + 140]
            if RE_REVOGADO_INLINE.search(p_win) and pdesig not in art.paragrafos_revogados:
                art.paragrafos_revogados.append(pdesig)

    # 2. Explicit repeals (article-level first, then norm-level)
    repeal_spans: list[tuple[int, int]] = []
    for m in RE_REVOGA_ARTIGO.finditer(body_text):
        ano = _norm_year(m.group(5), m.group(6))
        if ano is None:
            continue
        repeal_spans.append((m.start(), m.end()))
        parsed.revogacoes.append(
            ParsedRevogacao(
                target_tipo=_norm_tipo(m.group(3)),
                target_numero=_norm_num(m.group(4)),
                target_ano=ano,
                artigo=encode_artigo(int(m.group(1)), m.group(2)),
                snippet=_snippet(body_text, m.start(), m.end()),
            )
        )

    for m in RE_REVOGA_NORMA.finditer(body_text):
        if any(s <= m.start() < e for s, e in repeal_spans):
            continue
        ano = _norm_year(m.group(3), m.group(4))
        if ano is None:
            continue
        repeal_spans.append((m.start(), m.end()))
        parsed.revogacoes.append(
            ParsedRevogacao(
                target_tipo=_norm_tipo(m.group(1)),
                target_numero=_norm_num(m.group(2)),
                target_ano=ano,
                artigo=0,
                snippet=_snippet(body_text, m.start(), m.end()),
            )
        )

    # 3. Cross-references (enacting articles only: skip title/preamble, vetoes without Art., and attached annexes)
    rem_iter = RE_REMISSAO.finditer(articles_text, matches[0].start()) if matches else ()
    for m in rem_iter:
        pre = articles_text[max(0, m.start() - 35) : m.start()].lower()
        post = articles_text[m.end() : min(len(articles_text), m.end() + 25)].lower()
        if "federal" in pre or "estadual" in pre or "federal" in post or "estadual" in post:
            continue
        if re.search(
            r"\(\s*(?:reda[çc][ãa]o\s+dada|acrescid[oa]|inclu[íi]d[oa]|alterad[oa]|vide)\b",
            pre,
        ):
            continue
        ano = _norm_year(m.group(11), m.group(12))
        if ano is None:
            continue

        art_desig = encode_artigo(int(m.group(4)), m.group(5)) if m.group(4) else 0
        par_desig = 0
        if m.group(3) or m.group(8):
            par_desig = encode_paragrafo(unico=True)
        elif m.group(1):
            par_desig = encode_paragrafo(int(m.group(1)), m.group(2))
        elif m.group(6):
            par_desig = encode_paragrafo(int(m.group(6)), m.group(7))

        clause_start = max(0, m.start() - 400)
        last_art = list(RE_ARTIGO_HEAD.finditer(articles_text[clause_start : m.start()]))
        if last_art:
            clause_start += last_art[-1].start()
        clause_end = min(len(articles_text), m.end() + 100)
        next_art = RE_ARTIGO_HEAD.search(articles_text[m.end() : clause_end])
        if next_art:
            clause_end = m.end() + next_art.start()
        clause_ctx = articles_text[clause_start:clause_end].lower()
        is_repeal = (
            any(s <= m.start() < e or s < m.end() <= e for s, e in repeal_spans)
            or bool(re.search(r"\b[rfk]evo[gcçq][a-zçãõ\-]{1,}", clause_ctx))
            or bool(re.search(r"disposi[çc][õo]es\s+em\s+contr[áa]rio", clause_ctx))
        )
        parsed.remissoes.append(
            ParsedRemissao(
                target_tipo=_norm_tipo(m.group(9)),
                target_numero=_norm_num(m.group(10)),
                target_ano=ano,
                artigo=art_desig,
                paragrafo=par_desig,
                snippet=_snippet(articles_text, m.start(), m.end()),
                is_repeal_clause=is_repeal,
            )
        )

    # 4. Written Portuguese dates (in body text)
    for m in RE_DATA_PT.finditer(body_text):
        mes_key = _strip_accents(m.group(3))
        mes = MONTHS_PT.get(mes_key)
        if mes is None:
            continue
        dia = int(m.group(2))
        ano = int(m.group(4))
        if 1 <= dia <= 31 and 1800 <= ano <= 2100:
            ctx_before = body_text[max(0, m.start() - 45) : m.start()]
            is_prazo = bool(m.group(1) and RE_PRAZO_VERB.search(ctx_before + (m.group(1) or "")))
            parsed.datas.append(
                ParsedData(
                    dia=dia,
                    mes=mes,
                    ano=ano,
                    is_prazo=is_prazo,
                    snippet=_snippet(body_text, m.start(), m.end()),
                )
            )

    # 5. Adjacent repeated words (in enacting articles only, excluding preamble, hyphenated wraps, and OCR tables)
    prose_text = articles_text[matches[0].start() :] if matches else ""
    words = [(m.group(0), m.start(), m.end()) for m in RE_WORD.finditer(prose_text)]
    for i in range(len(words) - 1):
        w1, s1, e1 = words[i]
        w2, s2, e2 = words[i + 1]
        between = prose_text[e1:s2]
        if between != " ":
            continue
        # Skip uppercase headers/tables, title-case columns, or OCR "Do do"
        if w1.isupper() or w2.isupper() or w1[0].isupper() or w2[0].isupper():
            continue
        # Skip hyphenated line wraps ("Esta-\ndo do Paraná")
        before_w1 = prose_text[max(0, s1 - 6) : s1]
        if re.search(r"-\s*$", before_w1):
            continue
        # Skip OCR table/garbage/header lines and doubled-syllable separator artifacts ("erre erre", "nana nana")
        line_lo = prose_text.rfind("\n", 0, s1) + 1
        line_hi = prose_text.find("\n", e2)
        line_txt = prose_text[line_lo : (line_hi if line_hi != -1 else len(prose_text))]
        win_txt = prose_text[max(0, s1 - 120) : min(len(prose_text), e2 + 120)]
        if "|" in win_txt or any(ch in line_txt for ch in ("=", "[", "]", "...")):
            continue
        if any(tok in line_txt for tok in ("R$", "Cr$", "Cz$", "NCz$", "SOMA", "TOTAL", "DATA:", "ESTADO DO PARANÁ", "PREFEITURA")):
            continue
        if any(len(tok) > 24 for tok in line_txt.split()) or re.search(r"([a-z]{2,4})\1{2,}", line_txt.lower()):
            continue
        l1, l2 = w1.lower(), w2.lower()
        if len(set(l1)) <= 2:
            continue
        if l1 == l2 and (len(l1) >= 4 or l1 in REPEAT_CANDIDATES):
            parsed.repeticoes.append(
                ParsedRepeticao(palavra=l1, snippet=_snippet(prose_text, s1, e2))
            )

    # 6. Explicit amendment clauses targeting Lei Complementar
    for m in RE_ALTERA_NORMA.finditer(body_text):
        pre = body_text[max(0, m.start() - 25) : m.start()].lower()
        post = body_text[m.end() : min(len(body_text), m.end() + 25)].lower()
        if "federal" in pre or "estadual" in pre or "federal" in post or "estadual" in post:
            continue
        ano = _norm_year(m.group(3), m.group(4))
        if ano is None:
            continue
        parsed.alteracoes.append(
            ParsedAlteracao(
                target_tipo=_norm_tipo(m.group(1)),
                target_numero=_norm_num(m.group(2)),
                target_ano=ano,
                snippet=_snippet(body_text, m.start(), m.end()),
            )
        )

    # 7. Generic repeal clause ("revogam-se as disposições em contrário")
    gm = RE_REVOGACAO_GENERICA.search(body_text[-1500:])
    if gm:
        base_off = max(0, len(body_text) - 1500)
        parsed.clausula_revogacao_generica = _snippet(body_text, base_off + gm.start(), base_off + gm.end())

    # 8. Budget credit arithmetic (Lei 4.320/1964, art. 43): leaf dotações vs declared total
    for cm in RE_CREDITO_HEAD.finditer(body_text):
        declarado = _brl_to_centavos(cm.group(1))
        if declarado <= 0:
            continue
        # Restrict block to next article heading (or 6000 chars)
        next_art = RE_ARTIGO_HEAD.search(body_text, cm.end())
        block_end = min(next_art.start() if next_art else len(body_text), cm.end() + 6000)
        block = body_text[cm.end() : block_end]
        # Require a matching TOTAL line so we know the full table was extracted cleanly
        tm = RE_TOTAL_LINE.search(block)
        if not tm or _brl_to_centavos(tm.group(1)) != declarado:
            continue
        table = block[: tm.start()]
        leaves = list(RE_DOTACAO_LEAF.finditer(table))
        if len(leaves) < 2:
            continue
        parcelas: list[int] = []
        clean_block = True
        for lm in leaves:
            vals = RE_BRL_VAL.findall(lm.group(0))
            if len(vals) != 1:
                clean_block = False
                break
            parcelas.append(_brl_to_centavos(vals[0]))
        if clean_block and len(parcelas) >= 2:
            parsed.creditos_orcamentarios.append(
                ParsedCredito(
                    declarado=declarado,
                    parcelas=parcelas,
                    snippet=_snippet(body_text, cm.start(), cm.end()),
                )
            )

    # 9. Written-out numerals beside numeric BRL or percentage values (preamble + enacting articles)
    found_numerais: list[tuple[int, ParsedNumeralPair]] = []
    for m in RE_BRL_PARENS.finditer(articles_text):
        prefix = articles_text[max(0, m.start() - 32) : m.start()]
        if RE_SIGNED_PREFIX.search(prefix):
            continue
        inner = m.group(2)
        if RE_BLANK_LINE.search(inner):
            continue
        extenso = parse_brl_words(inner)
        if extenso is None:
            continue
        found_numerais.append(
            (
                m.start(),
                ParsedNumeralPair(
                    unidade="centavos",
                    numerico=_brl_to_centavos(m.group(1)),
                    por_extenso=extenso,
                    par_original=" ".join(m.group(0).split()),
                    snippet=_snippet(articles_text, m.start(), m.end()),
                ),
            )
        )

    for m in RE_PCT_PARENS.finditer(articles_text):
        prefix = articles_text[max(0, m.start() - 32) : m.start()]
        if RE_SIGNED_PREFIX.search(prefix) or RE_RANGE_PREFIX.search(prefix):
            continue
        inner = m.group(2)
        if RE_BLANK_LINE.search(inner):
            continue
        extenso = parse_percent_words(inner)
        if extenso is None:
            continue
        found_numerais.append(
            (
                m.start(),
                ParsedNumeralPair(
                    unidade="centesimos_percentuais",
                    numerico=_pct_to_centesimos(m.group(1)),
                    por_extenso=extenso,
                    par_original=" ".join(m.group(0).split()),
                    snippet=_snippet(articles_text, m.start(), m.end()),
                ),
            )
        )

    found_numerais.sort(key=lambda pair: pair[0])
    parsed.numerais = [pair for _, pair in found_numerais]

    return parsed
