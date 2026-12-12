"""Strict Python mirror of Lean minimum-wage indexation decoding (CF/88 art. 7º, IV)."""

from __future__ import annotations

_SM_WS = " \t\n\r\xa0"
_SM_MAX_CODEPOINTS = 1024
_SM_CHAR_MAP = {
    "Á": "a",
    "À": "a",
    "Â": "a",
    "Ã": "a",
    "Ä": "a",
    "á": "a",
    "à": "a",
    "â": "a",
    "ã": "a",
    "ä": "a",
    "Ç": "c",
    "ç": "c",
    "É": "e",
    "È": "e",
    "Ê": "e",
    "Ë": "e",
    "é": "e",
    "è": "e",
    "ê": "e",
    "ë": "e",
    "Í": "i",
    "Ì": "i",
    "Î": "i",
    "Ï": "i",
    "í": "i",
    "ì": "i",
    "î": "i",
    "ï": "i",
    "Ó": "o",
    "Ò": "o",
    "Ô": "o",
    "Õ": "o",
    "Ö": "o",
    "ó": "o",
    "ò": "o",
    "ô": "o",
    "õ": "o",
    "ö": "o",
    "Ú": "u",
    "Ù": "u",
    "Û": "u",
    "Ü": "u",
    "ú": "u",
    "ù": "u",
    "û": "u",
    "ü": "u",
}
_SM_INDEXED_TERMS = frozenset(
    {
        "bolsa",
        "bolsas",
        "estagio",
        "estagiario",
        "estagiarios",
        "auxilio",
        "auxilios",
        "subsidio",
        "subsidios",
        "subvencao",
        "subvencoes",
        "taxa",
        "taxas",
        "tarifa",
        "tarifas",
        "adicional",
        "adicionais",
        "insalubridade",
        "periculosidade",
        "jeton",
        "jetons",
        "jetom",
        "gratificacao",
        "gratificacoes",
        "diaria",
        "diarias",
        "abono",
        "abonos",
        "indenizacao",
        "remuneracao",
        "vencimento",
        "vencimentos",
        "labore",
    }
)
_SM_AFFIRMATIVE_TERMS = frozenset(
    {
        "valor",
        "valores",
        "quantia",
        "importancia",
        "equivalente",
        "equivale",
        "equivalencia",
        "correspondente",
        "corresponde",
        "calculado",
        "calculada",
        "calculados",
        "calculadas",
        "calculo",
        "incide",
        "incidira",
        "incidente",
        "fixado",
        "fixada",
        "fixados",
        "fixadas",
        "estipulado",
        "estipulada",
        "estabelecido",
        "estabelecida",
        "acrescido",
        "acrescida",
        "razao",
        "percentual",
        "base",
        "ate",
        "maximo",
        "limite",
        "limitado",
        "limitada",
        "proporcional",
        "reajustado",
        "reajustada",
        "indexado",
        "indexada",
        "vinculado",
        "vinculada",
        "referencia",
    }
)
_SM_EXCLUSION_SINGLE = frozenset(
    {
        "percapita",
        "hipossuficiencia",
        "equiparacao",
        "rpv",
        "precatorio",
        "precatorios",
        "bpc",
        "loas",
        "multa",
        "multas",
        "desvinculado",
        "desvinculada",
        "desvinculacao",
    }
)
_SM_RENDA_FOLLOWERS = frozenset(
    {
        "familiar",
        "per",
        "mensal",
        "bruta",
        "liquida",
        "nao",
        "igual",
        "inferior",
        "superior",
        "de",
        "entre",
    }
)
_SM_NAO_SAFE_MODIFIERS = frozenset(
    {
        "superior",
        "excedente",
        "contributiva",
        "contributivo",
        "cumulativa",
        "cumulativo",
        "incorporavel",
        "incorporaveis",
        "remunerada",
        "remunerado",
        "obrigatoria",
        "obrigatorio",
        "presencial",
        "docente",
        "efetiva",
        "efetivo",
        "permanente",
    }
)
_SM_PROHIBITION_TARGET_TERMS = frozenset(
    {
        "vinculacao",
        "indexacao",
        "utilizacao",
        "adocao",
        "fixacao",
        "calculo",
        "base",
        "referencia",
        "equivalencia",
    }
)
_SM_SEM_DETERMINERS = frozenset(
    {
        "qualquer",
        "quaisquer",
        "nenhuma",
        "nenhum",
        "alguma",
        "algum",
        "a",
        "o",
        "uma",
        "um",
        "tipo",
        "especie",
        "forma",
        "de",
        "que",
        "haja",
        "ter",
        "tenha",
        "possuir",
        "manter",
    }
)
_SM_CARDINAL_BPS = {
    "meio": 5000,
    "meia": 5000,
    "½": 5000,
    "1/2": 5000,
    "⅓": 3333,
    "1/3": 3333,
    "¼": 2500,
    "1/4": 2500,
    "um": 10000,
    "uma": 10000,
    "dois": 20000,
    "duas": 20000,
    "tres": 30000,
    "quatro": 40000,
    "cinco": 50000,
    "seis": 60000,
    "sete": 70000,
    "oito": 80000,
    "nove": 90000,
    "dez": 100000,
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
            if (
                cur
                and "0" <= cur[-1] <= "9"
                and i + 1 < n
                and "0" <= _sm_char_ascii_lower(quote[i + 1]) <= "9"
            ):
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
            if (t1 == "abaixo" and t2 == "do" and t3 in ("salario", "salarios")) or (
                t1 == "inferior" and t2 == "ao" and t3 in ("salario", "salarios")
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
