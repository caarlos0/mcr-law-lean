"""Generate Lean 4 theorem candidates (for checking with `decide +kernel`) from resultados/achados.json."""

from __future__ import annotations

import json
from pathlib import Path

from scripts.analyze import (
    LC95_EFFECTIVE_DATE,
    decode_lc95_article_heading_strict,
    decode_repeated_word_pair_strict,
    decode_sanction_date_strict,
    decode_written_date_strict,
    verify_coexistencia_paragrafo_unico_strict,
    verify_duplicado_recorte_strict,
    verify_paragrafo_unico_numerado_strict,
    verify_salto_recorte_strict,
)

_DUP_CATEGORY_TIPO: dict[str, str] = {
    "numeracao_duplicada": "artigo",
    "paragrafo_duplicado": "paragrafo",
    "inciso_duplicado": "inciso",
    "alinea_duplicada": "alinea",
}

_SALTO_CATEGORY_TIPO: dict[str, str] = {
    "salto_numeracao_artigo": "artigo",
    "salto_numeracao_paragrafo": "paragrafo",
    "salto_numeracao_inciso": "inciso",
    "salto_numeracao_alinea": "alinea",
}

_VERIFIED_CATEGORIES: frozenset[str] = frozenset(
    {
        "data_impossivel",
        "formatacao_artigo_lc95",
        "palavra_repetida",
        "paragrafo_unico_com_numerado",
        "paragrafo_unico_numerado",
        *_DUP_CATEGORY_TIPO.keys(),
        *_SALTO_CATEGORY_TIPO.keys(),
    }
)


def _dtree(nums: list[int]) -> str:
    if not nums:
        return ".leaf"
    mid = len(nums) // 2
    left = _dtree(nums[:mid])
    right = _dtree(nums[mid + 1 :])
    return f"(.node {left} {nums[mid]} {right})"


def _artigo_lit(a: dict) -> str:
    rev = "true" if a["revogado"] else "false"
    pars = _dtree(a.get("paragrafos", []))
    pars_rev = _dtree(a.get("paragrafos_revogados", []))
    has_pars = "true" if a.get("paragrafos") else "false"
    return (
        f"{{ num := {a['num']}, revogado := {rev}, "
        f"paragrafosEnumerados := {has_pars}, paragrafos := {pars}, "
        f"paragrafosRevogados := {pars_rev}, "
        f"incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf }}"
    )


def _atree(artigos: list[dict]) -> str:
    if not artigos:
        return ".leaf"
    mid = len(artigos) // 2
    left = _atree(artigos[:mid])
    right = _atree(artigos[mid + 1 :])
    return f"(.node {left} {_artigo_lit(artigos[mid])} {right})"


def _escape_lean_str(s: str) -> str:
    out: list[str] = []
    for ch in s:
        if ch == "\\":
            out.append("\\\\")
        elif ch == '"':
            out.append('\\"')
        elif ch == "\n":
            out.append("\\n")
        elif ch == "\r":
            out.append("\\r")
        elif ch == "\t":
            out.append("\\t")
        elif ord(ch) < 0x20:
            out.append(f"\\x{ord(ch):02x}")
        else:
            out.append(ch)
    return "".join(out)


def _tipo_fonte_lean(tipo_fonte: str) -> str:
    if tipo_fonte == "texto_extraido":
        return ".textoExtraido"
    if tipo_fonte == "catalogo_sapl":
        return ".catalogoSapl"
    if tipo_fonte == "votacao_sapl":
        return ".votacaoSapl"
    if tipo_fonte == "config_quorum":
        return ".configQuorum"
    raise ValueError(f"Unsupported tipo_fonte: {tipo_fonte!r}")


def _fonte_trecho_lit(ev: dict) -> str:
    inicio = int(ev["inicio"])
    fim = int(ev["fim"])
    linha_inicio = int(ev["linha_inicio"])
    linha_fim = int(ev["linha_fim"])
    if inicio < 0 or fim < inicio:
        raise ValueError(f"Invalid evidence offsets: inicio={inicio}, fim={fim}")
    if linha_inicio < 1 or linha_fim < linha_inicio:
        raise ValueError(f"Invalid evidence lines: linha_inicio={linha_inicio}, linha_fim={linha_fim}")
    ponteiro = _escape_lean_str(str(ev.get("ponteiro_json") or ""))
    return (
        f"{{ papel := \"{_escape_lean_str(str(ev['papel']))}\", "
        f"tipoFonte := {_tipo_fonte_lean(str(ev['tipo_fonte']))}, "
        f"urn := \"{_escape_lean_str(str(ev['urn']))}\", "
        f"sourceId := {int(ev['source_id'])}, "
        f"snapshot := \"{_escape_lean_str(str(ev['snapshot']))}\", "
        f"sha256 := \"{_escape_lean_str(str(ev['sha256']))}\", "
        f"trechoExato := \"{_escape_lean_str(str(ev['trecho_exato']))}\", "
        f"inicio := {inicio}, fim := {fim}, "
        f"linhaInicio := {linha_inicio}, linhaFim := {linha_fim}, "
        f"ponteiroJson := \"{ponteiro}\" }}"
    )


def _validate_text_source_locator(ev: dict, item: dict, item_id: str, label: str) -> None:
    quote = str(ev.get("trecho_exato") or "")
    digest = str(ev.get("sha256") or "")
    urn = str(ev.get("urn") or "")
    snapshot = str(ev.get("snapshot") or "")
    sid = ev.get("source_id")
    if not quote or not urn or not snapshot:
        raise ValueError(f"Verified claim {item_id} has incomplete {label} source evidence")
    if len(digest) != 64 or any(c not in "0123456789abcdef" for c in digest):
        raise ValueError(f"Verified claim {item_id} has invalid {label} sha256: {digest!r}")
    if type(sid) is not int or sid <= 0:
        raise ValueError(f"Verified claim {item_id} has invalid {label} source_id: {sid!r}")
    if snapshot != f"txt/{sid}.txt":
        raise ValueError(
            f"Verified claim {item_id} {label} snapshot {snapshot!r} does not match txt/{sid}.txt"
        )
    urn_origem = str(item.get("urn_origem") or "")
    if urn_origem and urn != urn_origem:
        raise ValueError(
            f"Verified claim {item_id} {label} urn {urn!r} disagrees with urn_origem {urn_origem!r}"
        )
    inicio = ev.get("inicio")
    fim = ev.get("fim")
    if type(inicio) is not int or type(fim) is not int or inicio < 0 or fim - inicio != len(quote):
        raise ValueError(
            f"Verified claim {item_id} {label} span [{inicio}, {fim}) does not match quote length {len(quote)}"
        )
    linha_inicio = ev.get("linha_inicio")
    linha_fim = ev.get("linha_fim")
    if (
        type(linha_inicio) is not int
        or type(linha_fim) is not int
        or linha_inicio < 1
        or linha_fim < linha_inicio
    ):
        raise ValueError(
            f"Verified claim {item_id} {label} line range [{linha_inicio}, {linha_fim}] is invalid"
        )


def _find_recorte_evidence(evidencias: list[dict], item: dict, item_id: str) -> dict:
    recortes = [ev for ev in evidencias if ev.get("papel") == "recorte_estrutural"]
    if len(recortes) != 1:
        raise ValueError(
            f"Verified structural claim {item_id} must have exactly 1 'recorte_estrutural' evidence, found {len(recortes)}"
        )
    recorte = recortes[0]
    if recorte.get("tipo_fonte") != "texto_extraido":
        raise ValueError(
            f"Verified structural claim {item_id} 'recorte_estrutural' must use tipo_fonte='texto_extraido'"
        )
    _validate_text_source_locator(recorte, item, item_id, "recorte_estrutural")
    companions = [
        ev for ev in evidencias if ev is not recorte and ev.get("tipo_fonte") == "texto_extraido"
    ]
    if not companions:
        raise ValueError(
            f"Verified structural claim {item_id} is missing companion text evidence for 'recorte_estrutural'"
        )
    for comp in companions:
        for field_name in ("urn", "source_id", "snapshot", "sha256"):
            if comp.get(field_name) != recorte.get(field_name):
                raise ValueError(
                    f"Verified structural claim {item_id} 'recorte_estrutural' disagrees with companion evidence on {field_name!r}"
                )
    return recorte


def _validate_item_evidence(item: dict) -> tuple[str, list[dict]]:
    extracao = item.get("extracao", "nao_verificada")
    evidencias = item.get("evidencias") or []
    item_id = item.get("id", "<unknown>")
    if extracao not in ("verificada_no_kernel", "nao_verificada"):
        raise ValueError(f"Unsupported extracao mode for {item_id}: {extracao!r}")
    if extracao == "verificada_no_kernel":
        cat = item.get("categoria")
        if cat not in _VERIFIED_CATEGORIES:
            raise ValueError(
                f"Category {cat!r} cannot use extracao='verificada_no_kernel' ({item_id})"
            )
        if not evidencias:
            raise ValueError(f"Verified claim {item_id} is missing source evidence")
        if cat == "data_impossivel":
            ev0 = evidencias[0]
            quote = str(ev0.get("trecho_exato") or "")
            digest = str(ev0.get("sha256") or "")
            if not quote or not digest:
                raise ValueError(f"Verified claim {item_id} has incomplete source evidence")
            payload = item["payload"]
            expected = (int(payload["dia"]), int(payload["mes"]), int(payload["ano"]))
            decoded = decode_written_date_strict(quote)
            if decoded != expected:
                raise ValueError(
                    f"Verified claim {item_id} source quote {quote!r} decodes to {decoded}, expected {expected}"
                )
        elif cat == "formatacao_artigo_lc95":
            if len(evidencias) != 2:
                raise ValueError(
                    f"Verified claim {item_id} requires exactly 2 evidence records, got {len(evidencias)}"
                )
            art_ev, data_ev = evidencias[0], evidencias[1]
            if art_ev.get("papel") != "artigo_formatacao" or art_ev.get("tipo_fonte") != "texto_extraido":
                raise ValueError(f"Verified claim {item_id} has invalid heading evidence role/type")
            if (
                data_ev.get("papel") != "metadado_sancao"
                or data_ev.get("tipo_fonte") != "catalogo_sapl"
                or data_ev.get("ponteiro_json") != "/data"
            ):
                raise ValueError(f"Verified claim {item_id} has invalid sanction metadata evidence")
            art_quote = str(art_ev.get("trecho_exato") or "")
            art_digest = str(art_ev.get("sha256") or "")
            art_urn = str(art_ev.get("urn") or "")
            data_quote = str(data_ev.get("trecho_exato") or "")
            data_digest = str(data_ev.get("sha256") or "")
            data_urn = str(data_ev.get("urn") or "")
            if not art_quote or not art_digest or not art_urn or not data_quote or not data_digest or not data_urn:
                raise ValueError(f"Verified claim {item_id} has incomplete source evidence")
            for ev_label, ev_rec, ev_quote in (
                ("heading", art_ev, art_quote),
                ("sanction", data_ev, data_quote),
            ):
                inicio = ev_rec.get("inicio")
                fim = ev_rec.get("fim")
                if (
                    type(inicio) is not int
                    or type(fim) is not int
                    or inicio < 0
                    or fim - inicio != len(ev_quote)
                ):
                    raise ValueError(
                        f"Verified claim {item_id} {ev_label} span [{inicio}, {fim}) "
                        f"does not match quote length {len(ev_quote)}"
                    )
            art_sid = art_ev.get("source_id")
            data_sid = data_ev.get("source_id")
            if type(art_sid) is not int or type(data_sid) is not int or art_sid != data_sid or art_urn != data_urn:
                raise ValueError(f"Verified claim {item_id} has mismatched source identity across evidence records")
            payload = item.get("payload")
            if not isinstance(payload, dict):
                raise ValueError(f"Verified claim {item_id} has invalid payload")
            numero = payload.get("numero")
            usa_prefixo_art = payload.get("usa_prefixo_art")
            usa_ordinal = payload.get("usa_ordinal")
            data_sancao = payload.get("data_sancao")
            if (
                type(numero) is not int
                or numero <= 0
                or type(usa_prefixo_art) is not bool
                or type(usa_ordinal) is not bool
                or type(data_sancao) is not int
            ):
                raise ValueError(f"Verified claim {item_id} has invalid payload types")
            decoded_head = decode_lc95_article_heading_strict(art_quote)
            expected_head = (numero, usa_prefixo_art, usa_ordinal)
            if decoded_head != expected_head:
                raise ValueError(
                    f"Verified claim {item_id} heading quote {art_quote!r} decodes to {decoded_head}, expected {expected_head}"
                )
            decoded_sancao = decode_sanction_date_strict(data_quote)
            if decoded_sancao != data_sancao:
                raise ValueError(
                    f"Verified claim {item_id} sanction quote {data_quote!r} decodes to {decoded_sancao}, expected {data_sancao}"
                )
            if data_sancao < LC95_EFFECTIVE_DATE:
                raise ValueError(
                    f"Verified claim {item_id} sanction date {data_sancao} precedes LC 95 cutoff {LC95_EFFECTIVE_DATE}"
                )
            valid_fmt = usa_prefixo_art and ((numero <= 9 and usa_ordinal) or (numero >= 10 and not usa_ordinal))
            if valid_fmt:
                raise ValueError(
                    f"Verified claim {item_id} payload {expected_head} does not violate LC 95 article formatting"
                )
        elif cat == "palavra_repetida":
            ev0 = evidencias[0]
            if ev0.get("tipo_fonte") != "texto_extraido" or ev0.get("papel") != "palavra_repetida":
                raise ValueError(f"Verified claim {item_id} has invalid palavra_repetida evidence")
            _validate_text_source_locator(ev0, item, item_id, "palavra_repetida")
            quote = str(ev0.get("trecho_exato") or "")
            payload = item["payload"]
            palavras = payload.get("palavras") or []
            if len(palavras) != 2 or not palavras[0] or palavras[0] != palavras[1]:
                raise ValueError(f"Verified claim {item_id} has invalid palavras payload: {palavras!r}")
            decoded_pair = decode_repeated_word_pair_strict(quote)
            if decoded_pair != (str(palavras[0]), str(palavras[1])):
                raise ValueError(
                    f"Verified claim {item_id} quote {quote!r} decodes to {decoded_pair}, expected {(palavras[0], palavras[1])}"
                )
        elif cat in _DUP_CATEGORY_TIPO:
            recorte = _find_recorte_evidence(evidencias, item, item_id)
            tipo = _DUP_CATEGORY_TIPO[cat]
            payload = item["payload"]
            dups = [int(d) for d in payload.get("duplicados") or []]
            if not verify_duplicado_recorte_strict(str(recorte["trecho_exato"]), tipo, dups):
                raise ValueError(
                    f"Verified duplicate claim {item_id} ({cat}) failed strict structural verification for {dups}"
                )
        elif cat in _SALTO_CATEGORY_TIPO:
            recorte = _find_recorte_evidence(evidencias, item, item_id)
            tipo = _SALTO_CATEGORY_TIPO[cat]
            payload = item["payload"]
            ant = int(payload["anterior"])
            post = int(payload["posterior"])
            if not verify_salto_recorte_strict(str(recorte["trecho_exato"]), tipo, ant, post):
                raise ValueError(
                    f"Verified gap claim {item_id} ({cat}) failed strict structural verification for ({ant}, {post})"
                )
        elif cat == "paragrafo_unico_com_numerado":
            recorte = _find_recorte_evidence(evidencias, item, item_id)
            payload = item["payload"]
            pars = [int(p) for p in payload.get("paragrafos") or []]
            if not verify_coexistencia_paragrafo_unico_strict(str(recorte["trecho_exato"]), pars):
                raise ValueError(
                    f"Verified claim {item_id} ({cat}) failed strict structural verification for {pars}"
                )
        elif cat == "paragrafo_unico_numerado":
            recorte = _find_recorte_evidence(evidencias, item, item_id)
            art = int(item["artigo"])
            if not verify_paragrafo_unico_numerado_strict(str(recorte["trecho_exato"]), art):
                raise ValueError(
                    f"Verified claim {item_id} ({cat}) failed strict structural verification for artigo {art}"
                )
    return extracao, evidencias


def _render_module(
    mod: str,
    items: list[dict],
    seen_theorems: set[str] | None = None,
) -> tuple[str, int]:
    lines = [
        "import BrLaw.Model",
        "import BrLaw.Texto",
        "import BrLaw.Historico",
        "import BrLaw.Regras",
        "import BrLaw.Evidencia",
        "import BrLaw.Quorum",
        "",
        "/-!",
        f"# BrLaw.Achados.{mod}",
        "",
        "Arquivo gerado automaticamente por `scripts/gen_lean.py`.",
        "Cada achado gera uma proposição para checagem pelo kernel (`decide +kernel`),",
        "distinguindo extração verificada no kernel (`DataExtraidaConfere`,",
        "`ArtigoFormatacaoLC95Confere`, `PalavraRepetidaExtraidaConfere`,",
        "`DuplicadoExtraidoConfere`, `SaltoExtraidoConfere`,",
        "`CoexistenciaParagrafoUnicoConfere`, `ParagrafoUnicoNumeradoConfere`) de",
        "regras sobre dados extraídos sem prova da extração (`RegraSobreDadosExtraidos`).",
        "-/",
        f"namespace BrLaw.Achados.{mod}",
        "",
    ]

    seen = seen_theorems if seen_theorems is not None else set()
    count = 0
    for item in items:
        cat = item["categoria"]
        thm = item.get("teorema") or ""
        if not thm or thm in seen:
            raise ValueError(f"Teorema duplicado ou vazio: {thm!r} (achado {item.get('id', '?')})")
        seen.add(thm)
        payload = item["payload"]
        extracao, evidencias = _validate_item_evidence(item)
        comment = " ".join(
            f"{item['id']} | {item['norma_origem']} | {extracao} | {item['detalhe']}".split()
        )
        lines.append(f"-- {comment}")

        if extracao == "verificada_no_kernel":
            if cat == "data_impossivel":
                ev_lit = _fonte_trecho_lit(evidencias[0])
                lines.append(f"def {thm}_evidencia : BrLaw.Evidencia.FonteTrecho := {ev_lit}")
                lines.append(
                    f"theorem {thm} : BrLaw.Evidencia.DataExtraidaConfere {thm}_evidencia "
                    f"{payload['dia']} {payload['mes']} {payload['ano']} := by decide +kernel"
                )
            elif cat == "formatacao_artigo_lc95":
                art_lit = _fonte_trecho_lit(evidencias[0])
                sancao_lit = _fonte_trecho_lit(evidencias[1])
                pref = "true" if payload["usa_prefixo_art"] else "false"
                ordi = "true" if payload["usa_ordinal"] else "false"
                lines.append(f"def {thm}_cabecalho : BrLaw.Evidencia.FonteTrecho := {art_lit}")
                lines.append(f"def {thm}_sancao : BrLaw.Evidencia.FonteTrecho := {sancao_lit}")
                lines.append(
                    f"theorem {thm} : BrLaw.Evidencia.ArtigoFormatacaoLC95Confere "
                    f"{thm}_cabecalho {thm}_sancao "
                    f"{payload['numero']} {pref} {ordi} {payload['data_sancao']} := by decide +kernel"
                )
            elif cat == "palavra_repetida":
                ev_lit = _fonte_trecho_lit(evidencias[0])
                p1 = _escape_lean_str(str(payload["palavras"][0]))
                p2 = _escape_lean_str(str(payload["palavras"][1]))
                lines.append(f"def {thm}_evidencia : BrLaw.Evidencia.FonteTrecho := {ev_lit}")
                lines.append(
                    f'theorem {thm} : BrLaw.Evidencia.PalavraRepetidaExtraidaConfere {thm}_evidencia '
                    f'"{p1}" "{p2}" := by decide +kernel'
                )
            elif cat in _DUP_CATEGORY_TIPO:
                recorte = _find_recorte_evidence(evidencias, item, item["id"])
                ev_lit = _fonte_trecho_lit(recorte)
                tipo = _DUP_CATEGORY_TIPO[cat]
                dups = ", ".join(str(int(d)) for d in payload["duplicados"])
                lines.append(f"def {thm}_evidencia : BrLaw.Evidencia.FonteTrecho := {ev_lit}")
                lines.append(
                    f"theorem {thm} : BrLaw.Evidencia.DuplicadoExtraidoConfere {thm}_evidencia "
                    f".{tipo} [{dups}] := by decide +kernel"
                )
            elif cat in _SALTO_CATEGORY_TIPO:
                recorte = _find_recorte_evidence(evidencias, item, item["id"])
                ev_lit = _fonte_trecho_lit(recorte)
                tipo = _SALTO_CATEGORY_TIPO[cat]
                lines.append(f"def {thm}_evidencia : BrLaw.Evidencia.FonteTrecho := {ev_lit}")
                lines.append(
                    f"theorem {thm} : BrLaw.Evidencia.SaltoExtraidoConfere {thm}_evidencia "
                    f".{tipo} {int(payload['anterior'])} {int(payload['posterior'])} := by decide +kernel"
                )
            elif cat == "paragrafo_unico_com_numerado":
                recorte = _find_recorte_evidence(evidencias, item, item["id"])
                ev_lit = _fonte_trecho_lit(recorte)
                ps = ", ".join(str(int(p)) for p in payload["paragrafos"])
                lines.append(f"def {thm}_evidencia : BrLaw.Evidencia.FonteTrecho := {ev_lit}")
                lines.append(
                    f"theorem {thm} : BrLaw.Evidencia.CoexistenciaParagrafoUnicoConfere {thm}_evidencia "
                    f"[{ps}] := by decide +kernel"
                )
            elif cat == "paragrafo_unico_numerado":
                recorte = _find_recorte_evidence(evidencias, item, item["id"])
                ev_lit = _fonte_trecho_lit(recorte)
                lines.append(f"def {thm}_evidencia : BrLaw.Evidencia.FonteTrecho := {ev_lit}")
                lines.append(
                    f"theorem {thm} : BrLaw.Evidencia.ParagrafoUnicoNumeradoConfere {thm}_evidencia "
                    f"{int(item['artigo'])} := by decide +kernel"
                )
            else:
                raise ValueError(
                    f"Category {cat!r} cannot emit a verified Lean witness ({item.get('id', '?')})"
                )
            count += 1
        else:
            ev_list = ", ".join(_fonte_trecho_lit(ev) for ev in evidencias)
            lines.append(f"def {thm}_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ev_list}]")
            rule_prop: str | None = None
            if cat == "data_impossivel":
                rule_prop = (
                    f"BrLaw.Texto.dataValida {payload['dia']} {payload['mes']} {payload['ano']} = false"
                )
            elif cat == "prazo_vencido_na_publicacao":
                rule_prop = (
                    f"BrLaw.Texto.prazoVencidoNaPublicacao {payload['prazo']} {payload['publicacao']} = true"
                )
            elif cat == "palavra_repetida":
                ws = ", ".join(f'"{_escape_lean_str(w)}"' for w in payload["palavras"])
                rule_prop = f"BrLaw.Texto.palavrasRepetidas [{ws}] = [0]"
            elif cat == "numeracao_duplicada":
                xs = ", ".join(str(x) for x in payload["artigos_ordem"])
                dup0 = payload["duplicados"][0]
                rule_prop = f"(BrLaw.duplicados [{xs}]).contains {dup0} = true"
            elif cat in ("remissao_norma_revogada", "remissao_artigo_revogado", "remissao_artigo_inexistente"):
                rev = "true" if payload["revogada"] else "false"
                ver = "true" if payload["verificavel"] else "false"
                op = "true" if payload["anexos_opacos"] else "false"
                atree = _atree(payload["artigos"])
                rem = payload["remissao"]
                esp = payload["esperado"]
                lines.append(f"def {thm}_alvo : BrLaw.Norma :=")
                lines.append(
                    f"  {{ revogada := {rev}, artigos := {atree}, somenteOriginal := .leaf, "
                    f"anexos := .leaf, verificavel := {ver}, anexosOpacos := {op} }}"
                )
                rule_prop = (
                    f"BrLaw.avaliar {thm}_alvo "
                    f"⟨1, {rem['artigo']}, {rem['paragrafo']}, {rem['inciso']}⟩ = .{esp}"
                )
            elif cat == "hierarquia_normativa":
                rule_prop = f"BrLaw.Regras.podeAlterar .{payload['origem']} .{payload['alvo']} = false"
            elif cat == "paragrafo_unico_com_numerado":
                ps = ", ".join(str(x) for x in payload["paragrafos"])
                rule_prop = f"BrLaw.Regras.conflitoParagrafoUnico [{ps}] = true"
            elif cat == "revogacao_duplicada":
                rule_prop = f"BrLaw.Regras.revogacaoDuplicada {payload['primeira']} {payload['segunda']} = true"
            elif cat == "remissao_futura":
                rule_prop = f"BrLaw.Regras.remissaoFutura {payload['data_origem']} {payload['data_alvo']} = true"
            elif cat == "credito_adicional_soma_incorreta":
                ps = ", ".join(str(x) for x in payload["parcelas"])
                rule_prop = f"BrLaw.Regras.somaConfere {payload['declarado']} [{ps}] = false"
            elif cat == "publicacao_anterior_sancao":
                rule_prop = (
                    f"BrLaw.Regras.publicacaoAnteriorSancao "
                    f"{payload['data_sancao']} {payload['data_publicacao']} = true"
                )
            elif cat == "clausula_revogacao_generica":
                rule_prop = f"BrLaw.Regras.clausulaRevogacaoGenericaProibida {payload['data_norma']} = true"
            elif cat == "formatacao_artigo_lc95":
                pref = "true" if payload["usa_prefixo_art"] else "false"
                ordi = "true" if payload["usa_ordinal"] else "false"
                rule_prop = f"BrLaw.Regras.formatacaoArtigoLC95Valida {payload['numero']} {pref} {ordi} = false"
            elif cat == "paragrafo_unico_numerado":
                ativos = ", ".join(str(x) for x in payload["ativos"])
                revs = ", ".join(str(x) for x in payload["revogados"])
                rule_prop = f"BrLaw.Regras.paragrafoNumeradoIsolado [{ativos}] [{revs}] = true"
            elif cat in ("paragrafo_duplicado", "inciso_duplicado", "alinea_duplicada"):
                xs = ", ".join(str(x) for x in payload["sequencia"])
                dup0 = payload["duplicados"][0]
                rule_prop = f"(BrLaw.duplicados [{xs}]).contains {dup0} = true"
            elif cat in (
                "salto_numeracao_artigo",
                "salto_numeracao_paragrafo",
                "salto_numeracao_inciso",
                "salto_numeracao_alinea",
            ):
                xs = ", ".join(str(x) for x in payload["sequencia"])
                ant = payload["anterior"]
                post = payload["posterior"]
                rule_prop = f"(BrLaw.saltos [{xs}]).contains ({ant}, {post}) = true"
            elif cat == "numeral_extenso_divergente":
                rule_prop = f"({payload['numerico']} : Nat) ≠ {payload['por_extenso']}"
            elif cat == "quorum_insuficiente":
                rule_prop = (
                    f"BrLaw.Quorum.avaliar .{payload['regra']} "
                    f"(some {payload['membros']}) "
                    f"(some ⟨{payload['sim']}, {payload['nao']}, {payload['abstencoes']}⟩) "
                    f"= .insuficiente"
                )
            elif cat == "multa_faixa_invertida":
                rule_prop = f"BrLaw.Regras.faixaOrdenada {payload['min_value']} {payload['max_value']} = false"
            elif cat == "multa_faixas_incompativeis":
                rule_prop = (
                    f"BrLaw.Regras.faixasCompativeis "
                    f"{payload['lo1']} {payload['hi1']} {payload['lo2']} {payload['hi2']} = false"
                )
            else:
                raise ValueError(
                    f"Categoria desconhecida para geração Lean: {cat!r} (achado {item.get('id', '?')})"
                )

            lines.append(
                f"theorem {thm} : BrLaw.Evidencia.RegraSobreDadosExtraidos {thm}_evidencias "
                f"({rule_prop}) := by decide +kernel"
            )
            count += 1

        lines.append("")

    lines.append(f"end BrLaw.Achados.{mod}")
    lines.append("")
    return "\n".join(lines), count


def _render_fine_witnesses(mod: str, fine_audit: dict) -> tuple[str, int]:
    """Render passing-witness theorems for ordered fine ranges and compatible pairs."""
    ordered_ranges = [
        r for r in fine_audit.get("ranges", []) if r.get("operative") and r.get("ordered")
    ]
    compat_pairs = [p for p in fine_audit.get("pairs", []) if p.get("compatible")]
    if not ordered_ranges and not compat_pairs:
        return "", 0

    lines = [
        "import BrLaw.Regras",
        "",
        "/-!",
        f"# BrLaw.Achados.{mod}",
        "",
        "Provas de testemunho positivo para faixas de multa ordenadas e pares compatíveis.",
        "Não alteram a contagem de achados problemáticos.",
        "-/",
        f"namespace BrLaw.Achados.{mod}",
        "",
    ]
    count = 0
    for idx, r in enumerate(ordered_ranges, start=1):
        lines.append(
            f"-- {r['norma']} | art={r['artigo']} par={r['paragrafo']} inc={r['inciso']} | {r['unit']}"
        )
        lines.append(
            f"theorem faixa_ok_{idx:05d} : BrLaw.Regras.faixaOrdenada "
            f"{r['min_value']} {r['max_value']} = true := by decide +kernel"
        )
        lines.append("")
        count += 1

    for idx, p in enumerate(compat_pairs, start=1):
        lines.append(
            f"-- {p['norma1']} x {p['norma2']} | {p['unit']} | {p['liable_party']}"
        )
        lines.append(
            f"theorem faixas_comp_ok_{idx:05d} : BrLaw.Regras.faixasCompativeis "
            f"{p['lo1']} {p['hi1']} {p['lo2']} {p['hi2']} = true := by decide +kernel"
        )
        lines.append("")
        count += 1

    lines.append(f"end BrLaw.Achados.{mod}")
    lines.append("")
    return "\n".join(lines), count


def generate_lean(
    achados_path: Path,
    repo_root: Path,
    module_name: str = "Mcr",
    shard_size: int = 80,
) -> int:
    """Generate BrLaw/Achados/<module_name>[NNN].lean and update BrLaw/Achados.lean."""
    achados = json.loads(achados_path.read_text(encoding="utf-8"))

    # Render and validate all modules in memory before mutating any generated files.
    rendered_modules: list[tuple[str, str]] = []
    seen_theorems: set[str] = set()
    total = 0

    if len(achados) <= shard_size:
        content, n = _render_module(module_name, achados, seen_theorems=seen_theorems)
        rendered_modules.append((module_name, content))
        total += n
    else:
        for idx in range(0, len(achados), shard_size):
            shard_mod = f"{module_name}{(idx // shard_size) + 1:03d}"
            content, n = _render_module(
                shard_mod,
                achados[idx : idx + shard_size],
                seen_theorems=seen_theorems,
            )
            rendered_modules.append((shard_mod, content))
            total += n

    if total != len(achados):
        raise ValueError(f"Contagem de teoremas gerados ({total}) difere dos achados ({len(achados)})")

    faixas_path = achados_path.parent / "faixas_multa.json"
    if faixas_path.exists():
        fine_audit = json.loads(faixas_path.read_text(encoding="utf-8"))
        witness_mod = f"{module_name}Faixas"
        witness_content, witness_n = _render_fine_witnesses(witness_mod, fine_audit)
        if witness_n > 0:
            rendered_modules.append((witness_mod, witness_content))

    modules = [mod for mod, _ in rendered_modules]
    root_lines = [
        "import BrLaw.Model",
        "import BrLaw.Texto",
        "import BrLaw.Historico",
        "import BrLaw.Regras",
        "import BrLaw.Evidencia",
        "import BrLaw.Quorum",
    ]
    for mod in modules:
        root_lines.append(f"import BrLaw.Achados.{mod}")
    root_lines.append("")
    root_content = "\n".join(root_lines)

    out_dir = repo_root / "BrLaw" / "Achados"
    out_dir.mkdir(parents=True, exist_ok=True)
    for old in out_dir.glob(f"{module_name}*.lean"):
        old.unlink()

    for mod, content in rendered_modules:
        (out_dir / f"{mod}.lean").write_text(content, encoding="utf-8")

    root_file = repo_root / "BrLaw" / "Achados.lean"
    root_file.write_text(root_content, encoding="utf-8")
    return total
