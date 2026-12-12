"""Parse Brazilian legislative text (LC 95/1998) into structured facts."""

from __future__ import annotations

from bisect import bisect_right
import hashlib
import re
import unicodedata
from dataclasses import dataclass, field
from datetime import date

from scripts.desig import (
    encode_alinea,
    encode_artigo,
    encode_inciso,
    encode_paragrafo,
    is_canonical_roman,
)
from scripts.extract_text import RE_BAD_ART_HEAD, has_ocr_noise
from scripts.number_words import parse_currency_words, parse_percent_words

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
    r"(?m)^\s*(Art(?:igo)?\.?)\s*(\d{1,4})(?:(\s+O)(?=\.))?(?:\s*([º°])|([oO])(?![A-Za-zÀ-ÖØ-öø-ÿ]))?(?:-([A-Z])(?![A-Za-zÀ-ÖØ-öø-ÿ]))?([\.,\s\-–—])"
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
RE_SELF_REVOGADA_FULL = re.compile(
    r"\(\s*Revogad[oa]\s+pela\s+"
    r"(Lei\s+Complementar|Lei\s+Municipal|Lei\s+Ordin[áa]ria|Lei)\s+"
    r"(?:n[º°o\.]*\s*)?(\d{1,5}(?:\.\d{3})?)"
    r"(?:\s*/\s*(\d{2,4})|\s*,?\s*de\s+\d{1,2}\s+de\s+[a-zçáéíóúâêôãõ]+\s+de\s+(\d{4}))"
    r"[^()\n]{0,80}\)",
    re.IGNORECASE,
)
RE_CLOSING_CLAUSE = re.compile(
    r"(?:entra(?:r[áa])?\s+em\s+vigor|"
    r"revog(?:am-se|adas?)\s+as\s+disposi[çc][õo]es\s+em\s+contr[áa]rio|"
    r"data\s+de\s+sua\s+publica[çc][ãa]o)",
    re.IGNORECASE,
)

RE_CONSOLIDATED_HISTORY = re.compile(
    r"Leis\.org\s*-|Download:\s*Anexo\s*-|"
    r"\(\s*(?:Reda[çc][ãa]o\s+(?:dada|acrescida)\s+pela|Vide\b|Par[áa]grafo\s+[Úú]nico\s+transformado|"
    r"(?:Revogad|Alterad|Acrescid|Inclu[íi]d)[oa]s?\s+pel[oa]s?\s+(?:Lei|Emenda))\b",
    re.IGNORECASE,
)

# Paragraph heading at line start: "§ 1º", "§ 2º-A", "§ 1º - A", "Parágrafo único."
RE_PARAGRAFO_HEAD = re.compile(
    r"(?im)^\s*(?:(Par[áa]grafo\s+[úu]nico)|§\s*(\d{1,3})(?:\s*[º°o])?(?:[ \t]*-[ \t]*([A-Z])(?![A-Za-zÀ-ÖØ-öø-ÿ]))?)\b"
)
RE_BAD_PAR_HEAD = re.compile(r"(?m)^\s*§\s*[a-zA-Z]\b")

# Inciso heading at line start: uppercase Roman numeral ("I -", "II-A -", "IV.", "V)")
RE_INCISO_HEAD = re.compile(
    r"(?m)^[ \t]*([IVXLCDM]{1,10})(?:-([A-Z])(?![A-Za-zÀ-ÖØ-öø-ÿ]))?[ \t]*(?:[-–—]|\.|(?:\)))(?=\s|$)"
)
# Recovery-only mixed-case Roman inciso heading (admitted only when sequence-gated between uppercase anchors)
RE_INCISO_HEAD_MIXED_CASE = re.compile(
    r"(?m)^[ \t]*([IVXLCDMivxlcdm]{1,10})(?:-([A-Z])(?![A-Za-zÀ-ÖØ-öø-ÿ]))?[ \t]*(?:[-–—]|\.|(?:\)))(?=\s|$)"
)
_INCISO_DASH_DELIMS = ("-", "–", "—")
_INCISO_RECOVERY_DELIMS = ("-", "–", "—", ".")
_INCISO_AMBIGUOUS_PROSE = frozenset(("Vi", "Li", "Ci", "Di", "Mi", "vi", "li", "ci", "di", "mi"))

# Alínea heading at line start: lowercase letter a..z followed by ")" ("a) ", "b-A) ")
RE_ALINEA_HEAD = re.compile(
    r"(?m)^[ \t]*([a-z])(?:-([A-Z])(?![A-Za-zÀ-ÖØ-öø-ÿ]))?\)(?=\s|$)"
)

# Truncation / ellipses / omissis markers that indicate incomplete extracted structure
RE_TRUNCATION = re.compile(r"(?:\.{3,}|…|\bomissis\b|\bileg[íi]vel\b)", re.IGNORECASE)

# Explicit inline repeal marker on an article or paragraph
RE_REVOGADO_INLINE = re.compile(r"\(\s*(?:revogad[oa]|vetad[oa]|suprimid[oa])\b", re.IGNORECASE)

# Inline inactive/historical marker on a clause (repealed, vetoed, or superseded prior text)
RE_CLAUSE_INACTIVE = re.compile(
    r"\(\s*(?:revogad[oa]|vetad[oa]|suprimid[oa]|reda[çc][ãa]o\s+anterior|texto\s+anterior|vig[êe]ncia\s+encerrada)\b",
    re.IGNORECASE,
)

RE_CANONICAL_ROMAN = re.compile(
    r"^M{0,3}(?:CM|CD|D?C{0,3})(?:XC|XL|L?X{0,3})(?:IX|IV|V?I{0,3})$"
)
# Lower subclauses (alíneas "a)", "a-A)" and numbered items "1.") used as split barriers
RE_SUBCLAUSE_HEAD = re.compile(
    r"(?m)^[ \t]*(?:[a-z](?:-[A-Z](?![A-Za-zÀ-ÖØ-öø-ÿ]))?\)(?=\s|$)|\d{1,3}\.\s+)"
)

# Explicit article amendment clause targeting any municipal law (used to detect superseded clauses)
RE_ALTERA_ARTIGO = re.compile(
    r"(?:\b(?:altera(?:m)?|d[áa]\s+nova\s+reda[çc][ãa]o\s+a(?:o)?|modifica(?:m)?)\s+(?:o\s+|a\s+)?"
    r"art(?:igo)?\.?\s*(\d{1,4})(?:\s*[º°o])?(?:\s*-\s*([A-Z]))?\s*,?\s*da\s+"
    r"(Lei\s+Complementar|Lei\s+Municipal|Lei\s+Ordin[áa]ria|Lei)\s+"
    r"(?:n[º°o\.]*\s*)?(\d{1,5}(?:\.\d{3})?)"
    r"(?:\s*/\s*(\d{2,4})|\s*,?\s*de\s+\d{1,2}\s+de\s+[a-zçáéíóúâêôãõ]+\s+de\s+(\d{4}))"
    r"|\b(?:o\s+)?art(?:igo)?\.?\s*(\d{1,4})(?:\s*[º°o])?(?:\s*-\s*([A-Z]))?\s*,?\s*da\s+"
    r"(Lei\s+Complementar|Lei\s+Municipal|Lei\s+Ordin[áa]ria|Lei)\s+"
    r"(?:n[º°o\.]*\s*)?(\d{1,5}(?:\.\d{3})?)"
    r"(?:\s*/\s*(\d{2,4})|\s*,?\s*de\s+\d{1,2}\s+de\s+[a-zçáéíóúâêôãõ]+\s+de\s+(\d{4}))"
    r"[^.;\n]{0,60}?\bpassa\s+a\s+vigorar)",
    re.IGNORECASE,
)

# Divergent amending command (LC 95/1998, art. 12, III): Art. X declared, Art. Y transcribed
RE_CMD_DIV_AMEND_HEAD = re.compile(
    r"(?m)^[ \t]*Art(?:igo)?\.?[ \t]+(\d{1,4})(?:\.?[ \t]*[º°])?(?:[-–—]([A-Z])(?![A-Za-zÀ-ÖØ-öø-ÿ0-9]))?[ \t]*[.\-–—,:]?[ \t]*"
)
RE_CMD_DIV_END = re.compile(
    r"(?:passa\s+a\s+(?:vigorar|ter)|com)\s+(?:a\s+)?seguinte\s+(?:reda[çc][ãa]o|altera[çc][ãa]o|teor)\s*:",
    re.IGNORECASE,
)
RE_CMD_DIV_ART_REF = re.compile(
    r"(?<![A-Za-zÀ-ÖØ-öø-ÿ0-9])(?:arts\.?|artigos|art(?:igo)?\.?)[ \t]*(\d{1,4})(?:\.?[ \t]*[º°])?(?:[-–—]([A-Z])(?![A-Za-zÀ-ÖØ-öø-ÿ0-9]))?",
    re.IGNORECASE,
)
RE_CMD_DIV_GUARD = re.compile(
    r"\b(?:arts\.?|artigos|passam|ficam|alteram|acrescentam|dispositivo|dispositivos"
    r"|cap[íi]tulo|se[çc][ãa]o|subse[çc][ãa]o|t[íi]tulo|anexo|quadro|tabela"
    r"|ap[óo]s|antes|depois|seguida|subsequente|posterior|anterior)\b",
    re.IGNORECASE,
)
RE_CMD_DIV_MULTI_AFTER = re.compile(
    r"^[ \t\r\n\u00a0]*(?:,[ \t\r\n\u00a0]*\d{1,4}|(?:e|a|at[ée])[ \t\r\n\u00a0]+\d{1,4})\b",
    re.IGNORECASE,
)
RE_CMD_DIV_BAD_ATTACHED_DASH = re.compile(r"^[-–—][A-Za-zÀ-ÖØ-öø-ÿ0-9\-–—]")
RE_CMD_DIV_SENTENCE_BREAK = re.compile(
    r"(?<!\bArt)(?<!\bart)(?<!\bART)(?<!\bInc)(?<!\binc)(?<!\bPar)(?<!\bpar)(?<!\bFls)(?<!\bfls)(?<!\bn)(?<!\bN)\.[ \t\r\n]+[A-ZÁÉÍÓÚÂÊÔÃÕÇ]"
)
RE_CMD_DIV_TRANSCRIBED = re.compile(
    r"""^[ \t]*(?P<q>["“«])?[ \t]*(?P<pref>Art\.|Artigo[ \t]+)[ \t]*(?P<num>\d{1,4})(?:\.?[ \t]*[º°])?(?:[-–—](?P<suf>[A-Z])(?![A-Za-zÀ-ÖØ-öø-ÿ0-9]))?(?P<after>.*)$"""
)
RE_CMD_DIV_UNQUOTED_HEAD = re.compile(
    r"^[ \t]*Art(?:igo)?(?:\.|[ \t]+)[ \t]*(\d{1,4})(?:\.?[ \t]*[º°])?(?:[-–—]([A-Z])(?![A-Za-zÀ-ÖØ-öø-ÿ0-9]))?"
)
RE_CMD_DIV_META_ARTICLE = re.compile(
    r"\b(?:esta\s+lei|revogam-se|entra\s+em\s+vigor|fica(?:m)?\s+revogad)\b",
    re.IGNORECASE,
)
RE_CMD_DIV_DELIM_AFTER = re.compile(r"^[ \t]*(?:[.\-–—,:]|[ \t]+|$)")
RE_CMD_DIV_COMMA_CIT = re.compile(r"^[ \t]*,[ \t]*(?:§|par\b|inciso\b|al[íi]nea\b)", re.IGNORECASE)

# Fine range parsing (BRL / UFM / VR normalized to 2-decimal scaled integers)
_VALID_SCALED_NUM = re.compile(r"^(?:\d{1,3}(?:\.\d{3})+|\d+)(?:,(\d{1,2}))?$")
_FINE_UNIT_POST = (
    r"UFM(?:'?s)?|Unidades?\s+Fiscais?\s+(?:do\s+Munic[íi]pio|Munic(?:ipal|ipais))"
    r"|V\.R\.s?|VRs?|Valores?\s+de\s+Refer[êe]ncia(?:\s+Municipal)?"
)
_BOUND1 = (
    r"(?:(?<![A-Za-zÀ-ÖØ-öø-ÿ])(?P<pre1>R\$)\s*|(?<![A-Za-zÀ-ÖØ-öø-ÿ0-9.,$-]))"
    r"(?P<num1>\d(?:[\d.,]*\d)?)(?![A-Za-zÀ-ÖØ-öø-ÿ0-9%º°ª])"
    r"(?:\s*\([^()]{1,60}\))?"
    rf"(?:\s+(?P<post1>{_FINE_UNIT_POST})(?![A-Za-zÀ-ÖØ-öø-ÿ]))?"
)
_BOUND2 = (
    r"(?:(?<![A-Za-zÀ-ÖØ-öø-ÿ])(?P<pre2>R\$)\s*|(?<![A-Za-zÀ-ÖØ-öø-ÿ0-9.,$-]))"
    r"(?P<num2>\d(?:[\d.,]*\d)?)(?![A-Za-zÀ-ÖØ-öø-ÿ0-9%º°ª])"
    r"(?:\s*\([^()]{1,60}\))?"
    rf"(?:\s+(?P<post2>{_FINE_UNIT_POST})(?![A-Za-zÀ-ÖØ-öø-ÿ]))?"
)
_FINE_BRIDGE = r"(?:[^.;]|\b[Aa]rt\.|\bn\.|\.(?=\d)){0,100}?"

RE_FINE_RANGE_CONN = re.compile(
    rf"\bmultas?\b{_FINE_BRIDGE}\b(?P<prep>de|entre)\s+{_BOUND1}\s+(?P<conn>a|at[ée]|e)\s+{_BOUND2}",
    re.IGNORECASE,
)
RE_FINE_RANGE_MINMAX = re.compile(
    rf"\bmultas?\b{_FINE_BRIDGE}"
    rf"(?:(?:com\s+|no\s+|de\s+no\s+)?(?:valor\s+)?m[íi]nim[oa]\s+(?:de\s+)?{_BOUND1}"
    rf"\s*(?:,|e)\s*(?:no\s+)?(?:valor\s+)?m[áa]xim[oa]\s+(?:de\s+)?{_BOUND2})",
    re.IGNORECASE,
)
RE_FINE_INSTALLMENT = re.compile(
    r"\b(?:parcelas?|parcelamento|presta[çc][õo]es|vezes)\b",
    re.IGNORECASE,
)
RE_FINE_BAD_TRAILING = re.compile(
    r"^\s*(?:%|por\s+cento\b|parcelas?\b|presta[çc][õo]es\b|vezes\b|"
    r"sal[áa]rios?\s*[-–—]?\s*m[íi]nimos?\b|ufir\b|btn\b|ncz\$|cr\$|cz\$|"
    r"ufm(?:'?s)?\b|v\.?r\.?s?\b)",
    re.IGNORECASE,
)

# Explicit offense-provision references inside fine clauses
_OFFENSE_TRIGGER = (
    r"\b(?:infra[çc][ãa]o|infringir|descumprimento|descumprir|inobserv[âa]ncia|inobservar|"
    r"viola[çc][ãa]o|violar|transgress[ãa]o|desrespeito|n[ãa]o\s+cumprimento)"
    r"\s+(?:ao|a|do|da|no|na|de|o|os|as)?\s*(?:disposto\s+n[oa]s?\s+|previsto\s+n[oa]s?\s+)?"
)
RE_OFFENSE_MULTI = re.compile(
    rf"{_OFFENSE_TRIGGER}(?:arts\.?|artigos\b|"
    r"art(?:igo)?\.?\s*\d{1,4}(?:\s*[º°o])?(?:\s*-\s*[A-Z])?\s*(?:,|e|ou)\s*(?:o\s+)?(?:art(?:igo)?\.?\s*)?\d{1,4})",
    re.IGNORECASE,
)
_CLAUSE_SUBREF = (
    r"(?:,\s*(?:(par[áa]grafo\s+[úu]nico)|§\s*(\d{1,3})(?:\s*[º°o])?(?:\s*-\s*([A-Z]))?))?"
    r"(?:,\s*inciso\s+([IVXLCDM]{1,7})(?:\s*-\s*([A-Z]))?)?"
)
RE_OFFENSE_EXT = re.compile(
    rf"{_OFFENSE_TRIGGER}art(?:igo)?\.?\s*(\d{{1,4}})(?:\s*[º°o])?(?:\s*-\s*([A-Z]))?"
    rf"{_CLAUSE_SUBREF}\s*,?\s*d[oa]\s+"
    r"(Lei\s+Complementar|Lei\s+Municipal|Lei\s+Ordin[áa]ria|Lei)\s+"
    r"(?:n[º°o\.]*\s*)?(\d{1,5}(?:\.\d{3})?)"
    r"(?:\s*/\s*(\d{2,4})|\s*,?\s*de\s+\d{1,2}\s+de\s+[a-zçáéíóúâêôãõ]+\s+de\s+(\d{4}))",
    re.IGNORECASE,
)
RE_OFFENSE_SELF = re.compile(
    rf"{_OFFENSE_TRIGGER}art(?:igo)?\.?\s*(\d{{1,4}})(?:\s*[º°o])?(?:\s*-\s*([A-Z]))?"
    rf"{_CLAUSE_SUBREF}\s*,?\s*dest[ae]\s+"
    r"(?:Lei\s+Complementar|Lei\s+Municipal|Lei\s+Ordin[áa]ria|Lei|C[óo]digo|Diploma)\b",
    re.IGNORECASE,
)

# Explicit liable-party patterns (matched on accent-stripped lowercase clause text)
_LIABLE_PARTY_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("pessoa_fisica_ou_juridica", re.compile(r"\bpessoas?\s+fisicas?\s+(?:ou|e)\s+(?:pessoas?\s+)?juridicas?\b")),
    ("pessoa_fisica", re.compile(r"\bpessoas?\s+fisicas?\b")),
    ("pessoa_juridica", re.compile(r"\bpessoas?\s+juridicas?\b")),
    ("responsavel_tecnico", re.compile(r"\bresponsave(?:l|is)\s+tecnic[oa]s?\b")),
    ("prestador_servicos", re.compile(r"\bprestador(?:a|es|as)?\s+de\s+servicos?\b")),
    ("estabelecimento", re.compile(r"\bestabelecimentos?\b")),
    ("proprietario", re.compile(r"\bproprietari[oa]s?\b")),
    ("contribuinte", re.compile(r"\bcontribuintes?\b")),
    ("infrator", re.compile(r"\binfrator(?:a|es|as)?\b")),
    ("empregador", re.compile(r"\bempregador(?:a|es|as)?\b")),
    ("fornecedor", re.compile(r"\bfornecedor(?:a|es|as)?\b")),
    ("comerciante", re.compile(r"\bcomerciantes?\b")),
    ("concessionaria", re.compile(r"\bconcessionari[oa]s?\b")),
    ("permissionaria", re.compile(r"\bpermissionari[oa]s?\b")),
    ("condutor", re.compile(r"\bcondutor(?:a|es|as)?\b")),
    ("transportador", re.compile(r"\btransportador(?:a|es|as)?\b")),
    ("construtor", re.compile(r"\bconstrutor(?:a|es|as)?\b")),
    ("loteador", re.compile(r"\bloteador(?:a|es|as)?\b")),
    ("organizador", re.compile(r"\borganizador(?:a|es|as)?\b")),
    ("responsavel", re.compile(r"\bresponsave(?:l|is)\b")),
]

# Applicability context qualifiers (matched on accent-stripped lowercase clause text)
_QUALIFIER_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("reincidencia", re.compile(r"\breincidenc(?:ia|ias)\b|\breincidentes?\b")),
    ("primaria", re.compile(r"\b(?:infracao\s+primaria|primeira\s+infracao|infrator\s+primario)\b")),
    ("leve", re.compile(r"\b(?:infracao|natureza|grau)\s+leve\b")),
    ("media", re.compile(r"\b(?:infracao|natureza|grau)\s+medi[ao]\b")),
    ("grave", re.compile(r"\b(?:infracao|natureza|grau)\s+grave\b")),
    ("gravissima", re.compile(r"\b(?:infracao|natureza|grau)\s+gravissim[ao]\b")),
    ("diaria", re.compile(r"\b(?:multa\s+diaria|por\s+dia)\b")),
    ("mensal", re.compile(r"\b(?:multa\s+mensal|por\s+mes)\b")),
    ("por_unidade", re.compile(r"\bpor\s+unidade\b")),
    ("por_item", re.compile(r"\bpor\s+item\b")),
    ("por_exemplar", re.compile(r"\bpor\s+exemplar\b")),
    ("por_arvore", re.compile(r"\bpor\s+arvore\b")),
    ("por_animal", re.compile(r"\bpor\s+animal\b")),
    ("por_veiculo", re.compile(r"\bpor\s+veiculo\b")),
    ("por_evento", re.compile(r"\bpor\s+evento\b")),
    ("por_m2", re.compile(r"\bpor\s+(?:m2|metro\s+quadrado)\b")),
    ("microempresa", re.compile(r"\bmicroempresas?\b")),
    ("pequeno_porte", re.compile(r"\bpequeno\s+porte\b")),
    ("grande_porte", re.compile(r"\bgrande\s+porte\b")),
    ("zona_rural", re.compile(r"\bzona\s+rural\b")),
    ("zona_urbana", re.compile(r"\bzona\s+urbana\b")),
    ("noturno", re.compile(r"\b(?:periodo|horario)\s+noturno\b")),
    ("diurno", re.compile(r"\b(?:periodo|horario)\s+diurno\b")),
]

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

# Fully qualified singular device citation (up to 4 levels: alínea -> inciso -> caput/§ -> art.)
# targeting either explicit self ("desta/da presente/da mesma Lei") or a named municipal law.
RE_REMISSAO_DISPOSITIVO = re.compile(
    r"(?:"
    # Leaf-to-root optional alínea + inciso + (caput | § | parágrafo único)
    r"(?:al[íi]nea\s+[\"'“‘]?([a-z])(?:\s*-\s*([A-Z]))?[\"'”’]?\)?\s*,?\s*d[oa]\s+)?"
    r"(?:inciso\s+([IVXLCDM]+)(?:\s*-\s*([A-Z]))?\s*,?\s*d[oa]\s+)?"
    r"(?:(caput)\s*,?\s*d[oa]\s+|(?:§\s*(\d{1,3})(?:\s*[º°o])?(?:\s*-\s*([A-Z]))?|(par[áa]grafo\s+[úu]nico))\s*,?\s*d[oa]\s+)?"
    r"art(?:igo)?\.?\s*(\d{1,4})(?:\s*[º°o])?(?:\s*-\s*([A-Z]))?\s*,?\s*"
    r"(?:(?:§\s*(\d{1,3})(?:\s*[º°o])?(?:\s*-\s*([A-Z]))?|(par[áa]grafo\s+[úu]nico))\s*,?\s*)?"
    r")"
    r"(?:"
    r"((?:desta|da\s+presente)\s+Lei(?:\s+(?:Complementar|Municipal|Ordin[áa]ria))?)"
    r"|"
    r"d[oa]\s+(Lei\s+Complementar|Lei\s+Municipal|Lei\s+Ordin[áa]ria|Lei)\s+"
    r"(?:n[º°o\.]*\s*)?(\d{1,5}(?:\.\d{3})?)"
    r"(?:\s*/\s*(\d{2,4})|\s*,?\s*de\s+\d{1,2}\s*[º°o]?\s+de\s+[a-zçáéíóúâêôãõ]+\s+de\s+(\d{4}))"
    r")",
    re.IGNORECASE,
)

_RE_REM_DISP_PREFIX_SELECTOR = re.compile(
    r"(?:"
    r"(?:\bal[íi]neas?\b|\bincisos?\b|\bpar[áa]grafos?\b|§|\bcaput\b|\bitens?\b|\bitem\b"
    r"|\bsubitens?\b|\bsubitem\b|\banexos?\b|\btabelas?\b|\bquadros?\b|\bartigos?\b"
    r"|\barts?\.?|\bletras?\b)"
    r"(?:\s+[0-9IVXLCDMivxlcdmº°o\-a-z\"'“”]{1,12})?\s*(?:,?\s*d[oa]s?|\be|\bou|\ba)"
    r"|\b(?:primeir[oa]|segund[oa]|terceir[oa]|quart[oa]|quint[oa]|[úu]ltim[oa]|pen[úu]ltim[oa]|anterior|seguinte)\b"
    r")\s*$",
    re.IGNORECASE,
)

_RE_REM_DISP_CLAUSE_EXCL = re.compile(
    r"\b(?:[rfk]evo[gcçq][a-zçãõ\-]{1,}|disposi[çc][õo]es\s+em\s+contr[áa]rio"
    r"|altera(?:m|d[oa]s?)?|acrescenta(?:m|d[oa]s?)?|acrescid[oa]s?"
    r"|inclu[íi]d[oa]s?|inclui(?:m)?|suprimid[oa]s?|suprime(?:m)?|vetad[oa]s?"
    r"|passa(?:m)?\s+a\s+(?:vigorar|ter)|d[áa]\s+nova\s+reda[çc][ãa]o"
    r"|seguinte\s+(?:reda[çc][ãa]o|altera[çc][ãa]o)|modifica(?:m|d[oa]s?)?|renumerad[oa]s?)\b",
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

# Fixed-date vigência clause ("Esta Lei entra(rá) em vigor em|a partir de|no dia <data>")
RE_VIGENCIA_FIXA = re.compile(
    r"\b(?:esta|a\s+presente)\s+l[ei][il](?:\s+(?:complementar|municipal|org[aâ]nica))?\s+"
    r"entra(?:r[aá])?\s+em\s+vigor\s+(?:em|a\s+partir\s+de|no\s+dia)\s+"
    r"(\d{1,2})\s*[º°]?\s+de\s+([A-Za-zÀ-ÖØ-öø-ÿ]+)\s+de\s+(\d{4})",
    re.IGNORECASE,
)
RE_RETROATIVIDADE = re.compile(
    r"\b(?:retroag\w*|retroativ\w*|"
    r"efeitos?(?:\s+(?:financeiros?|jur[íi]dicos?|lega(?:l|is)|fisca(?:l|is)|"
    r"funciona(?:l|is)|or[çc]ament[áa]rios?|pecuni[áa]rios?|tribut[áa]rios?))?"
    r"\s+(?:a\s+contar\s+de|a\s+partir\s+de|no\s+dia|desde|em))\b",
    re.IGNORECASE,
)
RE_ASSINATURA_INTERNA = re.compile(
    r"(?im)^[ \t]*((?:Gabinete\s+do\s+(?:Prefeito|Presidente)|Pa[çc]o\s+Municipal|Sala\s+das\s+Sess[õo]es|"
    r"Prefeitura\s+Municipal|C[aâ]mara\s+Municipal)[^\n]{0,160}?(?:\n[^\n]{0,80}?)?"
    r"(?:,\s*(?:em\s+)?|\s+em\s+)(\d{1,2})\s*[º°]?\s+de\s+([A-Za-zÀ-ÖØ-öø-ÿ]+)\s+de\s+(\d{4})\.?)",
)

# Minimum-wage indexation reference (CF/88 art. 7º, IV; Súmula Vinculante 4/STF)
RE_SALARIO_MINIMO = re.compile(r"\bsal[aá]rios?[-\s]+m[ií]nimos?\b", re.IGNORECASE)
RE_SM_CLAUSE_HEAD = re.compile(
    r"(?m)^[ \t\f]*(?:"
    r"Art\.?\s*\d+|"
    r"§\s*\d+|"
    r"Par[aá]grafo\s+[uú]nico\b|"
    r"(?:[IVXLCDM]+|\d+)\s*[-–—?.\)]\s+|"
    r"[a-z]\)\s+"
    r")",
    re.IGNORECASE,
)
RE_SM_REVOGADO = re.compile(r"\(\s*(?:revogad[oa]|vetad[oa]|suprimid[oa])\b", re.IGNORECASE)

_SM_WS = " \t\n\r\xa0"
_SM_MAX_CODEPOINTS = 1024
_SM_CHAR_MAP = {
    "Á": "a", "À": "a", "Â": "a", "Ã": "a", "Ä": "a",
    "á": "a", "à": "a", "â": "a", "ã": "a", "ä": "a",
    "Ç": "c", "ç": "c",
    "É": "e", "È": "e", "Ê": "e", "Ë": "e",
    "é": "e", "è": "e", "ê": "e", "ë": "e",
    "Í": "i", "Ì": "i", "Î": "i", "Ï": "i",
    "í": "i", "ì": "i", "î": "i", "ï": "i",
    "Ó": "o", "Ò": "o", "Ô": "o", "Õ": "o", "Ö": "o",
    "ó": "o", "ò": "o", "ô": "o", "õ": "o", "ö": "o",
    "Ú": "u", "Ù": "u", "Û": "u", "Ü": "u",
    "ú": "u", "ù": "u", "û": "u", "ü": "u",
}
_SM_INDEXED_TERMS = frozenset({
    "bolsa", "bolsas", "estagio", "estagiario", "estagiarios",
    "auxilio", "auxilios", "subsidio", "subsidios",
    "subvencao", "subvencoes",
    "taxa", "taxas", "tarifa", "tarifas",
    "adicional", "adicionais", "insalubridade", "periculosidade",
    "jeton", "jetons", "jetom", "gratificacao", "gratificacoes",
    "diaria", "diarias", "abono", "abonos",
    "indenizacao", "remuneracao", "vencimento", "vencimentos",
    "labore",
})
_SM_AFFIRMATIVE_TERMS = frozenset({
    "valor", "valores", "quantia", "importancia",
    "equivalente", "equivale", "equivalencia",
    "correspondente", "corresponde",
    "calculado", "calculada", "calculados", "calculadas", "calculo",
    "incide", "incidira", "incidente",
    "fixado", "fixada", "fixados", "fixadas",
    "estipulado", "estipulada", "estabelecido", "estabelecida",
    "acrescido", "acrescida", "razao", "percentual",
    "base", "ate", "maximo", "limite", "limitado", "limitada",
    "proporcional", "reajustado", "reajustada",
    "indexado", "indexada", "vinculado", "vinculada", "referencia",
})
_SM_EXCLUSION_SINGLE = frozenset({
    "percapita", "hipossuficiencia", "equiparacao",
    "rpv", "precatorio", "precatorios", "bpc", "loas",
    "multa", "multas",
    "desvinculado", "desvinculada", "desvinculacao",
})
_SM_RENDA_FOLLOWERS = frozenset({
    "familiar", "per", "mensal", "bruta", "liquida",
    "nao", "igual", "inferior", "superior", "de", "entre",
})
_SM_NAO_SAFE_MODIFIERS = frozenset({
    "superior", "excedente",
    "contributiva", "contributivo",
    "cumulativa", "cumulativo",
    "incorporavel", "incorporaveis",
    "remunerada", "remunerado",
    "obrigatoria", "obrigatorio",
    "presencial", "docente",
    "efetiva", "efetivo", "permanente",
})
_SM_PROHIBITION_TARGET_TERMS = frozenset({
    "vinculacao", "indexacao", "utilizacao", "adocao",
    "fixacao", "calculo", "base", "referencia", "equivalencia",
})
_SM_SEM_DETERMINERS = frozenset({
    "qualquer", "quaisquer", "nenhuma", "nenhum",
    "alguma", "algum", "a", "o", "uma", "um",
    "tipo", "especie", "forma", "de", "que",
    "haja", "ter", "tenha", "possuir", "manter",
})
_SM_CARDINAL_BPS = {
    "meio": 5000, "meia": 5000, "½": 5000, "1/2": 5000,
    "⅓": 3333, "1/3": 3333,
    "¼": 2500, "1/4": 2500,
    "um": 10000, "uma": 10000,
    "dois": 20000, "duas": 20000,
    "tres": 30000, "quatro": 40000, "cinco": 50000,
    "seis": 60000, "sete": 70000, "oito": 80000,
    "nove": 90000, "dez": 100000,
}


def _sm_char_ascii_lower(ch: str) -> str:
    if "A" <= ch <= "Z":
        return chr(ord(ch) + 32)
    return _SM_CHAR_MAP.get(ch, ch)


def _tokenize_sm_clause_strict(quote: str) -> list[str] | None:
    """Exact Python mirror of BrLaw.Evidencia.tokenizarClausulaSM."""
    if not quote or len(quote) > _SM_MAX_CODEPOINTS:
        return None
    if quote[0] in _SM_WS or quote[-1] in _SM_WS:
        return None
    tokens: list[str] = []
    cur: list[str] = []
    n = len(quote)
    for i, raw in enumerate(quote):
        c = _sm_char_ascii_lower(raw)
        if c in ("(", ")", "½", "⅓", "¼"):
            if cur:
                tokens.append("".join(cur))
                cur = []
            tokens.append(c)
        elif ("a" <= c <= "z") or ("0" <= c <= "9"):
            cur.append(c)
        elif c in (",", "/"):
            if cur and "0" <= cur[-1] <= "9" and i + 1 < n and "0" <= _sm_char_ascii_lower(quote[i + 1]) <= "9":
                cur.append(c)
            else:
                if cur:
                    tokens.append("".join(cur))
                    cur = []
        elif c == "%":
            if cur and "0" <= cur[-1] <= "9":
                cur.append("%")
                tokens.append("".join(cur))
                cur = []
            else:
                if cur:
                    tokens.append("".join(cur))
                    cur = []
        else:
            if cur:
                tokens.append("".join(cur))
                cur = []
    if cur:
        tokens.append("".join(cur))
    return tokens


def _is_sm_pair(a: str, b: str) -> bool:
    return (a == "salario" and b == "minimo") or (a == "salarios" and b == "minimos")


def _contains_sm_pair(tokens: list[str]) -> bool:
    return any(_is_sm_pair(tokens[i], tokens[i + 1]) for i in range(len(tokens) - 1))


def _sem_governs_indexation(rest: list[str]) -> bool:
    for t in rest:
        if t in _SM_PROHIBITION_TARGET_TERMS:
            return True
        if t not in _SM_SEM_DETERMINERS:
            return False
    return False


def _has_sm_exclusion(tokens: list[str]) -> bool:
    sem_par = [t for t in tokens if t not in ("(", ")")]
    has_vinculacao_ou_indexacao = any(t in ("vinculacao", "indexacao") for t in sem_par)
    n = len(sem_par)
    for i, t1 in enumerate(sem_par):
        rest = sem_par[i + 1 :]
        if t1 in _SM_EXCLUSION_SINGLE:
            return True
        if t1 == "sem" and _sem_governs_indexation(rest):
            return True
        if t1 in ("vedada", "vedado", "proibida", "proibido") and (
            _contains_sm_pair(rest)
            or any(t in _SM_PROHIBITION_TARGET_TERMS for t in rest)
            or has_vinculacao_ou_indexacao
        ):
            return True
        if i + 1 < n:
            t2 = sem_par[i + 1]
            if (
                (t1 == "renda" and t2 in _SM_RENDA_FOLLOWERS)
                or (t1 in ("possuir", "comprovar", "com") and t2 == "renda")
                or (t1 == "recebem" and t2 == "mensalmente")
                or (t1 in ("minimo", "minimos") and t2 == "per")
                or (
                    t1 in ("nao", "nunca", "jamais")
                    and (
                        t2 == "inferior"
                        or (
                            t2 not in _SM_NAO_SAFE_MODIFIERS
                            and (
                                _contains_sm_pair(rest)
                                or any(t in _SM_AFFIRMATIVE_TERMS for t in rest)
                            )
                        )
                    )
                )
                or (t1 == "piso" and t2 == "salarial")
                or (t1 in ("nenhum", "nenhuma") and t2 in ("servidor", "servidora"))
                or (t1 == "debitos" and t2 == "judiciais")
                or (t1 == "pequeno" and t2 == "valor")
                or (t1 == "prestacao" and t2 == "continuada")
            ):
                return True
        if i + 2 < n:
            t2, t3 = sem_par[i + 1], sem_par[i + 2]
            if (
                (t1 == "abaixo" and t2 == "do" and t3 in ("salario", "salarios"))
                or (t1 == "inferior" and t2 == "ao" and t3 in ("salario", "salarios"))
            ):
                return True
    return False


def _decode_decimal_scaled(s: str, scale: int) -> int | None:
    if s.count(",") > 1:
        return None
    if "," in s:
        int_s, frac_s = s.split(",", 1)
    else:
        int_s, frac_s = s, ""
    if not int_s or len(int_s) > 5 or len(frac_s) > 4:
        return None
    if not int_s.isascii() or not int_s.isdigit():
        return None
    if frac_s and (not frac_s.isascii() or not frac_s.isdigit()):
        return None
    int_val = int(int_s)
    if not frac_s:
        return int_val * scale
    denom = 10 ** len(frac_s)
    return int_val * scale + (int(frac_s) * scale) // denom


def _decode_sm_multiplier_token(tok: str) -> int | None:
    if tok.endswith("%"):
        num = tok[:-1]
        if not num:
            return None
        return _decode_decimal_scaled(num, 100)
    if tok in _SM_CARDINAL_BPS:
        return _SM_CARDINAL_BPS[tok]
    return _decode_decimal_scaled(tok, 10000)


def is_sm_indexation_clause_strict(quote: str) -> bool:
    """Exact Python mirror of BrLaw.Evidencia.ehClausulaVinculacaoSalarioMinimo."""
    tokens = _tokenize_sm_clause_strict(quote)
    if tokens is None:
        return False
    has_sm = any(_is_sm_pair(tokens[i], tokens[i + 1]) for i in range(len(tokens) - 1))
    if not has_sm:
        return False
    if not any(t in _SM_INDEXED_TERMS for t in tokens):
        return False
    if not any(t in _SM_AFFIRMATIVE_TERMS for t in tokens):
        return False
    return not _has_sm_exclusion(tokens)


def decode_sm_multiplier_bps_strict(quote: str) -> int | None:
    """Exact Python mirror of BrLaw.Evidencia.decodificarMultiplicadorBpsSM."""
    tokens = _tokenize_sm_clause_strict(quote)
    if tokens is None:
        return None
    sm_idx: int | None = None
    for i in range(len(tokens) - 1):
        if _is_sm_pair(tokens[i], tokens[i + 1]):
            sm_idx = i
            break
    if sm_idx is None:
        return None
    pref_rev = list(reversed(tokens[:sm_idx]))

    def _skip_connectors(xs: list[str]) -> tuple[list[str], bool]:
        idx = 0
        saw_direct = False
        while idx < len(xs):
            t = xs[idx]
            if t in ("do", "ao", "no", "o"):
                saw_direct = True
                idx += 1
            elif t in ("da", "de", "a", "sobre", "vezes"):
                idx += 1
            else:
                break
        return xs[idx:], saw_direct

    def _skip_paren_rev(xs: list[str]) -> list[str]:
        if not xs or xs[0] != ")":
            return xs
        depth = 0
        for idx in range(1, len(xs)):
            if xs[idx] == ")":
                depth += 1
            elif xs[idx] == "(":
                if depth == 0:
                    return xs[idx + 1 :]
                depth -= 1
        return []

    sem_con1, viu1 = _skip_connectors(pref_rev)
    sem_par = _skip_paren_rev(sem_con1)
    sem_con2, viu2 = _skip_connectors(sem_par)
    viu_direto = viu1 or viu2
    if len(sem_con2) >= 3 and sem_con2[0] == "cento" and sem_con2[1] == "por":
        v = _decode_decimal_scaled(sem_con2[2], 100)
        return v if v and v > 0 else None
    if sem_con2:
        v = _decode_sm_multiplier_token(sem_con2[0])
        if v is not None:
            return v if v > 0 else None
        return 10000 if viu_direto else None
    return 10000 if viu_direto else None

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

# Budget credit legality (CF/88 art. 167, V and VII; Lei 4.320/1964 art. 43)
RE_LOA_OR_BUDGET_LAW = re.compile(
    r"estima\s+a\s+receita\s+e\s+fixa\s+a\s+despesa"
    r"|lei\s+or[çc]ament[áa]ria\s+anual"
    r"|diretrizes\s+or[çc]ament[áa]rias"
    r"|plano\s+plurianual"
    r"|or[çc]amento\s+(?:geral\s+do\s+munic[íi]pio|programa\s+para\s+o\s+exerc[íi]cio|do\s+munic[íi]pio\s+para\s+o\s+exerc[íi]cio)",
    re.IGNORECASE,
)
RE_CREDITO_LEGAL_AUTH = re.compile(
    r"(?:auto(?:-\s*\n\s*|\s*\n\s*)?rizad[oa]s?|autoriza(?:-\s*\n\s*|\s*\n\s*)?d[oa]s?)"
    r"[^.;]{0,60}?"
    r"\babrir\b"
    r"[^.;]{0,80}?"
    r"\b(?:cr|er|or)[ée]ditos?\s+"
    r"(?:adiciona(?:l|is)\s+)?"
    r"(suplementar(?:es)?|especia(?:l|is)|extraordin[áa]ri[oa]s?)\b",
    re.IGNORECASE,
)
RE_CREDITO_PROIBICAO_CTX = re.compile(
    r"\b(?:vedad[oa]s?|proibid[oa]s?|n[ãa]o\s+poder[áa]|somente\s+poder[áa]|depende\s+de\s+pr[ée]via\s+autoriza[çc][ãa]o)\b",
    re.IGNORECASE,
)
RE_CREDITO_EXTRAORDINARIO_CTX = re.compile(
    r"\b(?:extraordin[áa]ri[oa]s?|calamidade\s+p[uú]blica|estado\s+de\s+calamidade|guerra|como[cç][ãa]o\s+interna)\b"
    r"|art\.?\s*167\s*,?\s*§\s*3",
    re.IGNORECASE,
)
RE_CREDITO_LOA_LIMIT_CTX = re.compile(
    r"at[ée]\s+o\s+limite\s+(?:autorizado|fixado|estabelecido|determinado|previsto|constante)\s+na\s+lei\s+or[çc]ament[áa]ria"
    r"|limite\s+da\s+loa\b"
    r"|\b\d+(?:,\d+)?\s*%",
    re.IGNORECASE,
)
RE_CREDITO_CURRENCY_VAL = re.compile(
    r"(?:(?i:R\$|Cr\$|Cz\$|NCz\$|NCr\$|CR\$)|R\$B|\b(?:RE|RB|RÉ|RD|RS)\b)\s*"
    r"((?:\d{1,3}(?:\.\d{3})+|\d+)(?:,\d{2})?)(?![\d,]|\.\d)"
)
RE_CREDITO_OCR_TETO_VAL = re.compile(
    r"(?:at[ée]|valor\s+de|limite\s+de|import[âa]ncia\s+de)\s+(?:[^\d\n]{1,8})\s*(\d{1,3}(?:\.\d{3})*,\d{2})",
    re.IGNORECASE,
)
RE_CREDITO_VALUE_REF = re.compile(
    r"\b(?:(?:no\s+|equivalente\s+ao\s+)?valor\s+(?:acima|mencionado|referido|constante|previsto|do\s+art|estipulado|equivalente|correspondente|de\s+que\s+trata|de\s+que\s+se\s+refere)"
    r"|na\s+import[âa]ncia\s+(?:acima|mencionada|referida)"
    r"|de\s+igual\s+valor"
    r"|conforme\s+anexo|constante\s+do\s+anexo"
    r"|cruzeiros?(?:\s+novos?)?|cruzados?(?:\s+novos?)?|reais|centavos)\b"
    r"|\b\d{1,3}(?:[.,]\d{3})*,\s*[0-9OCo]{2}\b"
    r"|(?:R\$|Cr\$|Cz\$|NCz\$|NCr\$|CR\$)\s*\d",
    re.IGNORECASE,
)
RE_CREDITO_DELEGADA_DECRETO = re.compile(
    r"(?:in(?:-\s*\n\s*|\s*\n\s*|\s*\|?\s*)?dic[aá]r[aá]?|definir[aá]?|especificar[aá]?|indique)"
    r"[^.;]{0,50}?"
    r"(?:atra\s*v[eéó]s\s+de|por|mediante)\s+decreto"
    r"[^.;]{0,50}?"
    r"(?:redu[çc][ãa]o|anula[çc][ãa]o)\s+de\s+dota[çcg][õoãa](?:es|o)\b",
    re.IGNORECASE,
)
RE_CREDITO_ART43_MODALIDADE = re.compile(
    r"\bart(?:igo)?\.?\s*43\b"
    r"|\bsuper[áa]vit\s+financeiro\b"
    r"|\bexcesso\s+de\s+arrecada[çc][ãa]o\b"
    r"|\bopera[çc][õo]es?\s+de\s+cr[ée]dito\b"
    r"|\banula[çc][ãa]o\s+(?:parcial\s+ou\s+total|total\s+ou\s+parcial|parcial|total)\s+de\s+dota[çc][õo]es?\b"
    r"|\bredu[çc][ãa]o\s+(?:parcial\s+)?da(?:s)?\s+(?:seguinte(?:s)?\s+)?dota[çc][õo]es?\b"
    r"|\brecursos?\s+(?:provenientes?|oriundos?)\s+de\s+(?:conv[êe]nio|transfer[êe]ncia|fundo|minist[ée]rio|estado|uni[ãa]o)\b",
    re.IGNORECASE,
)
RE_CREDITO_DOTACAO_GENERICA = re.compile(
    r"(?:recursos?\s+para\s+(?:a\s+)?cobertura|servir[áa]o?\s+de\s+recurso|cobert[oa]\s+com\s+recursos?)"
    r"[^.;]{0,140}?"
    r"\bdota[çc][õo]es?\s+(?:da|do|de|pr[óo]prias?|or[çc]ament[áa]rias?)\b",
    re.IGNORECASE,
)
RE_CREDITO_ANY_SOURCE_WORD = re.compile(
    r"\b(?:cobertura|recurso|recursos|super[áa]vit|excesso|anula[çc][ãa]o|redu[çc][ãa]o"
    r"|dota[çc][ãa]o|dota[çc][õo]es|4\.320"
    r"|fazer\s+frente|para\s+cobrir\s+as\s+despesas|para\s+ocorrer\s+[àa]s\s+despesas"
    r"|correr[áaã]o?\s+[àa]\s+conta|verba(?:s)?\s+or[çc]ament)\b",
    re.IGNORECASE,
)
RE_COBERTURA_HEAD = re.compile(
    r"(?:servir[áa]o?\s+de\s+recurso|para\s+(?:a\s+)?cobertura\s+do\s+cr[ée]dito"
    r"|os\s+recursos\s+para\s+(?:a\s+)?cobertura|ser[áa]\s+coberto\s+com\s+recursos?)",
    re.IGNORECASE,
)
RE_OCR_CORRUPT_BRL = re.compile(
    r"(?:\b(?:RE|RB|RÉ|RD|RS|R\$B|R\$[A-Za-z])\s*\d|\bR\$\s*[A-Za-z]|\bR[EÉBD]\s+[A-Z0-9]{2,}[.,]\d{2})"
)
RE_DOTACAO_CODE_ANY = re.compile(r"\b[34]\.\d\.\d{2}\.")

# Standalone currency or percentage amount immediately followed by one flat parenthetical
# (horizontal whitespace and at most one soft newline between amount and '(')
RE_CURRENCY_PARENS = re.compile(
    r"(?<![A-Za-zÀ-ÖØ-öø-ÿ\d\-+–—\u2212])"
    r"(?P<currency>NCz\$|NCZ\$|NCr\$|NCR\$|Ncr\$|Cz\$|CZ\$|Cr\$|CR\$|R\$)[ \t]*"
    r"(?:(?P<br_amount>(?:\d{1,3}(?:\.\d{3})+|\d+)(?:,\d{2})?)|(?P<dot_amount>[0-9]+\.[0-9]{2}))"
    r"[ \t]*(?:\r?\n[ \t]*)?\((?P<inner>[^()]{1,240})\)"
)
RE_PCT_PARENS = re.compile(
    r"(?<![A-Za-zÀ-ÖØ-öø-ÿ\d.,\-+–—\u2212/$%])"
    r"((?:\d{1,3}(?:\.\d{3})+|\d+)(?:,\d{1,2})?)[ \t]*%"
    r"[ \t]*(?:\r?\n[ \t]*)?\(([^()]{1,240})\)"
)
RE_SIGNED_PREFIX = re.compile(r"(?:^|[\s(\[:,;=])[-+–—\u2212][ \t]*$")
RE_RANGE_A_ATE_PREFIX = re.compile(
    r"\d(?:[.,]\d+)*[ \t]*%?(?:[ \t]+|[ \t]*\r?\n[ \t]*)(?:a|at[ée])(?:[ \t]+|[ \t]*\r?\n[ \t]*)$",
    re.IGNORECASE,
)
RE_RANGE_ENTRE_PREFIX = re.compile(
    r"\bentre(?:[ \t]+|[ \t]*\r?\n[ \t]*)"
    r"(?:(?:NCz|NCZ|NCr|NCR|Ncr|Cz|CZ|Cr|CR|R)\$[ \t]*)?"
    r"\d(?:[.,]\d+)*[ \t]*%?(?:[ \t]+|[ \t]*\r?\n[ \t]*)e(?:[ \t]+|[ \t]*\r?\n[ \t]*)$",
    re.IGNORECASE,
)
RE_RANGE_DASH_PREFIX = re.compile(r"\d(?:[.,]\d+)*[ \t]*%?[ \t]*[-–—\u2212][ \t]*$")
RE_CLAUSE_BREAK = re.compile(r";|\r?\n[ \t]*\r?\n|(?<!\d)\.(?:\s|$)")
RE_BLANK_LINE = re.compile(r"\r?\n[ \t]*\r?\n")
RE_ISO_DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")

# Banco Central do Brasil — Síntese dos Padrões Monetários Brasileiros:
# Cruzeiro (Cr$) periods with active centavos vs. abolished centavos (Lei 4.511/1964, Lei 7.214/1984)
_CRUZEIRO_CENTAVOS_WINDOWS: tuple[tuple[date, date], ...] = (
    (date(1942, 11, 1), date(1964, 12, 1)),
    (date(1970, 5, 15), date(1984, 8, 15)),
    (date(1990, 3, 16), date(1993, 7, 31)),
)
_CRUZEIRO_NO_CENTAVOS_WINDOWS: tuple[tuple[date, date], ...] = (
    (date(1964, 12, 2), date(1967, 2, 12)),
    (date(1984, 8, 16), date(1986, 2, 27)),
)
_CRUZEIRO_REAL_WINDOW: tuple[date, date] = (date(1993, 8, 1), date(1994, 6, 30))


def _parse_iso_date(raw: str | None) -> date | None:
    if not raw or not RE_ISO_DATE.match(raw):
        return None
    try:
        return date.fromisoformat(raw)
    except ValueError:
        return None


def _in_date_windows(d: date, windows: tuple[tuple[date, date], ...]) -> bool:
    return any(lo <= d <= hi for lo, hi in windows)


def _resolve_currency(raw_symbol: str, norma_date: date | None) -> tuple[str, bool] | None:
    """Resolve a matched currency token to (canonical_code, allow_centavos) or None."""
    if raw_symbol == "R$":
        return ("BRL", True)
    if raw_symbol in ("Cz$", "CZ$"):
        return ("Cz$", True)
    if raw_symbol in ("NCz$", "NCZ$"):
        return ("NCz$", True)
    if raw_symbol in ("NCr$", "NCR$", "Ncr$"):
        return ("NCr$", True)
    if raw_symbol == "Cr$":
        allow_centavos = norma_date is not None and _in_date_windows(norma_date, _CRUZEIRO_CENTAVOS_WINDOWS)
        return ("Cr$", allow_centavos)
    if raw_symbol == "CR$":
        if norma_date is None:
            return None
        if _CRUZEIRO_REAL_WINDOW[0] <= norma_date <= _CRUZEIRO_REAL_WINDOW[1]:
            return ("CR$", True)
        if _in_date_windows(norma_date, _CRUZEIRO_CENTAVOS_WINDOWS):
            return ("Cr$", True)
        if _in_date_windows(norma_date, _CRUZEIRO_NO_CENTAVOS_WINDOWS):
            return ("Cr$", False)
        return None
    return None


def _has_range_prefix(text: str, start: int) -> bool:
    """True when the match is the trailing endpoint of a one-parenthetical range in the same clause."""
    window = text[max(0, start - 96) : start]
    last_break = None
    for bm in RE_CLAUSE_BREAK.finditer(window):
        last_break = bm.end()
    clause = window[last_break:] if last_break is not None else window
    return bool(
        RE_RANGE_A_ATE_PREFIX.search(clause)
        or RE_RANGE_ENTRE_PREFIX.search(clause)
        or RE_RANGE_DASH_PREFIX.search(clause)
    )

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


def _ptbr_to_scaled_int(val: str) -> int:
    whole, _, frac = val.partition(",")
    int_part = int(whole.replace(".", ""))
    if not frac:
        return int_part * 100
    frac_part = int(frac) * 10 if len(frac) == 1 else int(frac)
    return int_part * 100 + frac_part


def _snippet(text: str, start: int, end: int, radius: int = 80) -> str:
    lo = max(0, start - radius)
    hi = min(len(text), end + radius)
    return " ".join(text[lo:hi].split())


@dataclass(frozen=True)
class TextSpan:
    inicio: int
    fim: int
    trecho_exato: str
    linha_inicio: int
    linha_fim: int


def _line_starts(text: str) -> list[int]:
    starts = [0]
    for i, ch in enumerate(text):
        if ch == "\n":
            starts.append(i + 1)
    return starts


def _make_span(text: str, line_starts: list[int], start: int, end: int) -> TextSpan:
    if not (0 <= start <= end <= len(text)):
        raise ValueError(f"Span out of bounds: ({start}, {end}) for length {len(text)}")
    quote = text[start:end]
    line_start = bisect_right(line_starts, start)
    line_end = bisect_right(line_starts, end - 1) if end > start else line_start
    return TextSpan(
        inicio=start,
        fim=end,
        trecho_exato=quote,
        linha_inicio=line_start,
        linha_fim=line_end,
    )


def _heading_line_span(
    text: str,
    line_starts: list[int],
    match_start: int,
    match_end: int,
    limit: int,
) -> TextSpan:
    """Build a TextSpan starting at the first heading character through the end of its line."""
    head_start = match_start
    while head_start < match_end and text[head_start].isspace():
        head_start += 1
    desig_end = match_end
    while desig_end > head_start and text[desig_end - 1].isspace():
        desig_end -= 1
    nl = text.find("\n", max(head_start, desig_end), limit)
    head_end = nl if nl != -1 else limit
    if head_end > head_start and text[head_end - 1] == "\r":
        head_end -= 1
    return _make_span(text, line_starts, head_start, head_end)


@dataclass
class ParsedAlinea:
    desig: int
    raw_head: str
    snippet: str
    revogado: bool = False
    parent_artigo: int = 0
    parent_paragrafo: int = 0
    parent_inciso: int = 0
    span: TextSpan | None = None


@dataclass
class ParsedInciso:
    desig: int
    raw_head: str
    snippet: str
    revogado: bool = False
    parent_artigo: int = 0
    parent_paragrafo: int = 0
    alineas: list[ParsedAlinea] = field(default_factory=list)
    has_unparsed_alinea: bool = False
    has_truncation: bool = False
    has_ocr_noise: bool = False
    span: TextSpan | None = None


@dataclass
class ParsedParagrafo:
    desig: int
    raw_head: str
    snippet: str
    revogado: bool = False
    parent_artigo: int = 0
    incisos: list[ParsedInciso] = field(default_factory=list)
    has_unparsed_inciso: bool = False
    has_truncation: bool = False
    has_ocr_noise: bool = False
    span: TextSpan | None = None


@dataclass
class ParsedArtigoOccurrence:
    desig: int
    raw_head: str
    prefix: str
    numero: int
    sufixo: str | None
    usa_prefixo_art: bool
    usa_ordinal: bool
    suspect_ocr: bool
    revogado: bool
    snippet: str
    paragrafos: list[ParsedParagrafo] = field(default_factory=list)
    incisos: list[ParsedInciso] = field(default_factory=list)
    has_unparsed_paragrafo: bool = False
    has_unparsed_inciso: bool = False
    has_truncation: bool = False
    has_ocr_noise: bool = False
    has_amendment_block: bool = False
    span: TextSpan | None = None
    closing_boundary_span: TextSpan | None = None


@dataclass
class ParsedArtigo:
    desig: int
    revogado: bool = False
    paragrafos: list[int] = field(default_factory=list)
    paragrafos_revogados: list[int] = field(default_factory=list)
    span: TextSpan | None = None
    paragrafo_spans: dict[int, TextSpan] = field(default_factory=dict)


@dataclass
class ParsedRemissao:
    target_tipo: str
    target_numero: str
    target_ano: int
    artigo: int  # 0 = whole norm
    paragrafo: int  # 0 = none
    snippet: str
    is_repeal_clause: bool = False
    span: TextSpan | None = None


@dataclass
class ParsedRemissaoDispositivo:
    modo: str  # "interna_explicita" | "nomeada"
    artigo: int
    paragrafo: int = 0  # 0 = none/caput, 1 = parágrafo único
    inciso: int = 0
    alinea: int = 0
    target_tipo: str = ""
    target_numero: str = ""
    target_ano: int = 0
    snippet: str = ""
    span: TextSpan | None = None
    clause_start: int = 0
    clause_end: int = 0


@dataclass
class ParsedRevogacao:
    target_tipo: str
    target_numero: str
    target_ano: int
    artigo: int  # 0 = whole norm
    snippet: str
    span: TextSpan | None = None
    clausula_inicio_provado: bool = True


@dataclass
class ParsedData:
    dia: int
    mes: int
    ano: int
    is_prazo: bool
    snippet: str
    span: TextSpan | None = None
    full_span: TextSpan | None = None


@dataclass
class ParsedRepeticao:
    palavra: str
    snippet: str
    span: TextSpan | None = None


@dataclass
class ParsedAlteracao:
    target_tipo: str
    target_numero: str
    target_ano: int
    snippet: str
    span: TextSpan | None = None


@dataclass
class ParsedCredito:
    declarado: int  # centavos
    parcelas: list[int]  # centavos
    snippet: str
    head_span: TextSpan | None = None
    parcela_spans: list[TextSpan] = field(default_factory=list)
    total_span: TextSpan | None = None
    block_span: TextSpan | None = None


@dataclass
class ParsedCreditoLegal:
    artigo: int
    eh_loa: bool
    eh_extraordinario: bool
    teto_centavos: int | None
    fonte: str  # "ausente" | "delegadaDecreto" | "dotacaoGenerica" | "art43Especificada"
    cobertura_centavos: int | None
    motivo: str
    snippet: str
    auth_span: TextSpan | None = None
    fonte_span: TextSpan | None = None


@dataclass
class ParsedNumeralPair:
    unidade: str  # "centavos" | "centesimos_percentuais"
    numerico: int
    por_extenso: int
    par_original: str
    snippet: str
    span: TextSpan | None = None
    moeda: str | None = None  # "BRL", "Cr$", "Cz$", "NCz$", "NCr$", "CR$" for currency; None for percent
    raw_currency: str | None = None


@dataclass
class ParsedArtigoAlterado:
    target_tipo: str
    target_numero: str
    target_ano: int
    artigo: int
    snippet: str


@dataclass
class ParsedAcaoDispositivo:
    op: str  # "altera" | "revoga"
    target_tipo: str
    target_numero: str
    target_ano: int
    dispositivo: str
    artigo: int = 0
    paragrafo: int = 0
    snippet: str = ""
    span: TextSpan | None = None


@dataclass
class ParsedFineRange:
    artigo: int
    paragrafo: int
    inciso: int
    min_value: int
    max_value: int
    unit: str
    raw_min: str
    raw_max: str
    raw_range: str
    clause_start: int
    clause_end: int
    range_start: int
    range_end: int
    start_line: int
    end_line: int
    offense_ref: dict | None = None
    liable_party: str | None = None
    qualifiers: list[str] = field(default_factory=list)
    revogado: bool = False
    snippet: str = ""


@dataclass
class ParsedVigenciaFixa:
    data_vigencia: int
    declara_retroatividade: bool
    clausula_snippet: str
    clausula_span: TextSpan | None = None
    data_assinatura_texto: int | None = None
    assinatura_snippet: str | None = None
    assinatura_span: TextSpan | None = None


@dataclass
class ParsedVinculacaoSalarioMinimo:
    artigo: int
    paragrafo: int
    multiplicador_bps: int
    snippet: str
    span: TextSpan


@dataclass
class ParsedAnexoRef:
    anexo_id: str
    span: TextSpan
    snippet: str
    artigo: int = 0


@dataclass
class ParsedDelegacaoDecreto:
    materia: str
    artigo: int
    paragrafo: int
    snippet: str
    span: TextSpan | None = None


@dataclass
class ParsedComandoAlteradorDivergente:
    art_comando: int
    art_transcrito: int
    texto_comando: str
    texto_transcrito: str
    snippet: str
    span: TextSpan


@dataclass
class ParsedNorma:
    artigos: list[ParsedArtigo] = field(default_factory=list)
    artigos_ordem: list[int] = field(default_factory=list)
    artigo_ocorrencias: list[ParsedArtigoOccurrence] = field(default_factory=list)
    artigos_ordem_spans: list[tuple[int, TextSpan]] = field(default_factory=list)
    remissoes: list[ParsedRemissao] = field(default_factory=list)
    remissoes_dispositivo: list[ParsedRemissaoDispositivo] = field(default_factory=list)
    revogacoes: list[ParsedRevogacao] = field(default_factory=list)
    alteracoes: list[ParsedAlteracao] = field(default_factory=list)
    artigos_alterados: list[ParsedArtigoAlterado] = field(default_factory=list)
    acoes_dispositivo: list[ParsedAcaoDispositivo] = field(default_factory=list)
    vigencia_modo: str = ""
    vigencia_data: str | None = None
    vigencia_dias: int | None = None
    vigencia_span: TextSpan | None = None
    comandos_alteradores_divergentes: list[ParsedComandoAlteradorDivergente] = field(default_factory=list)
    creditos_orcamentarios: list[ParsedCredito] = field(default_factory=list)
    creditos_legais: list[ParsedCreditoLegal] = field(default_factory=list)
    numerais: list[ParsedNumeralPair] = field(default_factory=list)
    faixas_multa: list[ParsedFineRange] = field(default_factory=list)
    vinculacoes_salario_minimo: list[ParsedVinculacaoSalarioMinimo] = field(default_factory=list)
    delegacoes_decreto: list[ParsedDelegacaoDecreto] = field(default_factory=list)
    clausula_revogacao_generica: str | None = None
    clausula_revogacao_generica_span: TextSpan | None = None
    vigencia_fixa: ParsedVigenciaFixa | None = None
    datas: list[ParsedData] = field(default_factory=list)
    repeticoes: list[ParsedRepeticao] = field(default_factory=list)
    anexos_referenciados: list[ParsedAnexoRef] = field(default_factory=list)
    anexos_presentes: list[str] = field(default_factory=list)
    fecho_completo_span: TextSpan | None = None
    has_separate_annex_download: bool = False
    has_trailing_content_after_signature: bool = False
    anexos_opacos: bool = False
    self_revogada: bool = False
    self_revogada_span: TextSpan | None = None
    self_revogada_ref: tuple[str, str, int] | None = None
    has_consolidated_history: bool = False
    has_duplicate_scan: bool = False
    has_closing_clause: bool = False
    closing_clause_span: TextSpan | None = None
    has_ocr_noise: bool = False
    has_unparsed_artigo: bool = False
    has_truncation: bool = False
    source_sha256: str = ""
    source_length: int = 0
    _source_text: str = field(default="", repr=False)
    _line_starts: list[int] = field(default_factory=list, repr=False)

    def slice_span(self, start: int, end: int) -> TextSpan | None:
        """Build an exact contiguous TextSpan over the parsed source text."""
        if not self._source_text or not (0 <= start < end <= len(self._source_text)):
            return None
        return _make_span(self._source_text, self._line_starts, start, end)


def _parse_scaled_amount(raw: str) -> int | None:
    """Parse a pt-BR number into a scaled integer (2 decimal places), rejecting malformed tokens."""
    cleaned = raw.strip()
    if not _VALID_SCALED_NUM.fullmatch(cleaned):
        return None
    return _ptbr_to_scaled_int(cleaned)


def _normalize_fine_unit(raw: str | None) -> str | None:
    if not raw:
        return None
    low = _strip_accents(raw.strip())
    if low == "r$":
        return "BRL"
    if low.startswith("ufm") or "unidade fiscal" in low or "unidades fiscais" in low:
        return "UFM"
    if low in ("vr", "vrs", "v.r.", "v.r", "v.r.s") or "valor de referencia" in low or "valores de referencia" in low:
        return "VR"
    return None


def _extract_offense_ref(clause_text: str) -> dict | None:
    """Extract a single unambiguous explicit offense provision reference from a clause."""
    if RE_OFFENSE_MULTI.search(clause_text):
        return None

    refs: list[dict] = []
    seen_keys: set[tuple] = set()

    for m in RE_OFFENSE_EXT.finditer(clause_text):
        pre = clause_text[max(0, m.start() - 25) : m.start()].lower()
        post = clause_text[m.end() : min(len(clause_text), m.end() + 25)].lower()
        if "federal" in pre or "estadual" in pre or "federal" in post or "estadual" in post:
            continue
        ano = _norm_year(m.group(10), m.group(11))
        if ano is None:
            continue
        art_desig = encode_artigo(int(m.group(1)), m.group(2))
        par_desig = 0
        if m.group(3):
            par_desig = encode_paragrafo(unico=True)
        elif m.group(4):
            par_desig = encode_paragrafo(int(m.group(4)), m.group(5))
        inc_desig = 0
        if m.group(6):
            if not RE_CANONICAL_ROMAN.fullmatch(m.group(6).upper()):
                continue
            inc_val = encode_inciso(m.group(6), m.group(7))
            if inc_val is None:
                continue
            inc_desig = inc_val
        ref = {
            "scope": "external",
            "target_tipo": _norm_tipo(m.group(8)),
            "target_numero": _norm_num(m.group(9)),
            "target_ano": ano,
            "artigo": art_desig,
            "paragrafo": par_desig,
            "inciso": inc_desig,
        }
        key = ("external", ref["target_tipo"], ref["target_numero"], ano, art_desig, par_desig, inc_desig)
        if key not in seen_keys:
            seen_keys.add(key)
            refs.append(ref)

    for m in RE_OFFENSE_SELF.finditer(clause_text):
        art_desig = encode_artigo(int(m.group(1)), m.group(2))
        par_desig = 0
        if m.group(3):
            par_desig = encode_paragrafo(unico=True)
        elif m.group(4):
            par_desig = encode_paragrafo(int(m.group(4)), m.group(5))
        inc_desig = 0
        if m.group(6):
            if not RE_CANONICAL_ROMAN.fullmatch(m.group(6).upper()):
                continue
            inc_val = encode_inciso(m.group(6), m.group(7))
            if inc_val is None:
                continue
            inc_desig = inc_val
        ref = {
            "scope": "self",
            "artigo": art_desig,
            "paragrafo": par_desig,
            "inciso": inc_desig,
        }
        key = ("self", art_desig, par_desig, inc_desig)
        if key not in seen_keys:
            seen_keys.add(key)
            refs.append(ref)

    return refs[0] if len(refs) == 1 else None


def _extract_liable_party(clause_text: str) -> str | None:
    """Extract a single unambiguous explicit liable party from a clause."""
    norm = _strip_accents(clause_text)
    found: list[str] = []
    for label, pat in _LIABLE_PARTY_PATTERNS:
        if label in ("pessoa_fisica", "pessoa_juridica") and "pessoa_fisica_ou_juridica" in found:
            continue
        if label == "responsavel" and "responsavel_tecnico" in found:
            continue
        if pat.search(norm):
            found.append(label)
    return found[0] if len(found) == 1 else None


def _extract_qualifiers(clause_text: str) -> list[str]:
    norm = _strip_accents(clause_text)
    return sorted({label for label, pat in _QUALIFIER_PATTERNS if pat.search(norm)})


def _extract_fine_ranges_from_clause(
    full_text: str,
    clause_start: int,
    clause_end: int,
    artigo: int,
    paragrafo: int,
    inciso: int,
    revogado: bool,
) -> list[ParsedFineRange]:
    clause_text = full_text[clause_start:clause_end]
    if "multa" not in clause_text.lower():
        return []
    if RE_FINE_INSTALLMENT.search(clause_text):
        return []

    raw_matches: list[tuple[int, int, re.Match[str], bool]] = []
    for m in RE_FINE_RANGE_CONN.finditer(clause_text):
        raw_matches.append((m.start(), m.end(), m, True))
    for m in RE_FINE_RANGE_MINMAX.finditer(clause_text):
        raw_matches.append((m.start(), m.end(), m, False))
    raw_matches.sort(key=lambda x: (x[0], -(x[1] - x[0])))

    results: list[ParsedFineRange] = []
    used_spans: list[tuple[int, int]] = []
    offense_ref = _extract_offense_ref(clause_text)
    liable_party = _extract_liable_party(clause_text)
    qualifiers = _extract_qualifiers(clause_text)
    clause_inactive = revogado or bool(RE_CLAUSE_INACTIVE.search(clause_text))

    for start_off, end_off, m, is_conn in raw_matches:
        if any(s < end_off and start_off < e for s, e in used_spans):
            continue
        if is_conn:
            prep = _strip_accents(m.group("prep"))
            conn = _strip_accents(m.group("conn"))
            if prep == "de" and conn not in ("a", "ate"):
                continue
            if prep == "entre" and conn != "e":
                continue

        pre1 = _normalize_fine_unit(m.group("pre1"))
        post1 = _normalize_fine_unit(m.group("post1"))
        pre2 = _normalize_fine_unit(m.group("pre2"))
        post2 = _normalize_fine_unit(m.group("post2"))

        # Reject mixed units on a single bound
        if (pre1 and post1) or (pre2 and post2):
            continue

        unit1 = pre1 or post1
        unit2 = pre2 or post2
        if unit1 and unit2:
            if unit1 != unit2:
                continue
            unit = unit1
        elif unit1 and not unit2:
            if unit1 != "BRL":
                continue
            unit = "BRL"
        elif unit2 and not unit1:
            if unit2 not in ("UFM", "VR"):
                continue
            unit = unit2
        else:
            continue

        # Reject bad trailing units/percentages/currency tokens right after bound 2
        if RE_FINE_BAD_TRAILING.match(clause_text[end_off : end_off + 35]):
            continue

        min_val = _parse_scaled_amount(m.group("num1"))
        max_val = _parse_scaled_amount(m.group("num2"))
        if min_val is None or max_val is None:
            continue

        b1_start = m.start("pre1") if m.group("pre1") else m.start("num1")
        b1_end = m.end("post1") if m.group("post1") else m.end("num1")
        b2_start = m.start("pre2") if m.group("pre2") else m.start("num2")
        b2_end = m.end("post2") if m.group("post2") else m.end("num2")

        range_start = clause_start + start_off
        range_end = clause_start + end_off
        start_line = full_text.count("\n", 0, range_start) + 1
        end_line = full_text.count("\n", 0, max(range_start, range_end - 1)) + 1

        used_spans.append((start_off, end_off))
        results.append(
            ParsedFineRange(
                artigo=artigo,
                paragrafo=paragrafo,
                inciso=inciso,
                min_value=min_val,
                max_value=max_val,
                unit=unit,
                raw_min=clause_text[b1_start:b1_end],
                raw_max=clause_text[b2_start:b2_end],
                raw_range=clause_text[start_off:end_off],
                clause_start=clause_start,
                clause_end=clause_end,
                range_start=range_start,
                range_end=range_end,
                start_line=start_line,
                end_line=end_line,
                offense_ref=offense_ref,
                liable_party=liable_party,
                qualifiers=qualifiers,
                revogado=clause_inactive,
                snippet=_snippet(full_text, range_start, range_end),
            )
        )

    return results


_RE_WRAPPED_PAR_REF = re.compile(r"\b(?:do|da|no|na|ao|pelo|pela|o|a|e|,)\s*$", re.IGNORECASE)
_RE_WRAPPED_CHILD_REF = re.compile(r"\b(?:do|da|no|na|ao|pelo|pela|inciso|al[íi]nea)\s*$", re.IGNORECASE)


def _is_wrapped_child_heading(text: str, pos: int, is_paragraph: bool = False) -> bool:
    """Return True when a candidate child heading at pos is quoted or wraps a mid-sentence reference."""
    line_start = text.rfind("\n", 0, pos) + 1
    prefix = text[line_start:pos]
    if '"' in prefix or "“" in prefix:
        return True
    prev_line = text[max(0, line_start - 40) : line_start].rstrip()
    pat = _RE_WRAPPED_PAR_REF if is_paragraph else _RE_WRAPPED_CHILD_REF
    return bool(pat.search(prev_line))


def _subclause_starts(text: str, seg_lo: int, seg_hi: int) -> list[int]:
    """Return accepted lower-subclause heading offsets in text[seg_lo:seg_hi]."""
    return [
        m.start()
        for m in RE_SUBCLAUSE_HEAD.finditer(text, seg_lo, seg_hi)
        if not _is_wrapped_child_heading(text, m.start())
    ]


def _split_subclauses(text: str, seg_lo: int, seg_hi: int) -> list[tuple[int, int]]:
    """Split a clause segment on lower subclause boundaries (alíneas/items) without joining across them."""
    sub_starts = _subclause_starts(text, seg_lo, seg_hi)
    if not sub_starts:
        return [(seg_lo, seg_hi)]
    slices: list[tuple[int, int]] = []
    if sub_starts[0] > seg_lo:
        slices.append((seg_lo, sub_starts[0]))
    for idx, s in enumerate(sub_starts):
        e = sub_starts[idx + 1] if idx + 1 < len(sub_starts) else seg_hi
        slices.append((s, e))
    return slices


def _canonical_unsuffixed_inciso_value(cm: re.Match[str]) -> int | None:
    if cm.group(2) is not None:
        return None
    roman = cm.group(1)
    if not is_canonical_roman(roman):
        return None
    desig = encode_inciso(roman, None)
    if desig is None or (desig % 100) != 0:
        return None
    return desig // 100


def _recover_mixed_case_incisos(
    own_body: str,
    child_events: list[tuple[int, str, re.Match[str]]],
) -> list[re.Match[str]]:
    """Recover mixed/lowercase Roman inciso typos bracketed by canonical uppercase anchors."""
    recovered: list[re.Match[str]] = []
    prev_inciso: re.Match[str] | None = None

    for ev_start, ev_kind, cm in child_events:
        if ev_kind in ("paragrafo", "bad_paragrafo"):
            prev_inciso = None
            continue
        if ev_kind != "inciso":
            continue

        if prev_inciso is not None:
            left_val = _canonical_unsuffixed_inciso_value(prev_inciso)
            right_val = _canonical_unsuffixed_inciso_value(cm)
            if left_val is not None and right_val is not None and 2 <= right_val - left_val <= 10:
                candidates: list[re.Match[str]] = []
                for rm in RE_INCISO_HEAD_MIXED_CASE.finditer(own_body, prev_inciso.end(), ev_start):
                    roman_raw = rm.group(1)
                    if roman_raw == roman_raw.upper() or roman_raw in _INCISO_AMBIGUOUS_PROSE:
                        continue
                    delim = rm.group(0)[-1]
                    if delim not in _INCISO_RECOVERY_DELIMS:
                        continue
                    if len(roman_raw) == 1 and delim not in _INCISO_DASH_DELIMS:
                        continue
                    if _is_wrapped_child_heading(own_body, rm.start()):
                        continue
                    candidates.append(rm)
                expected = [n * 100 for n in range(left_val + 1, right_val)]
                encoded = [encode_inciso(rm.group(1), rm.group(2)) for rm in candidates]
                if encoded == expected:
                    recovered.extend(candidates)

        prev_inciso = cm

    return recovered


def _extract_article_fine_ranges(
    full_text: str,
    art_base: int,
    own_body: str,
    art_desig: int,
    art_revogado: bool,
    par_spans: list[tuple[int, int, bool]],
    recovered_incisos: list[re.Match[str]] | None = None,
) -> list[ParsedFineRange]:
    """Split an article's own body into caput/paragraphs/incisos/subclauses and extract fine ranges."""
    ranges: list[ParsedFineRange] = []

    par_segments: list[tuple[int, int, int, bool]] = []
    if not par_spans:
        par_segments.append((0, len(own_body), 0, art_revogado))
    else:
        if par_spans[0][0] > 0:
            par_segments.append((0, par_spans[0][0], 0, art_revogado))
        for idx, (p_start, p_desig, p_rev) in enumerate(par_spans):
            p_end = par_spans[idx + 1][0] if idx + 1 < len(par_spans) else len(own_body)
            par_segments.append((p_start, p_end, p_desig, art_revogado or p_rev))

    for p_lo, p_hi, p_desig, p_rev in par_segments:
        inc_starts: list[tuple[int, int]] = []
        for im in RE_INCISO_HEAD.finditer(own_body, p_lo, p_hi):
            if _is_wrapped_child_heading(own_body, im.start()):
                continue
            roman = im.group(1).upper()
            if not RE_CANONICAL_ROMAN.fullmatch(roman):
                continue
            idesig = encode_inciso(roman, im.group(2))
            if idesig is None:
                continue
            inc_starts.append((im.start(), idesig))
        if recovered_incisos:
            for rm in recovered_incisos:
                if p_lo <= rm.start() < p_hi:
                    idesig = encode_inciso(rm.group(1).upper(), rm.group(2))
                    if idesig is not None:
                        inc_starts.append((rm.start(), idesig))
            inc_starts.sort(key=lambda item: item[0])

        inc_segments: list[tuple[int, int, int, bool]] = []
        if not inc_starts:
            inc_segments.append((p_lo, p_hi, 0, p_rev))
        else:
            if inc_starts[0][0] > p_lo:
                inc_segments.append((p_lo, inc_starts[0][0], 0, p_rev))
            for idx, (i_start, i_desig) in enumerate(inc_starts):
                i_end = inc_starts[idx + 1][0] if idx + 1 < len(inc_starts) else p_hi
                sub_starts = _subclause_starts(own_body, i_start, i_end)
                i_head_end = sub_starts[0] if sub_starts else i_end
                i_win = own_body[i_start : min(i_head_end, i_start + 160)]
                i_rev = bool(RE_CLAUSE_INACTIVE.search(i_win))
                inc_segments.append((i_start, i_end, i_desig, p_rev or i_rev))

        for i_lo, i_hi, i_desig, i_rev in inc_segments:
            for sub_lo, sub_hi in _split_subclauses(own_body, i_lo, i_hi):
                ranges.extend(
                    _extract_fine_ranges_from_clause(
                        full_text=full_text,
                        clause_start=art_base + sub_lo,
                        clause_end=art_base + sub_hi,
                        artigo=art_desig,
                        paragrafo=p_desig,
                        inciso=i_desig,
                        revogado=i_rev,
                    )
                )

    return ranges


_CLAUSE_ABBREVS = frozenset(
    ("art", "arts", "n", "no", "nos", "inc", "par", "lc", "lo", "fl", "fls", "p", "etc", "obs", "ex", "cf", "nro", "num")
)
_RE_LEADING_ARTICLE_HEADING = re.compile(
    r"^[ \t]*art(?:igo)?\.?\s*\d{1,4}(?:\s*[º°o])?(?:\s*-\s*[A-Z])?\s*(?:[-–—.]\s*)?",
    re.IGNORECASE,
)
_RE_CLAUSE_BOUNDARY_LINE = re.compile(
    r"^[ \t]*(?:"
    r"art(?:igo)?\.?\s*\d|"
    r"§\s*\d|"
    r"par[áa]grafo\s+[úu]nico\b|"
    r"[IVXLCDM]{1,10}(?:-[A-Z])?[ \t]*(?:[-–—]|\.|(?:\)))(?=\s|$)|"
    r"[a-z](?:-[A-Z])?\)(?=\s|$)|"
    r"['\".,;:|\-`]*\s*(?:gabinete\s+do\s+prefeito|pa[çc]o\s+municipal|sala\s+das\s+sess[õo]es)\b"
    r")",
    re.IGNORECASE,
)


def _is_sentence_dot(text: str, pos: int) -> bool:
    """Return True if text[pos] == '.' is a sentence terminator rather than a thousands or abbrev dot."""
    if pos + 1 < len(text) and text[pos + 1].isdigit():
        return False
    word_start = pos
    while word_start > 0 and text[word_start - 1].isalpha():
        word_start -= 1
    if word_start < pos and text[word_start:pos].lower() in _CLAUSE_ABBREVS:
        return False
    return True


_CLOSING_QUOTES = frozenset(('"', "”", "»", "’", "'"))


_AMBIGUOUS_QUOTES = frozenset(('"', "“", "”", "‘"))


def _inside_unclosed_quote(text: str, pos: int) -> bool:
    """Return True if ``pos`` is inside an unclosed guillemet or preceded by an ambiguous quote.

    Guillemets (``«``/``»``) have distinct opening and closing glyphs and do not double as
    apostrophes, arcminute marks, or inch marks, so balanced guillemet pairs in prior articles do
    not block later repeals (unmatched ``«`` or ``»`` still fail closed). Double and single quote
    glyphs (``"``, ``“``, ``”``, ``‘``, ``’``, ``'``) are ambiguous with inch/arcsecond marks,
    arcminute marks, and trailing apostrophes, so any occurrence before ``pos`` fails closed
    (ignoring only intra-word apostrophes with letters on both sides).
    """
    guillemet = 0
    prefix = text[:pos]
    for i, ch in enumerate(prefix):
        if ch == "«":
            guillemet += 1
        elif ch == "»":
            if guillemet == 0:
                return True
            guillemet -= 1
        elif ch in _AMBIGUOUS_QUOTES:
            return True
        elif ch in ("'", "’"):
            if not (i > 0 and i + 1 < len(prefix) and prefix[i - 1].isalpha() and prefix[i + 1].isalpha()):
                return True
    return guillemet > 0


def _find_operative_clause_start(text: str, match_start: int, max_scan: int = 400) -> tuple[int, bool]:
    """Scan backward from a repeal verb to an unquoted top-level ``Art.`` heading at line start.

    Returns ``(start_offset, boundary_proven)``. Only a top-level article heading outside any open
    quotation proves an independent operative start; child provisions (``§``, ``Parágrafo único``,
    incisos, alíneas), bare sentence periods, and unheaded prose fail closed so governing parent
    conditions, quoted proposals, and preceding negations are never clipped.
    """
    floor = max(0, match_start - max_scan)
    pos = match_start - 1
    while pos >= floor:
        ch = text[pos]
        if ch == "\n" or pos == floor:
            line_start = pos + 1 if ch == "\n" else pos
            if line_start == 0 or text[line_start - 1] == "\n":
                m_head = _RE_LEADING_ARTICLE_HEADING.match(text[line_start:match_start])
                if m_head:
                    start = line_start + m_head.end()
                    while start < match_start and text[start].isspace():
                        start += 1
                    return start, not _inside_unclosed_quote(text, line_start)
        pos -= 1
    start = floor
    while start < match_start and text[start].isspace():
        start += 1
    return start, False


def _extend_operative_clause_end(text: str, match_end: int, max_scan: int = 400) -> int:
    """Extend a repeal match end to the end of its operative clause so qualifiers are never clipped."""
    limit = min(len(text), match_end + max_scan)
    pos = match_end
    while pos < limit:
        ch = text[pos]
        if ch == ";":
            return pos + 1
        if ch == "." and _is_sentence_dot(text, pos):
            return pos + 1
        if ch == "\n":
            nxt = pos + 1
            while nxt < limit and text[nxt] in (" ", "\t", "\r"):
                nxt += 1
            if nxt >= limit or text[nxt] == "\n":
                break
            line_end = text.find("\n", nxt, limit)
            next_line = text[nxt : line_end if line_end != -1 else limit]
            if _RE_CLAUSE_BOUNDARY_LINE.match(next_line):
                break
        pos += 1
    while pos > match_end and text[pos - 1].isspace():
        pos -= 1
    return pos


def _article_at_offset(artigos_ordem_spans: list[tuple[int, TextSpan]], offset: int) -> int:
    artigo = 0
    for desig, sp in artigos_ordem_spans:
        if sp.inicio <= offset:
            artigo = desig
        else:
            break
    return artigo


def _extract_clean_coverage_centavos(cov_block: str) -> int | None:
    """Return verified coverage total in centavos from an Art. 3º coverage block, or None if
    OCR corruption or unparsed resource modalities make the sum unreliable."""
    if RE_OCR_CORRUPT_BRL.search(cov_block):
        return None
    # Reject OCR-broken decimal spaces ("R$ 585.269, 97") or comma thousands ("R$ 51,338,00")
    if re.search(r"R\$\s*\d[\d.]*,\s+\d|R\$\s*\d+(?:,\d{3})+,\d{2}", cov_block):
        return None
    has_dotacao_code = bool(RE_DOTACAO_CODE_ANY.search(cov_block))
    if has_dotacao_code:
        # Reject blocks that also cite non-table art. 43 modalities (superávit/excesso/operação)
        # alongside a reduction table so we never compare only a partial source against the ceiling.
        if re.search(
            r"\b(?:super[áa]vit\s+financeiro|excesso\s+de\s+arrecada[çc][ãa]o|opera[çc][õo]es?\s+de\s+cr[ée]dito)\b",
            cov_block,
            re.IGNORECASE,
        ):
            return None
        leaves = list(RE_DOTACAO_LEAF.finditer(cov_block))
        if not leaves:
            return None
        # Every line with a 3.x.xx / 4.x.xx leaf code must have a clean R$ amount
        leaf_sum = 0
        for lm in leaves:
            vals = RE_BRL_VAL.findall(lm.group(0))
            if len(vals) != 1:
                return None
            leaf_sum += _ptbr_to_scaled_int(vals[0])
        tm = RE_TOTAL_LINE.search(cov_block)
        expected_brl_count = len(leaves) + (1 if tm is not None else 0)
        all_brl_vals = RE_BRL_VAL.findall(cov_block)
        if len(all_brl_vals) != expected_brl_count:
            return None
        if tm is not None:
            total_val = _ptbr_to_scaled_int(tm.group(1))
            # Require the explicit TOTAL line to equal the leaf sum so OCR-dropped rows never pass
            if total_val != leaf_sum:
                return None
            return total_val
        # Reject if any formatted amount in cov_block exceeds leaf_sum (e.g. OCR-garbled TOTAL line)
        for num_str in re.findall(r"\b(\d{1,3}(?:\.\d{3})*,\d{2})\b", cov_block):
            if _ptbr_to_scaled_int(num_str) > leaf_sum:
                return None
        # Without a TOTAL line, verify no dotação line failed RE_DOTACAO_LEAF or lacked R$
        for line in cov_block.splitlines():
            if RE_DOTACAO_CODE_ANY.search(line):
                # Skip group headers like 3.0.00.00.0000 / 3.3.00.00.0000 / 3.3.90.00.0000
                if re.search(r"\b[34]\.\d\.\d{2}\.00\b", line):
                    continue
                if len(RE_BRL_VAL.findall(line)) != 1:
                    return None
        return leaf_sum if leaf_sum > 0 else None

    # Scalar coverage (no dotação table): require clean R$ values and no unpriced extra incisos
    vals = [_ptbr_to_scaled_int(v) for v in RE_BRL_VAL.findall(cov_block)]
    if not vals:
        return None
    tm = RE_TOTAL_LINE.search(cov_block)
    if tm is not None:
        return _ptbr_to_scaled_int(tm.group(1))
    # If there are numbered incisos (I -, II -), require every inciso line to have an R$ amount
    inciso_lines = [ln for ln in cov_block.splitlines() if re.match(r"^\s*[IVX]+\s*[-–—.)]", ln)]
    if inciso_lines and len(vals) < len(inciso_lines):
        return None
    total = sum(vals)
    return total if total > 0 else None


RE_COV_ART_REF_GROUP = re.compile(
    r"\bart(?:igo)?s?\.?\s*(\d+(?:\s*(?:º|°|o)?\s*(?:,|e)\s*\d+)*)",
    re.IGNORECASE,
)


def _coverage_referenced_articles(cov_header: str) -> set[int]:
    """Return article numbers explicitly referenced in a coverage clause header,
    ignoring external law citations such as 'art. 43, § 1º, da Lei 4.320/1964'."""
    refs: set[int] = set()
    for rm in RE_COV_ART_REF_GROUP.finditer(cov_header):
        tail = cov_header[rm.end() : rm.end() + 55]
        if re.search(r"da\s+lei\b|4\.320|constitui", tail, re.IGNORECASE):
            continue
        for num in re.findall(r"\d+", rm.group(1)):
            refs.add(int(num))
    return refs


def _find_attributed_coverage(
    body_text: str,
    auth_start: int,
    next_auth_art_start: int,
    artigo: int,
    auth_articles: set[int],
) -> tuple[int, int, str] | None:
    """Locate the coverage block attributable to the credit authorized at auth_start."""
    multi_credit = len(auth_articles) > 1
    art_num = artigo // 100 if artigo >= 100 else artigo
    auth_art_nums = {a // 100 if a >= 100 else a for a in auth_articles if a != 0}

    def _cov_slice(abs_start: int) -> tuple[int, int, str]:
        cov_next_art = RE_ARTIGO_HEAD.search(body_text, abs_start + 10)
        abs_end = min(
            cov_next_art.start() if cov_next_art else len(body_text),
            abs_start + 6000,
        )
        return abs_start, abs_end, body_text[abs_start:abs_end]

    for cm in RE_COBERTURA_HEAD.finditer(body_text, auth_start, next_auth_art_start):
        abs_start, abs_end, cov_block = _cov_slice(cm.start())
        header = cov_block[:240]
        ref_arts = _coverage_referenced_articles(header)
        if ref_arts:
            ref_auth = ref_arts & auth_art_nums
            if multi_credit:
                if art_num != 0 and ref_auth == {art_num}:
                    return abs_start, abs_end, cov_block
                continue
            if ref_auth and art_num != 0 and art_num not in ref_auth:
                continue
            return abs_start, abs_end, cov_block
        if multi_credit and re.search(r"\bdos\s+cr[ée]ditos\b", header, re.IGNORECASE):
            continue
        return abs_start, abs_end, cov_block

    if next_auth_art_start < len(body_text) and art_num != 0:
        for cm in RE_COBERTURA_HEAD.finditer(body_text, next_auth_art_start):
            abs_start, abs_end, cov_block = _cov_slice(cm.start())
            ref_arts = _coverage_referenced_articles(cov_block[:240])
            if (ref_arts & auth_art_nums) == {art_num} and len(ref_arts) == 1:
                return abs_start, abs_end, cov_block

    return None


_ACAO_TARGET_LAW_RE = re.compile(
    r"\b(Lei\s+Complementar(?:\s+Municipal)?|Lei\s+Municipal|Lei\s+Ordin[áa]ria|Lei)\s+"
    r"(?:n[º°o\.]*\s*)?(\d{1,5}(?:\.\d{3})?)"
    r"(?:\s*/\s*(\d{2,4})|\s*,?\s*de\s+(?:\d{1,2}\s+de\s+[a-zçáéíóúâêôãõ]+\s+de\s+)?(\d{4}))",
    re.IGNORECASE,
)

_ACAO_PASSIVE_PRE_RE = re.compile(
    r"(?:pel[oa]|conforme|nos\s+termos\s+d[oa]|previst[oa]s?\s+n[oa]|constante\s+d[oa]|"
    r"estabelecid[oa]s?\s+n[oa]|dispost[oa]\s+n[oa])\s+(?:a\s+|o\s+)?$",
    re.IGNORECASE,
)

_ACAO_VERB_RE = re.compile(
    r"(?P<revoga>\b(?:ficam?\s+revogad[oa]s?|revogam?-se|revogando-se|revoga(?:m)?)\b(?!\s+pel[oa]\b))"
    r"|(?P<altera>\b(?:ficam?\s+(?:alterad[oa]s?|modificad[oa]s?|acresc(?:id[oa]s?|entad[oa]s?)|inclu[íi]d[oa]s?)"
    r"|altera(?:m)?|modifica(?:m)?|acrescenta(?:m)?|inclui(?:em)?|d[áa]\s+nova\s+reda[çc][ãa]o\s+a(?:o|s)?)\b"
    r"(?!\s+pel[oa]\b))",
    re.IGNORECASE,
)

_ACAO_PASSA_VIGORAR_RE = re.compile(r"\bpassa(?:m)?\s+a\s+vigorar\b", re.IGNORECASE)
_ACAO_PLURAL_ART_RE = re.compile(r"\b(?:arts\.|artigos)\b", re.IGNORECASE)
_ACAO_SINGLE_ART_RE = re.compile(
    r"\bart(?:igo)?\.?\s*(\d{1,4})(?:\s*[º°o])?(?:\s*-\s*([A-Z]))?\b",
    re.IGNORECASE,
)
_ACAO_PAR_KEYWORD_RE = re.compile(r"\bpar[áa]grafos?\b|§", re.IGNORECASE)
_ACAO_PAR_PLURAL_RE = re.compile(r"\bpar[áa]grafos\b|§§", re.IGNORECASE)
_ACAO_INC_KEYWORD_RE = re.compile(r"\bincisos?\b", re.IGNORECASE)
_ACAO_INC_PLURAL_RE = re.compile(r"\bincisos\b", re.IGNORECASE)
_ACAO_AL_KEYWORD_RE = re.compile(r"\bal[íi]neas?\b", re.IGNORECASE)
_ACAO_AL_PLURAL_RE = re.compile(r"\bal[íi]neas\b", re.IGNORECASE)
_ACAO_ITEM_KEYWORD_RE = re.compile(r"\b(?:itens|item)\b", re.IGNORECASE)
_ACAO_ITEM_PLURAL_RE = re.compile(r"\bitens\b", re.IGNORECASE)
_ACAO_DIV_PLURAL_RE = re.compile(
    r"\b(?:livros|t[íi]tulos|cap[íi]tulos|se[çc][õo]es|subse[çc][õo]es)\b",
    re.IGNORECASE,
)
_ACAO_CAPUT_RE = re.compile(r"\bcaput\b", re.IGNORECASE)
_ACAO_PAR_UNICO_RE = re.compile(r"\bpar[áa]grafo\s+[úu]nico\b", re.IGNORECASE)
_ACAO_PAR_NUM_RE = re.compile(
    r"(?:§|par[áa]grafo)\s*(\d{1,3})(?:\s*[º°o])?(?:\s*-\s*([A-Z]))?\b",
    re.IGNORECASE,
)
_ACAO_INCISO_RE = re.compile(r"\binciso\s+([IVXLCDMl|]+)(?:\s*-\s*([A-Z]))?\b", re.IGNORECASE)
_ACAO_ALINEA_RE = re.compile(r'\bal[íi]nea\s+["“\']?([a-z])["”\']?\)?\b', re.IGNORECASE)
_ACAO_ITEM_RE = re.compile(r"\bitem\s+(\d+)(?:\s*-\s*([A-Z]))?\b", re.IGNORECASE)

_ORDINAL_DIV_MAP = {
    "primeiro": "1",
    "segundo": "2",
    "terceiro": "3",
    "quarto": "4",
    "quinto": "5",
    "sexto": "6",
    "setimo": "7",
    "oitavo": "8",
    "nono": "9",
    "decimo": "10",
}

_ACAO_DIV_PARTS = (
    ("livro", re.compile(r"\blivro\s+(primeiro|segundo|terceiro|quarto|quinto|sexto|s[eé]timo|oitavo|nono|d[eé]cimo|[IVXLCDMl|]+|\d+)\b", re.IGNORECASE)),
    ("titulo", re.compile(r"\bt[íi]tulo\s+([IVXLCDMl|]+|\d+)\b", re.IGNORECASE)),
    ("capitulo", re.compile(r"\bcap[íi]tulo\s+([IVXLCDMl|]+|\d+)\b", re.IGNORECASE)),
    ("secao", re.compile(r"\bse[çc][ãa]o\s+([IVXLCDMl|]+|\d+)\b", re.IGNORECASE)),
    ("subsecao", re.compile(r"\bsubse[çc][ãa]o\s+([IVXLCDMl|]+|\d+)\b", re.IGNORECASE)),
)


def _norm_roman_ocr(token: str) -> str | None:
    """Normalize a Roman numeral or Arabic number, fixing common OCR l/| -> I confusions."""
    raw = _strip_accents(token.strip()).lower()
    if raw in _ORDINAL_DIV_MAP:
        return _ORDINAL_DIV_MAP[raw]
    if raw.isdigit():
        return str(int(raw))
    fixed = token.strip().replace("l", "I").replace("|", "I").upper()
    if re.fullmatch(r"[IVXLCDM]+", fixed):
        return fixed
    return None


def _parse_dispositivo_canonico(dev_text: str) -> tuple[str, int, int] | None:
    """Parse a concrete target device at its exact structural level.

    Returns (canonical_dispositivo, artigo_desig, paragrafo_desig) or None.
    Never collapses a sub-article target (caput/parágrafo/inciso/alínea/item)
    onto the bare article key.
    """
    clean = re.sub(r"\s+", " ", dev_text).strip()
    if not clean:
        return None

    # Article or sub-article target
    if _ACAO_PLURAL_ART_RE.search(clean):
        return None
    art_matches = list(_ACAO_SINGLE_ART_RE.finditer(clean))
    if len(art_matches) == 1:
        am = art_matches[0]
        art_num = int(am.group(1))
        art_suf = (am.group(2) or "").upper()
        art_desig = encode_artigo(art_num, art_suf)
        base = f"art.{art_num}" + (f"-{art_suf}" if art_suf else "")

        parts = [base]
        par_desig = 0

        if _ACAO_CAPUT_RE.search(clean):
            parts.append("caput")

        # Paragraph level: reject plural/multiple/unresolved paragraph references
        if _ACAO_PAR_KEYWORD_RE.search(clean):
            if _ACAO_PAR_PLURAL_RE.search(clean):
                return None
            par_unicos = list(_ACAO_PAR_UNICO_RE.finditer(clean))
            par_nums = list(_ACAO_PAR_NUM_RE.finditer(clean))
            if len(par_unicos) + len(par_nums) != 1:
                return None
            if par_unicos:
                parts.append("par.unico")
                par_desig = encode_paragrafo(unico=True)
            else:
                pm = par_nums[0]
                p_num = int(pm.group(1))
                p_suf = (pm.group(2) or "").upper()
                par_desig = encode_paragrafo(p_num, p_suf)
                parts.append(f"par.{p_num}" + (f"-{p_suf}" if p_suf else ""))

        # Inciso level: reject plural/multiple/unresolved inciso references
        if _ACAO_INC_KEYWORD_RE.search(clean):
            if _ACAO_INC_PLURAL_RE.search(clean):
                return None
            inc_matches = list(_ACAO_INCISO_RE.finditer(clean))
            if len(inc_matches) != 1:
                return None
            im = inc_matches[0]
            roman = _norm_roman_ocr(im.group(1))
            if roman is None:
                return None
            i_suf = (im.group(2) or "").upper()
            parts.append(f"inc.{roman}" + (f"-{i_suf}" if i_suf else ""))

        # Alínea level: reject plural/multiple/unresolved alínea references
        if _ACAO_AL_KEYWORD_RE.search(clean):
            if _ACAO_AL_PLURAL_RE.search(clean):
                return None
            al_matches = list(_ACAO_ALINEA_RE.finditer(clean))
            if len(al_matches) != 1:
                return None
            parts.append(f"al.{al_matches[0].group(1).lower()}")

        # Item level: reject plural/multiple/unresolved item references
        if _ACAO_ITEM_KEYWORD_RE.search(clean):
            if _ACAO_ITEM_PLURAL_RE.search(clean):
                return None
            it_matches = list(_ACAO_ITEM_RE.finditer(clean))
            if len(it_matches) != 1:
                return None
            itm = it_matches[0]
            it_suf = (itm.group(2) or "").upper()
            parts.append(f"item.{int(itm.group(1))}" + (f"-{it_suf}" if it_suf else ""))

        return ":".join(parts), art_desig, par_desig
    if len(art_matches) > 1:
        return None

    # Structural division target (Livro / Título / Capítulo / Seção / Subseção)
    if _ACAO_DIV_PLURAL_RE.search(clean):
        return None
    div_parts: list[str] = []
    for label, rx in _ACAO_DIV_PARTS:
        dms = list(rx.finditer(clean))
        if len(dms) > 1:
            return None
        if len(dms) == 1:
            norm = _norm_roman_ocr(dms[0].group(1))
            if norm is None:
                return None
            div_parts.append(f"{label}.{norm}")
    if div_parts:
        return ":".join(div_parts), 0, 0

    return None


def _extract_creditos_adicionais_legais(
    text: str,
    body_text: str,
    line_starts: list[int],
    artigos_ordem_spans: list[tuple[int, TextSpan]],
) -> list[ParsedCreditoLegal]:
    """Extract additional budget credit authorizations violating CF/88 art. 167, V/VII
    or Lei 4.320/1964 art. 43, § 1º (unlimited credit, missing/delegated/generic source,
    or insufficient declared coverage)."""
    first_art_m = RE_ARTIGO_HEAD.search(body_text)
    preamble = body_text[: first_art_m.start()] if first_art_m else body_text[:1500]
    if RE_LOA_OR_BUDGET_LAW.search(preamble):
        return []

    auth_entries: list[tuple[re.Match[str], int, int]] = []
    for m in RE_CREDITO_LEGAL_AUTH.finditer(body_text):
        # Skip non-operative prohibitions or quoted amendments
        ctx_before = body_text[max(0, m.start() - 120) : m.start()]
        if RE_CREDITO_PROIBICAO_CTX.search(ctx_before):
            continue
        if re.search(r'["“][^"”]{0,80}$', ctx_before):
            continue

        # Locate enclosing article bounds
        next_art_m = RE_ARTIGO_HEAD.search(body_text, m.end())
        art_end = min(next_art_m.start() if next_art_m else len(body_text), m.end() + 1200)
        art_start = max(0, m.start() - 160)
        prev_art_matches = list(RE_ARTIGO_HEAD.finditer(body_text, art_start, m.start()))
        if prev_art_matches:
            art_start = prev_art_matches[-1].start()
        auth_entries.append((m, art_start, art_end))

    results: list[ParsedCreditoLegal] = []
    seen_articles: set[int] = set()
    auth_articles = {_article_at_offset(artigos_ordem_spans, m.start()) for m, _, _ in auth_entries}

    for idx, (m, art_start, art_end) in enumerate(auth_entries):
        art_clause = body_text[art_start:art_end]

        artigo = _article_at_offset(artigos_ordem_spans, m.start())
        if artigo in seen_articles and artigo != 0:
            continue

        # Guardrail: exclude créditos extraordinários (CF/88 art. 167, § 3º)
        if RE_CREDITO_EXTRAORDINARIO_CTX.search(art_clause):
            continue

        # Guardrail: exclude authorizations bounded by LOA percentage/limit
        if RE_CREDITO_LOA_LIMIT_CTX.search(art_clause):
            continue

        # Extract monetary ceiling (tetoCentavos)
        teto_centavos: int | None = None
        has_bound_ref = False
        cur_m = RE_CREDITO_CURRENCY_VAL.search(body_text[m.start() : art_end])
        if cur_m:
            val = _ptbr_to_scaled_int(cur_m.group(1))
            if val > 0:
                teto_centavos = val
        else:
            ocr_m = RE_CREDITO_OCR_TETO_VAL.search(body_text[m.start() : art_end])
            if ocr_m:
                val = _ptbr_to_scaled_int(ocr_m.group(1))
                if val > 0:
                    teto_centavos = val
            elif RE_CREDITO_VALUE_REF.search(art_clause):
                has_bound_ref = True

        # Bound local source search at the next credit authorization article
        next_auth_art_start = len(body_text)
        for _, other_art_start, _ in auth_entries[idx + 1 :]:
            if other_art_start > art_start:
                next_auth_art_start = other_art_start
                break

        local_after = body_text[m.start() : next_auth_art_start]
        after_text = body_text[m.start() :]
        attributed = _find_attributed_coverage(
            body_text, m.start(), next_auth_art_start, artigo, auth_articles
        )
        source_chunks: list[tuple[int, str]] = [(m.start(), local_after)]
        if attributed is not None and attributed[0] >= next_auth_art_start:
            source_chunks.append((attributed[0], attributed[2]))
        has_source_dotacao = any(RE_DOTACAO_CODE_ANY.search(chunk) for _, chunk in source_chunks)

        def _search_source(pat: re.Pattern[str]) -> tuple[int, re.Match[str]] | None:
            for base_off, chunk in source_chunks:
                hit = pat.search(chunk)
                if hit is not None:
                    return base_off, hit
            return None

        fonte: str | None = None
        cobertura_centavos: int | None = None
        fonte_span: TextSpan | None = None
        motivo = ""

        # 1) Delegation of dotação reduction choice to Decreto
        del_hit = _search_source(RE_CREDITO_DELEGADA_DECRETO)
        if del_hit is not None and not has_source_dotacao:
            del_base, del_m = del_hit
            fonte = "delegadaDecreto"
            fonte_span = _make_span(
                text, line_starts, del_base + del_m.start(), del_base + del_m.end()
            )
            motivo = (
                "Delega integralmente a Decreto a indicação da dotação orçamentária a reduzir "
                "(viola CF/88, art. 167, V e Lei Federal nº 4.320/1964, art. 43, § 1º)"
            )
        # 2) Valid art. 43 modality (check for insufficient declared coverage)
        elif _search_source(RE_CREDITO_ART43_MODALIDADE) is not None or has_source_dotacao:
            fonte = "art43Especificada"
            if teto_centavos is not None:
                if attributed is not None:
                    cov_abs_start, cov_abs_end, cov_block = attributed
                    cov_val = _extract_clean_coverage_centavos(cov_block)
                    if cov_val is not None and cov_val < teto_centavos:
                        cobertura_centavos = cov_val
                        fonte_span = _make_span(
                            text, line_starts, cov_abs_start, min(cov_abs_end, cov_abs_start + 300)
                        )
                        motivo = (
                            "Cobertura orçamentária indicada no art. 43 é inferior ao crédito "
                            "adicional autorizado (viola CF/88, art. 167, V e Lei 4.320/1964, art. 43)"
                        )
            elif not has_bound_ref:
                # Unlimited credit even though an art. 43 source is mentioned
                motivo = (
                    "Autoriza abertura de crédito adicional sem limite monetário "
                    "(crédito ilimitado, viola CF/88, art. 167, VII)"
                )
        # 3) Generic dotação ("dotações da secretaria ...") without art. 43 modality or dotação code
        elif (gen_hit := _search_source(RE_CREDITO_DOTACAO_GENERICA)) is not None:
            gen_base, gen_m = gen_hit
            fonte = "dotacaoGenerica"
            fonte_span = _make_span(
                text, line_starts, gen_base + gen_m.start(), gen_base + gen_m.end()
            )
            if teto_centavos is None and not has_bound_ref:
                motivo = (
                    "Autoriza crédito adicional sem teto monetário (CF/88, art. 167, VII) "
                    "e indica genericamente dotações sem modalidade do art. 43 da Lei 4.320/1964 (CF/88, art. 167, V)"
                )
            else:
                motivo = (
                    "Indica genericamente dotações sem especificar dotação anulada ou modalidade "
                    "do art. 43 da Lei 4.320/1964 (CF/88, art. 167, V)"
                )
        # 4) Completely absent funding source (verified to EOF so shared later clauses abstain)
        elif not RE_CREDITO_ANY_SOURCE_WORD.search(after_text):
            fonte = "ausente"
            if teto_centavos is None and not has_bound_ref:
                motivo = (
                    "Autoriza abertura de crédito adicional sem limite monetário (CF/88, art. 167, VII) "
                    "e sem indicação de fonte de recursos do art. 43 da Lei 4.320/1964 (CF/88, art. 167, V)"
                )
            else:
                motivo = (
                    "Autoriza abertura de crédito adicional sem indicação de fonte de recursos "
                    "do art. 43 da Lei 4.320/1964 (CF/88, art. 167, V)"
                )

        if fonte is None:
            continue
        # Only emit when actually illegal under creditoIlegal
        if fonte == "art43Especificada":
            if teto_centavos is not None and cobertura_centavos is None:
                continue
            if teto_centavos is None and has_bound_ref:
                continue

        # If bounded by reference only (no literal centavos), don't pretend teto is None
        if teto_centavos is None and has_bound_ref:
            continue

        auth_end = min(art_end, m.end() + 220)
        # Trim auth span at end of sentence
        dot_pos = body_text.find(".", m.end(), auth_end)
        if dot_pos != -1:
            auth_end = dot_pos + 1
        auth_span = _make_span(text, line_starts, art_start, auth_end)
        seen_articles.add(artigo)
        results.append(
            ParsedCreditoLegal(
                artigo=artigo,
                eh_loa=False,
                eh_extraordinario=False,
                teto_centavos=teto_centavos,
                fonte=fonte,
                cobertura_centavos=cobertura_centavos,
                motivo=motivo,
                snippet=_snippet(body_text, art_start, auth_end),
                auth_span=auth_span,
                fonte_span=fonte_span,
            )
        )

    return results


_VIGENCIA_HEAD_RE = re.compile(
    r"\besta\s+lei(?:\s+(?:complementar|municipal|ordin[áa]ria))?\s+entra(?:r[áa])?\s+em\s+vigor\b",
    re.IGNORECASE,
)
_VIGENCIA_QUALIFIER_RE = re.compile(
    r"\b(?:produzindo\s+efeitos|com\s+efeitos|retroagindo|ressalvad[oa]s?|exceto|salvo|"
    r"quanto\s+a(?:o|s)?|para\s+os|exerc[íi]cio\s+seguinte)\b",
    re.IGNORECASE,
)
_VIGENCIA_DATA_EXTENSO_RE = re.compile(
    r"\b(?:a\s+partir\s+de|em)\s+(\d{1,2})\s*[º°o]?\s+de\s+([a-zçáéíóúâêôãõ]+)\s+de\s+(\d{4})\b",
    re.IGNORECASE,
)
_VIGENCIA_DATA_NUM_RE = re.compile(
    r"\b(?:a\s+partir\s+de|em)\s+(\d{1,2})/(\d{1,2})/(\d{4})\b",
    re.IGNORECASE,
)
_VIGENCIA_DIAS_RE = re.compile(
    r"\b(?:decorridos|ap[óo]s)\s+(\d{1,3})\s*(?:\([^)]*\))?\s*dias\s+(?:de\s+sua|da(?:\s+data\s+de\s+sua)?)\s+publica[çc][ãa]o\b",
    re.IGNORECASE,
)
_VIGENCIA_NA_PUB_RE = re.compile(
    r"\bna\s+data\s+de\s+sua\s+publica[çc][ãa]o\b",
    re.IGNORECASE,
)


def _extract_vigencia_clause(
    body_text: str,
    full_text: str,
    line_starts: list[int],
    enacting_start: int,
) -> tuple[str, str | None, int | None, TextSpan | None]:
    """Extract an unambiguous operative commencement clause from enacting text.

    Returns (modo, data_iso, dias, span). Returns ("", None, None, None) when
    commencement is absent, ambiguous, split across multiple clauses, or qualified.
    """
    if enacting_start >= len(body_text):
        return "", None, None, None

    matches = list(_VIGENCIA_HEAD_RE.finditer(body_text, enacting_start))
    if len(matches) != 1:
        return "", None, None, None

    m = matches[0]
    art_end = min(len(body_text), m.start() + 400)
    art_window = body_text[m.start() : art_end]
    next_art = RE_ARTIGO_HEAD.search(art_window, pos=1)
    if next_art:
        art_window = art_window[: next_art.start()]
    blank_idx = art_window.find("\n\n")
    if blank_idx != -1:
        art_window = art_window[:blank_idx]

    # Do not truncate at ';': keep the full commencement clause so semicolon-introduced
    # exceptions (e.g. "; exceto o art. 1º, que entra em vigor em ...") are inspected.
    clause = art_window
    sent_end = re.search(r"(?<!\bart)(?<!\bnº)\.(?:\s|$)", clause, re.IGNORECASE)
    if sent_end:
        clause = clause[: sent_end.start()]
    tail_end = m.start() + len(clause)

    clause_norm = re.sub(r"\s+", " ", clause).strip()
    art_norm = re.sub(r"\s+", " ", art_window).strip()
    if ";" in clause_norm:
        return "", None, None, None
    if _VIGENCIA_QUALIFIER_RE.search(clause_norm) or _VIGENCIA_QUALIFIER_RE.search(art_norm):
        return "", None, None, None
    if len(re.findall(r"\bentra(?:r[áa])?\s+em\s+vigor\b", art_norm, re.IGNORECASE)) > 1:
        return "", None, None, None

    span = _make_span(full_text, line_starts, m.start(), tail_end)

    dm = _VIGENCIA_DATA_EXTENSO_RE.search(clause_norm)
    if dm:
        day = int(dm.group(1))
        month = MONTHS_PT.get(_strip_accents(dm.group(2)).lower())
        year = int(dm.group(3))
        if month is not None:
            try:
                iso = date(year, month, day).isoformat()
                return "data_explicita", iso, None, span
            except ValueError:
                return "", None, None, None

    dn = _VIGENCIA_DATA_NUM_RE.search(clause_norm)
    if dn:
        try:
            iso = date(int(dn.group(3)), int(dn.group(2)), int(dn.group(1))).isoformat()
            return "data_explicita", iso, None, span
        except ValueError:
            return "", None, None, None

    dd = _VIGENCIA_DIAS_RE.search(clause_norm)
    if dd:
        return "dias_pos_publicacao", None, int(dd.group(1)), span

    if _VIGENCIA_NA_PUB_RE.search(clause_norm) and not re.search(
        r"\b(?:decorridos|ap[óo]s|a\s+partir\s+de)\b", clause_norm, re.IGNORECASE
    ):
        return "na_publicacao", None, None, span

    return "", None, None, None


def _extract_acoes_dispositivo(
    body_text: str,
    full_text: str,
    line_starts: list[int],
    enacting_start: int,
) -> list[ParsedAcaoDispositivo]:
    """Extract operative device-level amendment/repeal clauses from enacting text."""
    results: list[ParsedAcaoDispositivo] = []
    seen: set[tuple[str, str, str, int, str]] = set()
    if enacting_start >= len(body_text):
        return results

    for m in _ACAO_TARGET_LAW_RE.finditer(body_text, enacting_start):
        pre25 = body_text[max(enacting_start, m.start() - 25) : m.start()].lower()
        post25 = body_text[m.end() : min(len(body_text), m.end() + 25)].lower()
        if "federal" in pre25 or "estadual" in pre25 or "federal" in post25 or "estadual" in post25:
            continue
        if _ACAO_PASSIVE_PRE_RE.search(pre25):
            continue

        ano = _norm_year(m.group(3), m.group(4))
        if ano is None:
            continue

        # Clause window backward up to 240 chars, stopping at sentence/article boundary
        win_lo = max(enacting_start, m.start() - 240)
        pre_raw = body_text[win_lo : m.start()]
        # Trim to start of current enacting article or after last ';' / '\n\n'
        art_heads = list(RE_ARTIGO_HEAD.finditer(pre_raw))
        if art_heads:
            cut = art_heads[-1].end()
            win_lo += cut
            pre_raw = pre_raw[cut:]
        for sep in (";", "\n\n"):
            idx = pre_raw.rfind(sep)
            if idx != -1:
                win_lo += idx + len(sep)
                pre_raw = pre_raw[idx + len(sep) :]
        # Skip parenthetical historical annotations like "(redação dada pela ...)"
        if "(" in pre_raw and ")" not in pre_raw[pre_raw.rfind("(") :]:
            continue

        post_raw = body_text[m.end() : min(len(body_text), m.end() + 80)]
        for sep in (".", ";", "\n\n"):
            idx = post_raw.find(sep)
            if idx != -1:
                post_raw = post_raw[:idx]

        verbs = list(_ACAO_VERB_RE.finditer(pre_raw))
        op: str | None = None
        dev_text = ""
        clause_start = win_lo
        clause_end = m.end()

        if verbs:
            last_v = verbs[-1]
            op = "revoga" if last_v.group("revoga") else "altera"
            dev_text = pre_raw[last_v.end() :]
            clause_start = win_lo + last_v.start()
        elif _ACAO_PASSA_VIGORAR_RE.search(post_raw):
            op = "altera"
            dev_text = pre_raw
            pm = _ACAO_PASSA_VIGORAR_RE.search(post_raw)
            if pm:
                clause_end = m.end() + pm.end()
        else:
            continue

        parsed_dev = _parse_dispositivo_canonico(dev_text)
        if parsed_dev is None:
            continue
        dispositivo, art_desig, par_desig = parsed_dev

        target_tipo = _norm_tipo(m.group(1))
        target_numero = _norm_num(m.group(2))
        dedup_key = (op, target_tipo, target_numero, ano, dispositivo)
        if dedup_key in seen:
            continue
        seen.add(dedup_key)

        results.append(
            ParsedAcaoDispositivo(
                op=op,
                target_tipo=target_tipo,
                target_numero=target_numero,
                target_ano=ano,
                dispositivo=dispositivo,
                artigo=art_desig,
                paragrafo=par_desig,
                snippet=_snippet(body_text, clause_start, clause_end),
                span=_make_span(full_text, line_starts, clause_start, clause_end),
            )
        )

    return results


_RE_QUOTED_BLOCK = re.compile(r'"[^"\n]{4,}"|“[^”\n]{4,}”|^\s*["“][^\n]*', re.MULTILINE)
_RE_ALINEA_QUOTE = re.compile(r'al[íi]nea\s+["\'“‘][a-z](?:\s*-\s*[A-Z])?["\'”’]', re.IGNORECASE)
_RE_REM_DISP_EDITORIAL = re.compile(
    r"\(\s*(?:reda[çc][ãa]o\s+dada|acrescid[oa]|inclu[íi]d[oa]|alterad[oa]|revogad[oa]|suprimid[oa]|vetad[oa]|vide)\b",
    re.IGNORECASE,
)
_RE_REM_DISP_EXT_JURIS = re.compile(r"\b(?:federal|estadual|nacional|constitui[çc][ãa]o|org[âa]nica)\b", re.IGNORECASE)
_RE_REM_DISP_POST_BAD = re.compile(
    r"^\s*(?:federal|estadual|nacional|org[âa]nica|e\s+(?:art|§|inciso|al[íi]nea|\d)|a\s+\d"
    r"|,\s*(?:§|par[áa]grafo|inciso|al[íi]nea|item|caput)\b)",
    re.IGNORECASE,
)


def _clause_bounds(articles_text: str, seg_start: int, seg_end: int, abs_start: int, abs_end: int) -> tuple[int, int]:
    c_start = seg_start
    for pos in range(abs_start - 1, seg_start - 1, -1):
        ch = articles_text[pos]
        if ch in ";:\n":
            c_start = pos + 1
            break
        if ch == "." and pos + 1 < abs_start and articles_text[pos + 1].isspace():
            before = articles_text[max(seg_start, pos - 6) : pos].lower()
            if not (before.endswith("art") or before.endswith("n") or before.endswith("no") or before[-1:].isdigit()):
                c_start = pos + 1
                break
    c_end = seg_end
    for pos in range(abs_end, seg_end):
        ch = articles_text[pos]
        if ch in ";\n":
            c_end = pos + 1
            break
        if ch == "." and (pos + 1 == seg_end or articles_text[pos + 1].isspace()):
            before = articles_text[max(abs_end, pos - 6) : pos].lower()
            if not (before.endswith("art") or before.endswith("n") or before.endswith("no") or before[-1:].isdigit()):
                c_end = pos + 1
                break
    return c_start, c_end


def _harvest_remissoes_dispositivo(
    *,
    parsed: ParsedNorma,
    text: str,
    articles_text: str,
    line_starts: list[int],
    enacting_spans: list[tuple[int, int]],
    repeal_spans: list[tuple[int, int]],
) -> None:
    for seg_start, seg_end in enacting_spans:
        seg = articles_text[seg_start:seg_end]
        if not seg:
            continue
        quoted_ranges = [(seg_start + qm.start(), seg_start + qm.end()) for qm in _RE_QUOTED_BLOCK.finditer(seg)]
        for m in RE_REMISSAO_DISPOSITIVO.finditer(seg):
            abs_start = seg_start + m.start()
            abs_end = seg_start + m.end()

            # Token boundary checks
            if abs_start > 0 and (articles_text[abs_start - 1].isalnum() or articles_text[abs_start - 1] == "§"):
                continue
            if abs_end < len(articles_text) and (
                articles_text[abs_end].isalnum() or articles_text[abs_end] in "/-"
            ):
                continue

            # Exclude source headings (match at start of line)
            line_start = articles_text.rfind("\n", 0, abs_start) + 1
            line_before = articles_text[line_start:abs_start]
            if not line_before.strip():
                continue

            # Exclude quoted / operative replacement blocks
            if any(qs <= abs_start < qe or qs < abs_end <= qe for qs, qe in quoted_ranges):
                continue
            cleaned_before = _RE_ALINEA_QUOTE.sub("", line_before)
            if cleaned_before.count('"') % 2 == 1 or cleaned_before.count("“") > cleaned_before.count("”"):
                continue

            # Reject malformed/unsupported/plural selector prefixes instead of accepting their suffix
            pre_win_start = max(seg_start, line_start, abs_start - 80)
            pre_ctx = articles_text[pre_win_start:abs_start]
            if _RE_REM_DISP_PREFIX_SELECTOR.search(pre_ctx):
                continue
            if re.search(r"(?:\bal[íi]nea|\binciso|\bpar[áa]grafo|§)\s*$", pre_ctx, re.IGNORECASE):
                continue
            if _RE_REM_DISP_EXT_JURIS.search(pre_ctx[-40:]):
                continue
            if _RE_REM_DISP_EDITORIAL.search(pre_ctx[-40:]):
                continue

            post_ctx = articles_text[abs_end : min(seg_end, abs_end + 40)]
            if _RE_REM_DISP_POST_BAD.search(post_ctx):
                continue

            # Decode path strictly
            ali_letter, ali_suf = m.group(1), m.group(2)
            inc_rom, inc_suf = m.group(3), m.group(4)
            has_caput = bool(m.group(5))
            par_pre_num, par_pre_suf, par_pre_unico = m.group(6), m.group(7), m.group(8)
            art_num, art_suf = m.group(9), m.group(10)
            par_post_num, par_post_suf, par_post_unico = m.group(11), m.group(12), m.group(13)
            self_ref = m.group(14)
            law_tipo, law_num, law_y1, law_y2 = m.group(15), m.group(16), m.group(17), m.group(18)

            # Alínea requires inciso; reject double paragraph or caput + trailing paragraph
            if ali_letter and not inc_rom:
                continue
            has_par_pre = bool(par_pre_num or par_pre_unico)
            has_par_post = bool(par_post_num or par_post_unico)
            if has_par_post and (ali_letter or inc_rom or has_caput or has_par_pre):
                continue

            art_desig = encode_artigo(int(art_num), art_suf)
            if art_desig < 100:
                continue

            par_desig = 0
            if par_pre_unico or par_post_unico:
                par_desig = encode_paragrafo(unico=True)
            elif par_pre_num:
                par_desig = encode_paragrafo(int(par_pre_num), par_pre_suf)
            elif par_post_num:
                par_desig = encode_paragrafo(int(par_post_num), par_post_suf)

            inc_desig = 0
            if inc_rom:
                inc_val = encode_inciso(inc_rom, inc_suf)
                if inc_val is None:
                    continue
                inc_desig = inc_val

            ali_desig = 0
            if ali_letter:
                ali_val = encode_alinea(ali_letter, ali_suf)
                if ali_val is None:
                    continue
                ali_desig = ali_val

            # Exclude repeal, amendment, addition, and suppression clauses
            c_start, c_end = _clause_bounds(articles_text, seg_start, seg_end, abs_start, abs_end)
            clause_ctx = articles_text[c_start:c_end]
            if any(s <= abs_start < e or s < abs_end <= e for s, e in repeal_spans):
                continue
            if _RE_REM_DISP_CLAUSE_EXCL.search(clause_ctx):
                continue
            if _RE_REM_DISP_EDITORIAL.search(clause_ctx):
                continue

            if self_ref:
                parsed.remissoes_dispositivo.append(
                    ParsedRemissaoDispositivo(
                        modo="interna_explicita",
                        artigo=art_desig,
                        paragrafo=par_desig,
                        inciso=inc_desig,
                        alinea=ali_desig,
                        snippet=_snippet(articles_text, abs_start, abs_end),
                        span=_make_span(text, line_starts, abs_start, abs_end),
                        clause_start=c_start,
                        clause_end=c_end,
                    )
                )
            else:
                ano = _norm_year(law_y1, law_y2)
                if ano is None:
                    continue
                parsed.remissoes_dispositivo.append(
                    ParsedRemissaoDispositivo(
                        modo="nomeada",
                        artigo=art_desig,
                        paragrafo=par_desig,
                        inciso=inc_desig,
                        alinea=ali_desig,
                        target_tipo=_norm_tipo(law_tipo),
                        target_numero=_norm_num(law_num),
                        target_ano=ano,
                        snippet=_snippet(articles_text, abs_start, abs_end),
                        span=_make_span(text, line_starts, abs_start, abs_end),
                        clause_start=c_start,
                        clause_end=c_end,
                    )
                )


def parse_norma_text(text: str, *, norma_data: str | None = None) -> ParsedNorma:
    """Parse a law's extracted text into structured articles, references, repeals, and text facts."""
    parsed = ParsedNorma(
        source_sha256=hashlib.sha256(text.encode("utf-8")).hexdigest(),
        source_length=len(text),
    )
    line_starts = _line_starts(text)
    parsed._source_text = text
    parsed._line_starts = line_starts
    norma_date = _parse_iso_date(norma_data)
    # Trim text at an uppercase ANEXO heading (avoid mid-sentence lowercase wraps like "anexo I da presente lei")
    anexo_match = re.search(r"(?m)^\s*ANEXO(?:\s+[IVXLCDM\d]+|\s*[-–—:]|\s*$)", text)
    parsed.anexos_opacos = bool(anexo_match)
    body_text = text[: anexo_match.start()] if anexo_match else text

    # Check header (first 800 chars) for explicit consolidated repeal notice
    self_rev_full_m = RE_SELF_REVOGADA_FULL.search(body_text[:800])
    self_rev_m = self_rev_full_m or RE_SELF_REVOGADA.search(body_text[:800])
    parsed.self_revogada = bool(self_rev_m)
    if self_rev_m:
        parsed.self_revogada_span = _make_span(text, line_starts, self_rev_m.start(), self_rev_m.end())
    if self_rev_full_m:
        rev_ano = _norm_year(self_rev_full_m.group(3), self_rev_full_m.group(4))
        if rev_ano is not None:
            parsed.self_revogada_ref = (
                _norm_tipo(self_rev_full_m.group(1)),
                _norm_num(self_rev_full_m.group(2)),
                rev_ano,
            )
    parsed.has_consolidated_history = bool(RE_CONSOLIDATED_HISTORY.search(text))
    tail_start = max(0, len(body_text) - 1500)
    tail_text = body_text[tail_start:]
    tail_norm = _strip_accents(tail_text)
    parsed.has_closing_clause = any(k in tail_norm for k in ("vigor", "publica", "revog"))
    close_m = RE_CLOSING_CLAUSE.search(tail_text)
    if close_m:
        abs_s = tail_start + close_m.start()
        abs_e = tail_start + close_m.end()
        line_s = body_text.rfind("\n", tail_start, abs_s)
        line_s = tail_start if line_s == -1 else line_s + 1
        line_e = body_text.find("\n", abs_e)
        if line_e == -1:
            line_e = len(body_text)
        while line_s < line_e and body_text[line_s].isspace():
            line_s += 1
        while line_e > line_s and body_text[line_e - 1].isspace():
            line_e -= 1
        if line_e - line_s > 240:
            line_s, line_e = abs_s, abs_e
        if line_e > line_s:
            parsed.closing_clause_span = _make_span(text, line_starts, line_s, line_e)

    # 1. Articles and paragraphs (stop at signature block so attached Estatutos/Protocolos are not merged)
    sig_match = RE_SIGNATURE_END.search(body_text)
    articles_text = body_text[: sig_match.start()] if sig_match else body_text
    if sig_match is not None:
        norma_terminal_span: TextSpan | None = _heading_line_span(
            text, line_starts, sig_match.start(), sig_match.end(), len(body_text)
        )
    elif anexo_match is not None:
        norma_terminal_span = _heading_line_span(
            text, line_starts, anexo_match.start(), anexo_match.end(), len(text)
        )
    else:
        norma_terminal_span = None
    parsed.has_ocr_noise = has_ocr_noise(articles_text)
    parsed.has_unparsed_artigo = bool(RE_BAD_ART_HEAD.search(articles_text))
    parsed.has_truncation = bool(RE_TRUNCATION.search(articles_text))
    parsed.has_duplicate_scan = (
        len(RE_ENACTING_FORMULA.findall(articles_text)) >= 2
        or len(RE_VIGOR_CLAUSE.findall(articles_text)) >= 2
        or len(re.findall(r"seguinte\s+LEI\s*:", articles_text)) >= 2
    )
    matches = list(RE_ARTIGO_HEAD.finditer(articles_text))
    seen_artigos: dict[int, ParsedArtigo] = {}
    enacting_spans: list[tuple[int, int]] = []
    in_plural_amend = False
    for idx, m in enumerate(matches):
        # Advance past leading whitespace/blank lines matched by ^\s*
        art_head_start = m.start()
        while art_head_start < m.end() and articles_text[art_head_start].isspace():
            art_head_start += 1
        # Skip if preceded by an opening quote on the same line (amended text block)
        line_start = articles_text.rfind("\n", 0, art_head_start) + 1
        line_end = articles_text.find("\n", art_head_start)
        full_line = articles_text[line_start : (line_end if line_end != -1 else len(articles_text))]
        if RE_ARTIGO_REF_LINE.match(full_line):
            continue
        prefix = articles_text[line_start:art_head_start]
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

        head_prefix = m.group(1)
        num = int(m.group(2))
        ocr_o = m.group(3)
        ord_sym = m.group(4)
        ascii_o = m.group(5)
        suf = m.group(6)
        if ocr_o:
            num = num * 10
        desig = encode_artigo(num, suf)
        art_span = _heading_line_span(text, line_starts, m.start(), m.end(), len(articles_text))
        parsed.artigos_ordem.append(desig)
        parsed.artigos_ordem_spans.append((desig, art_span))

        # Truncate before "seguinte redação:" so children of quoted amended articles are not attributed here
        red_m = RE_SEGUINTE_REDACAO.search(body)
        own_body = body[: red_m.start()] if red_m else body
        if len(own_body) > (m.end() - m.start()):
            enacting_spans.append((m.end(), m.start() + len(own_body)))

        # Scan child headings in document order while resetting child scopes on parent transitions
        head_len = m.end() - m.start()
        raw_child_events: list[tuple[int, str, re.Match[str]]] = []
        for pm in RE_PARAGRAFO_HEAD.finditer(own_body, head_len):
            raw_child_events.append((pm.start(), "paragrafo", pm))
        for bm in RE_BAD_PAR_HEAD.finditer(own_body, head_len):
            raw_child_events.append((bm.start(), "bad_paragrafo", bm))
        for im in RE_INCISO_HEAD.finditer(own_body, head_len):
            raw_child_events.append((im.start(), "inciso", im))
        for am in RE_ALINEA_HEAD.finditer(own_body, head_len):
            raw_child_events.append((am.start(), "alinea", am))
        raw_child_events.sort(key=lambda ev: ev[0])

        child_events: list[tuple[int, str, re.Match[str]]] = []
        for ev_start, ev_kind, cm in raw_child_events:
            is_par = ev_kind in ("paragrafo", "bad_paragrafo")
            if _is_wrapped_child_heading(own_body, ev_start, is_paragraph=is_par):
                continue
            if ev_kind == "paragrafo" and cm.group(1):
                p_after = own_body[cm.end() : cm.end() + 16].lstrip()
                if re.match(r"^(?:d[oa]s?|dest[ea]s?)\b", p_after, re.IGNORECASE):
                    continue
            child_events.append((ev_start, ev_kind, cm))

        recovered_incisos = _recover_mixed_case_incisos(own_body, child_events)
        if recovered_incisos:
            for rm in recovered_incisos:
                child_events.append((rm.start(), "inciso", rm))
            child_events.sort(key=lambda ev: ev[0])

        caput_end = child_events[0][0] if child_events else len(own_body)
        sub_starts = _subclause_starts(own_body, head_len, caput_end)
        art_head_end = sub_starts[0] if sub_starts else caput_end
        head_window = own_body[: min(180, art_head_end)]
        revogado = bool(RE_REVOGADO_INLINE.search(head_window))

        art = seen_artigos.get(desig)
        if art is None:
            art = ParsedArtigo(desig=desig, revogado=revogado, span=art_span)
            seen_artigos[desig] = art
            parsed.artigos.append(art)

        art_occ = ParsedArtigoOccurrence(
            desig=desig,
            raw_head=" ".join(m.group(0).split()),
            prefix=head_prefix,
            numero=num,
            sufixo=suf,
            usa_prefixo_art=not head_prefix.lower().startswith("artigo"),
            usa_ordinal=bool(ord_sym),
            suspect_ocr=bool(ocr_o or ascii_o),
            revogado=revogado,
            snippet=_snippet(articles_text, m.start(), min(len(articles_text), m.start() + 120), radius=20),
            has_ocr_noise=has_ocr_noise(own_body),
            has_amendment_block=bool(red_m),
            span=art_span,
        )
        parsed.artigo_ocorrencias.append(art_occ)
        if RE_TRUNCATION.search(own_body[head_len:caput_end]):
            art_occ.has_truncation = True

        current_par: ParsedParagrafo | None = None
        current_inc: ParsedInciso | None = None
        par_spans: list[tuple[int, int, bool]] = []

        for ev_idx, (ev_start, ev_kind, cm) in enumerate(child_events):
            c_head_start = ev_start
            while c_head_start < cm.end() and own_body[c_head_start].isspace():
                c_head_start += 1
            ev_end = child_events[ev_idx + 1][0] if ev_idx + 1 < len(child_events) else len(own_body)
            ev_body = own_body[c_head_start:ev_end]
            ev_trunc = bool(RE_TRUNCATION.search(ev_body))
            ev_rev = bool(RE_REVOGADO_INLINE.search(ev_body[:140]))
            ev_snip = _snippet(own_body, c_head_start, min(len(own_body), c_head_start + 120), radius=20)
            ev_span = _heading_line_span(
                text,
                line_starts,
                m.start() + ev_start,
                m.start() + cm.end(),
                m.start() + len(own_body),
            )

            if ev_kind == "bad_paragrafo":
                art_occ.has_unparsed_paragrafo = True
                par_spans.append((ev_start, 0, False))
                current_par = None
                current_inc = None
                continue

            if ev_kind == "paragrafo":
                if cm.group(1):
                    pdesig = encode_paragrafo(unico=True)
                else:
                    pdesig = encode_paragrafo(int(cm.group(2)), cm.group(3))

                if pdesig not in art.paragrafo_spans:
                    art.paragrafo_spans[pdesig] = ev_span
                if pdesig not in art.paragrafos:
                    art.paragrafos.append(pdesig)
                if ev_rev and pdesig not in art.paragrafos_revogados:
                    art.paragrafos_revogados.append(pdesig)
                par_spans.append((ev_start, pdesig, ev_rev or bool(RE_CLAUSE_INACTIVE.search(ev_body[:140]))))

                par_occ = ParsedParagrafo(
                    desig=pdesig,
                    raw_head=" ".join(cm.group(0).split()),
                    snippet=ev_snip,
                    revogado=ev_rev,
                    parent_artigo=desig,
                    has_truncation=ev_trunc,
                    has_ocr_noise=has_ocr_noise(ev_body),
                    span=ev_span,
                )
                art_occ.paragrafos.append(par_occ)
                if ev_trunc:
                    art_occ.has_truncation = True
                current_par = par_occ
                current_inc = None
                continue

            if ev_kind == "inciso":
                parent_scope = current_par if current_par is not None else art_occ
                roman_norm = cm.group(1).upper()
                if not is_canonical_roman(roman_norm):
                    parent_scope.has_unparsed_inciso = True
                    current_inc = None
                    continue
                idesig = encode_inciso(roman_norm, cm.group(2))
                if idesig is None:
                    parent_scope.has_unparsed_inciso = True
                    current_inc = None
                    continue
                inc_occ = ParsedInciso(
                    desig=idesig,
                    raw_head=" ".join(cm.group(0).split()),
                    snippet=ev_snip,
                    revogado=ev_rev,
                    parent_artigo=desig,
                    parent_paragrafo=current_par.desig if current_par is not None else 0,
                    has_truncation=ev_trunc,
                    has_ocr_noise=has_ocr_noise(ev_body),
                    span=ev_span,
                )
                parent_scope.incisos.append(inc_occ)
                if ev_trunc:
                    parent_scope.has_truncation = True
                current_inc = inc_occ
                continue

            if ev_kind == "alinea":
                if current_inc is None:
                    # Never attach orphan alíneas to a prior inciso
                    continue
                adesig = encode_alinea(cm.group(1), cm.group(2))
                if adesig is None:
                    current_inc.has_unparsed_alinea = True
                    continue
                current_inc.alineas.append(
                    ParsedAlinea(
                        desig=adesig,
                        raw_head=" ".join(cm.group(0).split()),
                        snippet=ev_snip,
                        revogado=ev_rev,
                        parent_artigo=desig,
                        parent_paragrafo=current_par.desig if current_par is not None else 0,
                        parent_inciso=current_inc.desig,
                        span=ev_span,
                    )
                )
                if ev_trunc:
                    current_inc.has_truncation = True

        parsed.faixas_multa.extend(
            _extract_article_fine_ranges(
                full_text=text,
                art_base=m.start(),
                own_body=own_body,
                art_desig=desig,
                art_revogado=revogado or bool(RE_CLAUSE_INACTIVE.search(head_window)),
                par_spans=par_spans,
                recovered_incisos=recovered_incisos,
            )
        )

    # Flag OCR ordinal-to-digit misreads on article occurrences (e.g. "Art. 1º" -> "Art. 10" before "Art. 2º")
    occs = parsed.artigo_ocorrencias
    for idx, occ in enumerate(occs):
        occ.closing_boundary_span = (
            occs[idx + 1].span if idx + 1 < len(occs) else norma_terminal_span
        )
        if occ.suspect_ocr or (occ.desig % 100) != 0:
            continue
        n = occ.numero
        prev_n = occs[idx - 1].numero if idx > 0 else 0
        next_n = occs[idx + 1].numero if idx + 1 < len(occs) else 0
        if n >= 10 and (n % 10) in (0, 2, 8, 9):
            base = n // 10
            if (prev_n and base == prev_n + 1) or (next_n and base == next_n - 1):
                occ.suspect_ocr = True
            elif idx == 0 and base in (1, 4) and next_n and next_n <= 5:
                occ.suspect_ocr = True
        if prev_n > 0 and next_n == prev_n + 2 and n != prev_n + 1:
            occ.suspect_ocr = True

    # 2. Explicit repeals (article-level first, then norm-level)
    repeal_spans: list[tuple[int, int]] = []
    for m in RE_REVOGA_ARTIGO.finditer(body_text):
        ano = _norm_year(m.group(5), m.group(6))
        if ano is None:
            continue
        clause_start, clause_start_proven = _find_operative_clause_start(body_text, m.start())
        clause_end = _extend_operative_clause_end(body_text, m.end())
        if clause_end < len(body_text) and body_text[clause_end] in _CLOSING_QUOTES:
            clause_start_proven = False
        repeal_spans.append((m.start(), m.end()))
        parsed.revogacoes.append(
            ParsedRevogacao(
                target_tipo=_norm_tipo(m.group(3)),
                target_numero=_norm_num(m.group(4)),
                target_ano=ano,
                artigo=encode_artigo(int(m.group(1)), m.group(2)),
                snippet=_snippet(body_text, clause_start, clause_end),
                span=_make_span(text, line_starts, clause_start, clause_end),
                clausula_inicio_provado=clause_start_proven,
            )
        )

    for m in RE_REVOGA_NORMA.finditer(body_text):
        if any(s <= m.start() < e for s, e in repeal_spans):
            continue
        ano = _norm_year(m.group(3), m.group(4))
        if ano is None:
            continue
        clause_start, clause_start_proven = _find_operative_clause_start(body_text, m.start())
        clause_end = _extend_operative_clause_end(body_text, m.end())
        if clause_end < len(body_text) and body_text[clause_end] in _CLOSING_QUOTES:
            clause_start_proven = False
        repeal_spans.append((m.start(), m.end()))
        parsed.revogacoes.append(
            ParsedRevogacao(
                target_tipo=_norm_tipo(m.group(1)),
                target_numero=_norm_num(m.group(2)),
                target_ano=ano,
                artigo=0,
                snippet=_snippet(body_text, clause_start, clause_end),
                span=_make_span(text, line_starts, clause_start, clause_end),
                clausula_inicio_provado=clause_start_proven,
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
                span=_make_span(text, line_starts, m.start(), m.end()),
            )
        )

    # 3b. Fully qualified singular device citations (internal explicit self + named municipal laws)
    _harvest_remissoes_dispositivo(
        parsed=parsed,
        text=text,
        articles_text=articles_text,
        line_starts=line_starts,
        enacting_spans=enacting_spans,
        repeal_spans=repeal_spans,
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
            ctx_start = max(0, m.start() - 45)
            ctx_before = body_text[ctx_start : m.start()]
            verb_m = RE_PRAZO_VERB.search(ctx_before + (m.group(1) or "")) if m.group(1) else None
            is_prazo = bool(verb_m)
            prazo_start = (ctx_start + verb_m.start()) if verb_m is not None else m.start()
            parsed.datas.append(
                ParsedData(
                    dia=dia,
                    mes=mes,
                    ano=ano,
                    is_prazo=is_prazo,
                    snippet=_snippet(body_text, m.start(), m.end()),
                    span=_make_span(text, line_starts, m.start(2), m.end(4)),
                    full_span=_make_span(text, line_starts, prazo_start, m.end()),
                )
            )

    # 5. Adjacent repeated words (in enacting articles only, excluding preamble, hyphenated wraps, and OCR tables)
    prose_offset = matches[0].start() if matches else 0
    prose_text = articles_text[prose_offset:] if matches else ""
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
                ParsedRepeticao(
                    palavra=l1,
                    snippet=_snippet(prose_text, s1, e2),
                    span=_make_span(text, line_starts, prose_offset + s1, prose_offset + e2),
                )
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
                span=_make_span(text, line_starts, m.start(), m.end()),
            )
        )

    # 6b. Explicit article-level amendments (for detecting superseded fine clauses)
    for m in RE_ALTERA_ARTIGO.finditer(body_text):
        pre = body_text[max(0, m.start() - 25) : m.start()].lower()
        post = body_text[m.end() : min(len(body_text), m.end() + 25)].lower()
        if "federal" in pre or "estadual" in pre or "federal" in post or "estadual" in post:
            continue
        if m.group(1):
            art_num, art_suf, t_label, t_num, y1, y2 = (
                m.group(1), m.group(2), m.group(3), m.group(4), m.group(5), m.group(6)
            )
        else:
            art_num, art_suf, t_label, t_num, y1, y2 = (
                m.group(7), m.group(8), m.group(9), m.group(10), m.group(11), m.group(12)
            )
        ano = _norm_year(y1, y2)
        if ano is None:
            continue
        parsed.artigos_alterados.append(
            ParsedArtigoAlterado(
                target_tipo=_norm_tipo(t_label),
                target_numero=_norm_num(t_num),
                target_ano=ano,
                artigo=encode_artigo(int(art_num), art_suf),
                snippet=_snippet(body_text, m.start(), m.end()),
            )
        )

    # 6c. Device-level operative actions and commencement clause (for simultaneous normative collision)
    enacting_start = matches[0].start() if matches else 0
    parsed.acoes_dispositivo = _extract_acoes_dispositivo(body_text, text, line_starts, enacting_start)
    (
        parsed.vigencia_modo,
        parsed.vigencia_data,
        parsed.vigencia_dias,
        parsed.vigencia_span,
    ) = _extract_vigencia_clause(body_text, text, line_starts, enacting_start)

    # 7. Generic repeal clause ("revogam-se as disposições em contrário")
    gm = RE_REVOGACAO_GENERICA.search(body_text[-1500:])
    if gm:
        base_off = max(0, len(body_text) - 1500)
        parsed.clausula_revogacao_generica = _snippet(body_text, base_off + gm.start(), base_off + gm.end())
        parsed.clausula_revogacao_generica_span = _make_span(
            text, line_starts, base_off + gm.start(), base_off + gm.end()
        )

    # 7b. Fixed-date vigência clause paired with closing signature date
    enact_start = matches[0].start() if matches else 0
    closing_candidates = [
        m
        for m in (sig_match, RE_ASSINATURA_INTERNA.search(articles_text, enact_start))
        if m is not None
    ]
    host_sig_match = min(closing_candidates, key=lambda m: m.start()) if closing_candidates else None
    vig_scope = body_text[: host_sig_match.start()] if host_sig_match else articles_text
    vig_base = max(0, len(vig_scope) - 2500)
    vig_matches = list(RE_VIGENCIA_FIXA.finditer(vig_scope[vig_base:]))
    if vig_matches:
        vm = vig_matches[-1]
        v_dia = int(vm.group(1))
        v_mes = MONTHS_PT.get(_strip_accents(vm.group(2).lower()))
        v_ano = int(vm.group(3))
        if v_mes is not None:
            try:
                date(v_ano, v_mes, v_dia)
                vig_int = v_ano * 10000 + v_mes * 100 + v_dia
            except ValueError:
                vig_int = None
        else:
            vig_int = None
        if vig_int is not None:
            c_start = vig_base + vm.start()
            c_end_min = vig_base + vm.end()
            tail_window = vig_scope[c_end_min : min(len(vig_scope), c_end_min + 160)]
            sig_in_tail = RE_ASSINATURA_INTERNA.search(tail_window)
            if sig_in_tail:
                tail_window = tail_window[: sig_in_tail.start()]
            stop_m = re.search(r"[.;]", tail_window)
            if stop_m:
                c_end = c_end_min + stop_m.end()
            else:
                c_end = c_end_min
            clausula_raw = text[c_start:c_end].rstrip(" \t\r\n")
            c_end = c_start + len(clausula_raw)
            declara_retro = bool(RE_RETROATIVIDADE.search(clausula_raw))
            sig_int: int | None = None
            sig_span: TextSpan | None = None
            sig_snip: str | None = None
            if host_sig_match is not None:
                sig_window_start = host_sig_match.start()
                sig_window = (
                    body_text[sig_window_start : min(len(body_text), sig_window_start + 400)]
                    if sig_window_start - c_end <= 800
                    else ""
                )
            else:
                sig_window_start = c_end
                sig_window = body_text[sig_window_start : min(len(body_text), sig_window_start + 800)]
            sm = RE_ASSINATURA_INTERNA.search(sig_window) if sig_window else None
            if sm:
                s_dia = int(sm.group(2))
                s_mes = MONTHS_PT.get(_strip_accents(sm.group(3).lower()))
                s_ano = int(sm.group(4))
                if s_mes is not None:
                    try:
                        date(s_ano, s_mes, s_dia)
                        sig_int = s_ano * 10000 + s_mes * 100 + s_dia
                        s_start = sig_window_start + sm.start(1)
                        s_end = sig_window_start + sm.end(1)
                        sig_span = _make_span(text, line_starts, s_start, s_end)
                        sig_snip = _snippet(text, s_start, s_end)
                    except ValueError:
                        sig_int = None
            parsed.vigencia_fixa = ParsedVigenciaFixa(
                data_vigencia=vig_int,
                declara_retroatividade=declara_retro,
                clausula_snippet=_snippet(text, c_start, c_end),
                clausula_span=_make_span(text, line_starts, c_start, c_end),
                data_assinatura_texto=sig_int,
                assinatura_snippet=sig_snip,
                assinatura_span=sig_span,
            )

    # 7c. Divergent amending command (LC 95/1998, art. 12, III): Art. X declared, Art. Y transcribed
    for m_cmd in RE_CMD_DIV_END.finditer(body_text):
        win_start = max(0, m_cmd.start() - 600)
        prefix = body_text[win_start : m_cmd.start()]
        art_heads = list(RE_CMD_DIV_AMEND_HEAD.finditer(prefix))
        if not art_heads:
            continue
        last_head = art_heads[-1]
        amend_num = int(last_head.group(1))
        cmd_abs_start = win_start + last_head.start()
        cmd_text = body_text[cmd_abs_start : m_cmd.end()]
        cmd_body = body_text[win_start + last_head.end() : m_cmd.end()]

        if RE_CMD_DIV_SENTENCE_BREAK.search(cmd_body):
            continue
        if RE_CMD_DIV_GUARD.search(cmd_body):
            continue
        refs = list(RE_CMD_DIV_ART_REF.finditer(cmd_body))
        if len(refs) != 1:
            continue
        ref = refs[0]
        if ref.group(0).lower().startswith(("arts", "artigos")):
            continue
        if RE_CMD_DIV_MULTI_AFTER.match(cmd_body[ref.end() :]):
            continue
        if not ref.group(2) and RE_CMD_DIV_BAD_ATTACHED_DASH.match(cmd_body[ref.end() :]):
            continue
        declared_num = int(ref.group(1))
        if declared_num == 0:
            continue
        declared = encode_artigo(declared_num, ref.group(2))

        scan_end = min(len(body_text), m_cmd.end() + 1500)
        pos = m_cmd.end()
        transcribed: int | None = None
        trans_line = ""
        trans_abs_end = 0
        while pos < scan_end:
            nl = body_text.find("\n", pos, scan_end)
            line_end = nl if nl != -1 else scan_end
            raw_line = body_text[pos:line_end].rstrip("\r")
            lm = RE_CMD_DIV_TRANSCRIBED.match(raw_line)
            if lm:
                q = lm.group("q")
                t_num = int(lm.group("num"))
                t_suf = lm.group("suf")
                after = lm.group("after")
                if (
                    t_num > 0
                    and not (not t_suf and RE_CMD_DIV_BAD_ATTACHED_DASH.match(after))
                    and RE_CMD_DIV_DELIM_AFTER.match(after)
                    and not RE_CMD_DIV_COMMA_CIT.match(after)
                ):
                    if not q:
                        if t_num == amend_num + 1 and not t_suf:
                            break
                        if RE_CMD_DIV_META_ARTICLE.search(raw_line):
                            break
                        rest_slice = body_text[pos:scan_end]
                        next_own = re.search(
                            rf"(?m)^[ \t]*Art(?:igo)?(?:\.|[ \t]+)[ \t]*{amend_num + 1}\b",
                            rest_slice,
                        )
                        check_slice = rest_slice[: next_own.start()] if next_own else rest_slice
                        if not re.search(r'["”»]', check_slice):
                            break
                    transcribed = encode_artigo(t_num, t_suf)
                    trans_line = raw_line.strip()
                    trans_abs_end = line_end
                    break
            stripped_line = raw_line.strip()
            if stripped_line:
                after_leading_quote = stripped_line[1:] if stripped_line.startswith('"') else stripped_line
                if (
                    RE_CMD_DIV_UNQUOTED_HEAD.match(raw_line)
                    or "”" in stripped_line
                    or "»" in stripped_line
                    or '"' in after_leading_quote
                    or stripped_line.startswith("§")
                    or stripped_line.endswith(":")
                ):
                    break
            if nl == -1:
                break
            pos = nl + 1

        if transcribed is not None and transcribed != declared:
            recorte_span = _make_span(text, line_starts, cmd_abs_start, trans_abs_end)
            parsed.comandos_alteradores_divergentes.append(
                ParsedComandoAlteradorDivergente(
                    art_comando=declared,
                    art_transcrito=transcribed,
                    texto_comando=cmd_text,
                    texto_transcrito=trans_line,
                    snippet=f"{' '.join(cmd_text.split())} -> {trans_line}",
                    span=recorte_span,
                )
            )

    # 8. Budget credit arithmetic (Lei 4.320/1964, art. 43): leaf dotações vs declared total
    for cm in RE_CREDITO_HEAD.finditer(body_text):
        declarado = _ptbr_to_scaled_int(cm.group(1))
        if declarado <= 0:
            continue
        # Restrict block to next article heading (or 6000 chars)
        next_art = RE_ARTIGO_HEAD.search(body_text, cm.end())
        block_end = min(next_art.start() if next_art else len(body_text), cm.end() + 6000)
        block = body_text[cm.end() : block_end]
        # Require a matching TOTAL line so we know the full table was extracted cleanly
        tm = RE_TOTAL_LINE.search(block)
        if not tm or _ptbr_to_scaled_int(tm.group(1)) != declarado:
            continue
        table = block[: tm.start()]
        leaves = list(RE_DOTACAO_LEAF.finditer(table))
        if len(leaves) < 2:
            continue
        parcelas: list[int] = []
        parcela_spans: list[TextSpan] = []
        clean_block = True
        for lm in leaves:
            vals = RE_BRL_VAL.findall(lm.group(0))
            if len(vals) != 1:
                clean_block = False
                break
            parcelas.append(_ptbr_to_scaled_int(vals[0]))
            parcela_spans.append(_make_span(text, line_starts, cm.end() + lm.start(), cm.end() + lm.end()))
        if clean_block and len(parcelas) >= 2:
            total_line_end = block.find("\n", tm.end())
            if total_line_end == -1:
                total_line_end = len(block)
            if total_line_end > tm.end() and block[total_line_end - 1] == "\r":
                total_line_end -= 1
            parsed.creditos_orcamentarios.append(
                ParsedCredito(
                    declarado=declarado,
                    parcelas=parcelas,
                    snippet=_snippet(body_text, cm.start(), cm.end()),
                    head_span=_make_span(text, line_starts, cm.start(), cm.end()),
                    parcela_spans=parcela_spans,
                    total_span=_make_span(text, line_starts, cm.end() + tm.start(), cm.end() + total_line_end),
                    block_span=_make_span(text, line_starts, cm.start(), cm.end() + total_line_end),
                )
            )

    # 8b. Budget credit legality (CF/88 art. 167, V and VII; Lei 4.320/1964 art. 43)
    parsed.creditos_legais.extend(
        _extract_creditos_adicionais_legais(text, body_text, line_starts, parsed.artigos_ordem_spans)
    )

    # 9. Written-out numerals beside numeric currency or percentage values (preamble + enacting articles)
    found_numerais: list[tuple[int, ParsedNumeralPair]] = []
    for m in RE_CURRENCY_PARENS.finditer(articles_text):
        prefix = articles_text[max(0, m.start() - 32) : m.start()]
        if RE_SIGNED_PREFIX.search(prefix) or _has_range_prefix(articles_text, m.start()):
            continue
        raw_currency = m.group("currency")
        dot_amount = m.group("dot_amount")
        if dot_amount is not None:
            if raw_currency != "R$":
                continue
            reais_s, cents_s = dot_amount.split(".", 1)
            numerico = int(reais_s) * 100 + int(cents_s)
        else:
            numerico = _ptbr_to_scaled_int(m.group("br_amount"))
        resolved = _resolve_currency(raw_currency, norma_date)
        if resolved is None:
            continue
        moeda, allow_centavos = resolved
        if not allow_centavos and (numerico % 100) != 0:
            continue
        inner = m.group("inner")
        if RE_BLANK_LINE.search(inner):
            continue
        extenso = parse_currency_words(inner, moeda, allow_centavos=allow_centavos)
        if extenso is None:
            continue
        found_numerais.append(
            (
                m.start(),
                ParsedNumeralPair(
                    unidade="centavos",
                    numerico=numerico,
                    por_extenso=extenso,
                    par_original=" ".join(m.group(0).split()),
                    snippet=_snippet(articles_text, m.start(), m.end()),
                    span=_make_span(text, line_starts, m.start(), m.end()),
                    moeda=moeda,
                    raw_currency=raw_currency,
                ),
            )
        )

    for m in RE_PCT_PARENS.finditer(articles_text):
        prefix = articles_text[max(0, m.start() - 32) : m.start()]
        if RE_SIGNED_PREFIX.search(prefix) or _has_range_prefix(articles_text, m.start()):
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
                    numerico=_ptbr_to_scaled_int(m.group(1)),
                    por_extenso=extenso,
                    par_original=" ".join(m.group(0).split()),
                    snippet=_snippet(articles_text, m.start(), m.end()),
                    span=_make_span(text, line_starts, m.start(), m.end()),
                ),
            )
        )

    found_numerais.sort(key=lambda pair: pair[0])
    parsed.numerais = [pair for _, pair in found_numerais]

    # 10. Minimum-wage indexation clauses (CF/88 art. 7º, IV; SV 4/STF)
    if RE_SALARIO_MINIMO.search(articles_text):
        art_starts = [(sp.inicio, art_num) for art_num, sp in parsed.artigos_ordem_spans]
        seen_sm_ranges: list[tuple[int, int]] = []
        for sm in RE_SALARIO_MINIMO.finditer(articles_text):
            win_start = max(0, sm.start() - 480)
            prefix = articles_text[win_start : sm.start()]
            # Prefer nearest clause heading on a line start before the match
            clause_start = win_start
            last_head = None
            for hm in RE_SM_CLAUSE_HEAD.finditer(prefix):
                last_head = hm
            if last_head is not None:
                clause_start = win_start + last_head.start()
            else:
                # Fallback to nearest paragraph break or semicolon
                for sep in ("\n\n", ";"):
                    idx = prefix.rfind(sep)
                    if idx != -1:
                        clause_start = max(clause_start, win_start + idx + len(sep))

            win_end = min(len(articles_text), sm.end() + 220)
            suffix = articles_text[sm.end() : win_end]
            clause_end = win_end
            # Stop at next clause heading, semicolon, double newline, or sentence period
            next_head = RE_SM_CLAUSE_HEAD.search(suffix)
            if next_head is not None:
                clause_end = min(clause_end, sm.end() + next_head.start())
            for sep_rx in (r";", r"\n\s*\n", r"\.(?=\s|$)"):
                em = re.search(sep_rx, suffix)
                if em is not None:
                    clause_end = min(clause_end, sm.end() + em.start() + (1 if sep_rx.startswith(r"\.") else 0))

            # Trim leading/trailing whitespace so span satisfies strict kernel boundary check
            while clause_start < clause_end and articles_text[clause_start].isspace():
                clause_start += 1
            while clause_end > clause_start and articles_text[clause_end - 1].isspace():
                clause_end -= 1
            if clause_end <= clause_start or (clause_end - clause_start) > _SM_MAX_CODEPOINTS:
                continue
            if any(not (clause_end <= a or clause_start >= b) for a, b in seen_sm_ranges):
                continue

            clause_text = articles_text[clause_start:clause_end]
            if RE_SM_REVOGADO.search(clause_text):
                continue
            if not is_sm_indexation_clause_strict(clause_text):
                continue
            bps = decode_sm_multiplier_bps_strict(clause_text)
            if bps is None or bps <= 0:
                continue

            # Tighten the verbatim evidence span to [nearest subject keyword .. salario minimo]
            # (still verified against the full clause window above) so Lean kernel reduction stays fast.
            ev_start, ev_end = clause_start, clause_end
            best_kw_start = None
            for wm in re.finditer(r"[A-Za-zÀ-ÖØ-öø-ÿ]+", articles_text[clause_start : sm.start()]):
                if "".join(_sm_char_ascii_lower(c) for c in wm.group(0)) in _SM_INDEXED_TERMS:
                    best_kw_start = clause_start + wm.start()
            if best_kw_start is not None:
                cand_start, cand_end = best_kw_start, sm.end()
            else:
                cand_start, cand_end = clause_start, clause_end
                for wm in re.finditer(r"[A-Za-zÀ-ÖØ-öø-ÿ]+", articles_text[sm.end() : clause_end]):
                    if "".join(_sm_char_ascii_lower(c) for c in wm.group(0)) in _SM_INDEXED_TERMS:
                        cand_end = sm.end() + wm.end()
                        break
            while cand_start < cand_end and articles_text[cand_start].isspace():
                cand_start += 1
            while cand_end > cand_start and articles_text[cand_end - 1].isspace():
                cand_end -= 1
            cand_text = articles_text[cand_start:cand_end]
            if (
                cand_end > cand_start
                and is_sm_indexation_clause_strict(cand_text)
                and decode_sm_multiplier_bps_strict(cand_text) == bps
            ):
                ev_start, ev_end = cand_start, cand_end

            enclosing_art = 0
            for a_start, a_num in art_starts:
                if a_start <= ev_start:
                    enclosing_art = a_num
                else:
                    break

            seen_sm_ranges.append((clause_start, clause_end))
            parsed.vinculacoes_salario_minimo.append(
                ParsedVinculacaoSalarioMinimo(
                    artigo=enclosing_art,
                    paragrafo=0,
                    multiplicador_bps=bps,
                    snippet=_snippet(articles_text, ev_start, ev_end),
                    span=_make_span(text, line_starts, ev_start, ev_end),
                )
            )

    # 11. Essential annexes/tables referenced vs present (anexo_normativo_ausente)
    _extract_anexos_info(text, body_text, articles_text, sig_match, line_starts, parsed)

    # 12. Delegation to Decreto in matters under strict legal reserve (fines, tax reductions, IPTU tables)
    parsed.delegacoes_decreto = _extract_delegacoes_decreto(
        full_text=text,
        articles_text=articles_text,
        line_starts=line_starts,
        artigo_ocorrencias=parsed.artigo_ocorrencias,
        faixas_multa=parsed.faixas_multa,
    )

    return parsed


_RE_SEPARATE_ANNEX_DOWNLOAD = re.compile(r"Download:\s*Anexo\b", re.IGNORECASE)
_RE_PAGE_TRUNC_MARKER = re.compile(r"\(\s*Segue\s*/\s*F[il]s?\.?", re.IGNORECASE)
_RE_VIGOR_ANY = re.compile(r"\b(?:entra(?:r[áa])?\s+em\s+vigor|vigora\s+a\s+partir)\b", re.IGNORECASE)
_RE_SIG_AUTHORITY = re.compile(
    r"\b(?:Prefeit[oa]|Presidente|Gabinete\s+do\s+Prefeito|Pa[çc]o\s+Municipal|Sala\s+das\s+Sess[õo]es)\b",
    re.IGNORECASE,
)
_RE_TRAILING_ANNEX_BLOCK = re.compile(
    r"(?im)^[ \t]*(?:ANEXO|TABELA|DEMONSTRATIV[OA]S?|QUADRO\s+(?:[IVXLCDM]{1,6}|\d{1,2}|[ÚU]NICO)|"
    r"ESTATUTO\b|REGIMENTO\b|PLANILHA\b|OR[ÇC]AMENTO\b)"
)
_RE_ANEXO_HEADING = re.compile(
    r"(?im)^[ \t]*(ANEXO|TABELA)(?:[ \t]+(?:N[º°o\.]*[ \t]*)?([IVXLCDM]{1,6}|Il|[ÚU]NICO|\d{1,2})\b)?([^\n]*)$"
)
_RE_ANEXO_LINE_START = re.compile(r"(?im)^[ \t]*(?:ANEXO|TABELA)\b")
_RE_SELF_ANEXO_REF = re.compile(
    r"\b(Anexo|Tabela)\s+(?:n[º°o\.]*\s*)?([IVXLCDM]{1,6}|[ÚU]nico|\d{1,2})\b"
    r"(?:[\s,–—-]{0,4}"
    r"(?:(?:(?:e\s+[ée]\s+|e\s+|que\s+faz\s+)?parte\s+integrante\s+|integrante\s+)?"
    r"(?:desta\s+Lei(?:\s+Complementar)?|da\s+presente\s+Lei(?:\s+Complementar)?|"
    r"deste\s+Decreto|do\s+presente\s+Decreto|desta\s+Resolu[çc][ãa]o|da\s+presente\s+Resolu[çc][ãa]o|"
    r"deste\s+ato)|"
    r"que\s+integra\s+(?:esta\s+Lei(?:\s+Complementar)?|a\s+presente\s+Lei(?:\s+Complementar)?)))\b",
    re.IGNORECASE,
)
_RE_OTHER_LAW_IN_CLAUSE = re.compile(
    r"\b(?:da|na|pela|do|no|pelo|das|nas|dos|nos)\s+"
    r"(?:Lei(?:\s+(?:Federal|Estadual|Municipal|Complementar))?|Decreto|Portaria)\s+"
    r"(?:n[º°o\.]*\s*)?\d",
    re.IGNORECASE,
)
_RE_LEIS_ORG_FOOTER = re.compile(r"^(?:Leis\.org\s*-|\d+/\d+\s*$)", re.IGNORECASE)


def _canonical_anexo_id(kind: str, raw_ident: str, *, allow_ocr_il: bool = False) -> str | None:
    kw = _strip_accents(kind.strip()).upper()
    if kw not in ("ANEXO", "TABELA"):
        return None
    ident = raw_ident.strip()
    if allow_ocr_il and ident == "Il":
        ident = "II"
    ident = _strip_accents(ident).upper()
    if ident == "UNICO":
        return f"{kw} UNICO"
    if ident.isdigit():
        num = int(ident)
        if num <= 0:
            return None
        return f"{kw} {num}"
    if ident and RE_CANONICAL_ROMAN.fullmatch(ident):
        return f"{kw} {ident}"
    return None


def _is_inside_quoted_amendment(articles_text: str, pos: int, end_pos: int) -> bool:
    """Return True when ``pos`` sits inside a quoted or unquoted amendment block of another law."""
    # Find the enclosing unquoted top-level article heading and the preceding one
    prev_art_start = 0
    art_start = 0
    for am in RE_ARTIGO_HEAD.finditer(articles_text, 0, pos):
        hs = am.start()
        while hs < am.end() and articles_text[hs].isspace():
            hs += 1
        ls = articles_text.rfind("\n", 0, hs) + 1
        prefix = articles_text[ls:hs]
        if '"' not in prefix and "“" not in prefix:
            prev_art_start = art_start
            art_start = ls
    ctx = articles_text[art_start:pos]
    if ctx.count('"') % 2 == 1:
        return True
    if ctx.count("“") > ctx.count("”") or ctx.count("«") > ctx.count("»"):
        return True
    if "(...)" in ctx:
        return True
    tail = articles_text[end_pos : end_pos + 16]
    if any(q in tail for q in ('"', "”", "»")):
        return True
    if RE_SEGUINTE_REDACAO.search(ctx):
        # Text following "seguinte redação:" inside the same article is amended text of another law
        return True
    if art_start > prev_art_start:
        prev_ctx = articles_text[prev_art_start:art_start]
        sr = RE_SEGUINTE_REDACAO.search(prev_ctx)
        if sr is not None:
            after_sr = prev_ctx[sr.end() :]
            if not any(q in after_sr for q in ('"', "”", "»")):
                return True
    return False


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
    {"inpc", "ipca", "igpm", "igp", "ufm", "ufir", "vr", "vrm", "ufesp", "selic", "tr", "ipc"}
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
_DELEGACAO_FAIXA_WORDS = frozenset({"minimo", "maximo", "piso", "teto", "faixa", "limites"})
_DELEGACAO_MULTA_VERBS = frozenset(
    {
        "fixado", "fixados", "fixada", "fixadas", "fixacao", "fixar",
        "definido", "definidos", "definida", "definidas", "definir",
        "estabelecido", "estabelecidos", "estabelecida", "estabelecidas", "estabelecer",
        "arbitrado", "arbitrados",
    }
)
_DELEGACAO_REDUCAO_WORDS = frozenset({"reducao", "reducoes", "desconto", "descontos"})
_DELEGACAO_REDUCAO_VERBS = frozenset(
    {
        "estabelecer", "conceder", "fixar", "definir", "instituir", "outorgar",
        "autorizado", "autorizada", "podera",
    }
)
_DELEGACAO_TRIBUTO_WORDS = frozenset(
    {"issqn", "iss", "iptu", "itbi", "taxa", "taxas", "tributo", "tributos", "imposto", "impostos"}
)
_DELEGACAO_ORCAMENTO_WORDS = frozenset(
    {"dotacao", "dotacoes", "orcamentaria", "orcamentarias", "empenho", "empenhos"}
)
_DELEGACAO_ATUALIZACAO_WORDS = frozenset(
    {
        "atualizacao", "atualizar", "atualizara", "atualizados", "atualizadas",
        "reajuste", "reajustar", "revisao", "revisar",
    }
)
_DELEGACAO_NUM_MARKERS = frozenset({"n", "no", "nr", "ng", "numero"})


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


def _has_token_seq(toks: list[str], seq: tuple[str, ...]) -> bool:
    n = len(seq)
    for i in range(len(toks) - n + 1):
        if tuple(toks[i : i + n]) == seq:
            return True
    return False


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


_DELEGACAO_PROHIBITION_WORDS = frozenset({
    "vedado", "vedada", "vedados", "vedadas",
    "proibido", "proibida", "proibidos", "proibidas",
    "defeso", "defesa",
})
_DELEGACAO_NEGATED_VERBS = frozenset({
    "podera", "poderao", "pode", "podem",
    "sera", "serao", "fica", "ficam", "cabe", "cabera",
    "autorizado", "autorizada", "permitido", "permitida", "admitido", "admitida",
    "fixar", "definir", "estabelecer", "conceder", "atualizar", "reajustar", "fara",
})
_RE_REF_ARTIGO_DELEG = re.compile(
    r"\bart(?:igo)?s?\.?\s*(\d{1,4})(?:\s*[º°o])?(?:\s*-\s*([A-Za-z]))?\b",
    re.IGNORECASE,
)
_RE_ARTIGO_ANTERIOR_DELEG = re.compile(
    r"\bartigo\s+(?:anterior|precedente)\b",
    re.IGNORECASE,
)


def _has_prohibition_delegacao(toks: list[str]) -> bool:
    n = len(toks)
    for i, t in enumerate(toks):
        if t in _DELEGACAO_PROHIBITION_WORDS:
            return True
        if t == "nao" and i + 1 < n:
            nxt = toks[i + 1]
            if nxt in _DELEGACAO_NEGATED_VERBS:
                return True
            if nxt in ("e", "se") and i + 2 < n and toks[i + 2] in _DELEGACAO_NEGATED_VERBS:
                return True
    return False


def _extract_anexos_info(
    text: str,
    body_text: str,
    articles_text: str,
    sig_match: re.Match[str] | None,
    line_starts: list[int],
    parsed: ParsedNorma,
) -> None:
    parsed.has_separate_annex_download = bool(_RE_SEPARATE_ANNEX_DOWNLOAD.search(text))

    # Detect annex/table headings actually present in the published text
    presentes: list[str] = []
    presentes_seen: set[str] = set()
    first_annex_after_sig: int | None = None
    recognized_after_sig_lines: set[int] = set()
    for hm in _RE_ANEXO_HEADING.finditer(text):
        kw_raw = hm.group(1)
        ident_raw = hm.group(2)
        rest = (hm.group(3) or "").strip()
        is_upper = kw_raw.isupper()
        after_sig = sig_match is not None and hm.start() >= sig_match.start()
        if not (is_upper or after_sig):
            continue
        is_heading_rest = (
            not rest
            or rest[0] in "-–—:.("
            or (after_sig and rest[0].isupper())
        )
        if not is_heading_rest:
            continue
        if ident_raw:
            cid = _canonical_anexo_id(kw_raw, ident_raw, allow_ocr_il=True)
            if not cid:
                continue
            if cid not in presentes_seen:
                presentes_seen.add(cid)
                presentes.append(cid)
        else:
            if rest and rest[0] not in "-–—:.(":
                continue
            kw = _strip_accents(kw_raw).upper()
            for fallback_id in (f"{kw} UNICO", f"{kw} I"):
                if fallback_id not in presentes_seen:
                    presentes_seen.add(fallback_id)
                    presentes.append(fallback_id)
        if after_sig:
            recognized_after_sig_lines.add(hm.start())
            if first_annex_after_sig is None:
                first_annex_after_sig = hm.start()
    parsed.anexos_presentes = presentes

    # Check if substantial unidentified content follows the signature block (e.g. unlabelled
    # budget tables) or if any post-signature annex/table heading failed inventory parsing
    if sig_match is not None:
        unidentified_end = first_annex_after_sig if first_annex_after_sig is not None else len(text)
        after_sig = text[sig_match.start() : unidentified_end]
        non_empty_lines = [
            ln.strip()
            for ln in after_sig.splitlines()
            if ln.strip() and not _RE_LEIS_ORG_FOOTER.match(ln.strip())
        ]
        has_unrecognized_tail_annex = any(
            m.start() not in recognized_after_sig_lines
            for m in _RE_ANEXO_LINE_START.finditer(text, sig_match.start())
        )
        if (
            has_unrecognized_tail_annex
            or len(after_sig) > 1500
            or len(non_empty_lines) > 25
            or _RE_TRAILING_ANNEX_BLOCK.search(after_sig) is not None
        ):
            parsed.has_trailing_content_after_signature = True

    # Build complete closing span: vigência clause + signature authority, no truncation marker
    if (
        sig_match is not None
        and not parsed.has_trailing_content_after_signature
        and not parsed.has_separate_annex_download
        and _RE_PAGE_TRUNC_MARKER.search(text[sig_match.start() :]) is None
    ):
        vig_matches = list(_RE_VIGOR_ANY.finditer(body_text, 0, sig_match.start()))
        if vig_matches:
            last_vig = vig_matches[-1]
            if (
                sig_match.start() - last_vig.start() <= 1500
                and not _is_inside_quoted_amendment(articles_text, last_vig.start(), last_vig.end())
            ):
                fecho_start = body_text.rfind("\n", 0, last_vig.start()) + 1
                fecho_end = first_annex_after_sig if first_annex_after_sig is not None else len(text)
                while fecho_end > fecho_start and text[fecho_end - 1].isspace():
                    fecho_end -= 1
                while fecho_start < fecho_end and text[fecho_start].isspace():
                    fecho_start += 1
                fecho_txt = text[fecho_start:fecho_end]
                if (
                    fecho_txt
                    and _RE_SIG_AUTHORITY.search(fecho_txt)
                    and not _RE_PAGE_TRUNC_MARKER.search(fecho_txt)
                    and not _RE_SEPARATE_ANNEX_DOWNLOAD.search(fecho_txt)
                ):
                    parsed.fecho_completo_span = _make_span(text, line_starts, fecho_start, fecho_end)

    # Extract explicit self-referential annex/table references in operative enacting text
    seen_refs: set[str] = set()
    art_positions: list[tuple[int, int]] = [
        (occ.span.inicio, occ.numero) for occ in parsed.artigo_ocorrencias if occ.span is not None
    ]
    for rm in _RE_SELF_ANEXO_REF.finditer(articles_text):
        cid = _canonical_anexo_id(rm.group(1), rm.group(2))
        if cid is None or cid in seen_refs:
            continue
        if _RE_OTHER_LAW_IN_CLAUSE.search(rm.group(0)):
            continue
        if _is_inside_quoted_amendment(articles_text, rm.start(), rm.end()):
            continue
        seen_refs.add(cid)
        art_desig = 0
        for pos, desig in art_positions:
            if pos <= rm.start():
                art_desig = desig
            else:
                break
        span = _make_span(text, line_starts, rm.start(), rm.end())
        parsed.anexos_referenciados.append(
            ParsedAnexoRef(
                anexo_id=cid,
                span=span,
                snippet=_snippet(articles_text, rm.start(), rm.end()),
                artigo=art_desig,
            )
        )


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
        return ("fixacaoMultaSemFaixa", "decreto", _has_inflation_index(toks) or _has_fine_range_tokens(toks))
    if tem_reducao and tem_verbo_red and tem_tributo and not tem_orcamento:
        return ("reducaoTributaria", "decreto", False)
    if tem_atualizacao and tem_tabela_iptu and "descritivo" not in tok_set:
        return ("atualizacaoTabelaIptuSemIndice", "decreto", _has_inflation_index(toks))
    return None


def _delegation_clause_bounds(text: str, match_start: int, match_end: int, floor_start: int) -> tuple[int, int]:
    """Find the enclosing sentence/clause boundaries around a `decreto` occurrence."""
    low = max(floor_start, match_start - 450)
    # Walk backward to sentence terminator, blank line, or legislative heading
    start = low
    i = match_start - 1
    while i >= low:
        ch = text[i]
        if ch == "\n":
            # Check if the line starting at i+1 begins with a legislative heading
            line_start = i + 1
            stripped = text[line_start : min(len(text), line_start + 40)].lstrip(" \t\u00a0")
            if _RE_CLAUSE_HEAD.match(stripped):
                start = line_start
                break
            # Blank line?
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

    # Walk forward to sentence terminator, blank line, or next legislative heading
    high = min(len(text), match_end + 450)
    end = high
    k = match_end
    while k < high:
        ch = text[k]
        if ch == "\n":
            line_start = k + 1
            stripped = text[line_start : min(len(text), line_start + 40)].lstrip(" \t\u00a0")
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
            is_digit_dot = k > 0 and k + 1 < len(text) and text[k - 1].isdigit() and text[k + 1].isdigit()
            if not is_digit_dot and not _RE_ABBREV_DOT.search(text[max(start, k - 10) : k + 1]):
                end = k + 1
                break
        k += 1

    while start < end and text[start] in " \t\n\r\u00a0":
        start += 1
    while end > start and text[end - 1] in " \t\n\r\u00a0":
        end -= 1
    return start, end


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


_RE_CLAUSE_LEADING_HEAD = re.compile(
    r"^\s*(?:"
    r"Art\.?\s*\d{1,4}\s*[º°o]?(?:\s*-\s*[A-Za-z])?\.?\s+"
    r"|Par[áa]grafo\s+[úu]nico\.?\s+"
    r"|§\s*\d{1,3}\s*[º°o]?(?:\s*-\s*[A-Za-z])?\.?\s+"
    r"|[IVXLCDM]{1,8}(?:\s*-\s*[A-Za-z])?\s*[-–—.)]\s+"
    r")",
    re.IGNORECASE,
)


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

    def _parse_subdiv(window: str, base_offset: int) -> tuple[int, int, list[tuple[int, int]]]:
        par = 0
        inc = 0
        spans: list[tuple[int, int]] = []
        # Use the closest paragraph/inciso mention in the attached window.
        pm_list = list(_RE_REF_PAR_DELEG.finditer(window))
        if pm_list:
            pm = pm_list[-1]
            par = encode_paragrafo(unico=True) if pm.group(1) is None else encode_paragrafo(int(pm.group(1)), pm.group(2))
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
        # Check prefix ("§ 2º do art. 1º", "inciso II do § 1º do art. 1º") first,
        # excluding the clause's own leading heading, then suffix ("art. 1º, § 2º, inciso II").
        pre_start = max(body_start, m_start - 48)
        pre_window = quote[pre_start:m_start]
        par, inc, spans = _parse_subdiv(pre_window, pre_start)
        if par == 0 and inc == 0:
            post_window = quote[m_end : min(len(quote), m_end + 40)]
            # Only inspect suffix immediately following the article ref (comma/space separated, before a verb/clause break)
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

    # Bind cross-article subdivisions first so they do not leak into same-article lookups.
    cross_refs, consumed_spans = _extract_cross_article_refs(quote, art_desig, artigo_ocorrencias)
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

    # 1. Active ranges inside the same article: caput ranges apply broadly;
    #    paragraph- or inciso-scoped ranges apply only to the same subdivision or explicit ref.
    if art_desig:
        for fr in active_ranges:
            if fr.artigo != art_desig:
                continue
            if fr.paragrafo == 0 and fr.inciso == 0:
                return True
            if fr.inciso != 0:
                if (clause_inciso == fr.inciso and clause_paragrafo == fr.paragrafo) or fr.inciso in ref_incs:
                    return True
            elif fr.paragrafo != 0:
                if clause_paragrafo == fr.paragrafo or fr.paragrafo in ref_pars:
                    return True

    # 2. Explicit cross-article reference matched as a full (artigo, paragrafo, inciso) tuple.
    for ref_art, ref_par, ref_inc in cross_refs:
        for fr in active_ranges:
            if fr.artigo != ref_art:
                continue
            # Caput range on the referenced article bounds any subdivision of that article.
            if fr.paragrafo == 0 and fr.inciso == 0:
                return True
            # Paragraph-scoped range matches only when the same paragraph is referenced.
            if fr.inciso == 0:
                if ref_par != 0 and fr.paragrafo == ref_par:
                    return True
            # Inciso-scoped range matches only when both paragraph and inciso match.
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
    floor_start = artigo_ocorrencias[0].span.inicio if artigo_ocorrencias and artigo_ocorrencias[0].span else 0
    results: list[ParsedDelegacaoDecreto] = []
    seen_spans: list[tuple[int, int]] = []
    for m in _RE_DECRETO_WORD.finditer(articles_text, floor_start):
        c_start, c_end = _delegation_clause_bounds(articles_text, m.start(), m.end(), floor_start)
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
        clause_paragrafo, clause_inciso = _clause_subdivision(articles_text, art_start, c_start)
        if materia == "fixacaoMultaSemFaixa" and _has_linked_fine_range(
            quote, art_desig, clause_paragrafo, clause_inciso, faixas_multa, artigo_ocorrencias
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
