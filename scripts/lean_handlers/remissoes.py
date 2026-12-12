"""Lean category handlers for the Remissoes family (BrLaw.Evidencia.Remissoes / BrLaw.Regras.Remissoes)."""

from __future__ import annotations

from scripts.analyze import (
    decode_article_header_strict,
    decode_citation_strict,
    decode_device_citation_strict,
    decode_repeal_clause_strict,
    verify_remissao_dispositivo_duplicado_alvo_strict,
)
from scripts.lean_handlers.common import (
    CategoryHandler,
    _atree,
    _base_data_lean,
    _check_ev_kind,
    _emit_recorte_theorem,
    _escape_lean_str,
    _evidencia_catalogo_lit,
    _fonte_trecho_lit,
    _index_verified_evidences,
    _require_catalog_group,
    _require_role,
    _resultado_temporal_lean,
)


def _validate_remissao_norma_revogada(
    item: dict, payload: dict, evidencias: list[dict], item_id: str
) -> None:
    by_papel = _index_verified_evidences(evidencias, item_id)
    cit_ev = _require_role(by_papel, "remissao_origem", item_id)
    rev_ev = _require_role(by_papel, "revogacao_alvo", item_id)
    _require_catalog_group(by_papel, "cat_origem", item_id)
    _require_catalog_group(by_papel, "cat_alvo", item_id)
    _require_catalog_group(by_papel, "cat_revogadora", item_id)
    _base_data_lean(str(payload.get("base_data") or ""), item_id)
    _resultado_temporal_lean(str(payload.get("resultado_temporal") or ""), item_id)
    if int(payload.get("data_corte") or 0) <= 0:
        raise ValueError(f"Verified claim {item_id} is missing valid data_corte")
    rem = payload["remissao"]
    dec_cit = decode_citation_strict(str(cit_ev["trecho_exato"]))
    if (
        dec_cit is None
        or dec_cit["artigo"] != int(rem["artigo"])
        or dec_cit["paragrafo"] != int(rem["paragrafo"])
    ):
        raise ValueError(
            f"Verified claim {item_id} citation quote does not decode to expected target"
        )
    dec_rev = decode_repeal_clause_strict(str(rev_ev["trecho_exato"]))
    if dec_rev is None or dec_rev["artigo"] != 0:
        raise ValueError(
            f"Verified claim {item_id} repeal quote is not an operative whole-norm repeal"
        )


def _render_verified_remissao_norma_revogada(
    lines: list[str],
    item: dict,
    thm: str,
    payload: dict,
    evidencias: list[dict],
    by_papel: dict[str, dict],
) -> None:
    rem = payload["remissao"]
    base_lean = _base_data_lean(str(payload["base_data"]), item["id"])
    res_lean = _resultado_temporal_lean(str(payload["resultado_temporal"]), item["id"])
    lines.append(
        f"def {thm}_citacao : BrLaw.Evidencia.FonteTrecho := {_fonte_trecho_lit(by_papel['remissao_origem'])}"
    )
    lines.append(
        f"def {thm}_cat_orig : BrLaw.Evidencia.EvidenciaCatalogo := {_evidencia_catalogo_lit(by_papel, 'cat_origem')}"
    )
    lines.append(
        f"def {thm}_cat_alvo : BrLaw.Evidencia.EvidenciaCatalogo := {_evidencia_catalogo_lit(by_papel, 'cat_alvo')}"
    )
    lines.append(
        f"def {thm}_revogacao : BrLaw.Evidencia.FonteTrecho := {_fonte_trecho_lit(by_papel['revogacao_alvo'])}"
    )
    lines.append(
        f"def {thm}_cat_rev : BrLaw.Evidencia.EvidenciaCatalogo := {_evidencia_catalogo_lit(by_papel, 'cat_revogadora')}"
    )
    lines.append(
        f"theorem {thm} : BrLaw.Evidencia.RemissaoNormaRevogadaConfere "
        f"{thm}_citacao {thm}_cat_orig {thm}_cat_alvo {thm}_revogacao {thm}_cat_rev "
        f"{base_lean} {int(payload['data_corte'])} {int(rem['artigo'])} {int(rem['paragrafo'])} "
        f"{res_lean} := by decide +kernel"
    )


def _validate_remissao_futura(
    item: dict, payload: dict, evidencias: list[dict], item_id: str
) -> None:
    by_papel = _index_verified_evidences(evidencias, item_id)
    cit_ev = _require_role(by_papel, "remissao_origem", item_id)
    _require_catalog_group(by_papel, "cat_origem", item_id)
    _require_catalog_group(by_papel, "cat_alvo", item_id)
    dec_cit = decode_citation_strict(str(cit_ev["trecho_exato"]))
    art_exp = int(payload.get("artigo", item.get("artigo", 0)))
    par_exp = int(payload.get("paragrafo", item.get("paragrafo", 0)))
    if (
        dec_cit is None
        or dec_cit["artigo"] != art_exp
        or dec_cit["paragrafo"] != par_exp
    ):
        raise ValueError(
            f"Verified claim {item_id} citation quote does not decode to expected target"
        )
    if int(payload["data_origem"]) >= int(payload["data_alvo"]):
        raise ValueError(
            f"Verified claim {item_id} does not satisfy data_origem < data_alvo"
        )


def _render_verified_remissao_futura(
    lines: list[str],
    item: dict,
    thm: str,
    payload: dict,
    evidencias: list[dict],
    by_papel: dict[str, dict],
) -> None:
    art_val = int(payload.get("artigo", item.get("artigo", 0)))
    par_val = int(payload.get("paragrafo", item.get("paragrafo", 0)))
    lines.append(
        f"def {thm}_citacao : BrLaw.Evidencia.FonteTrecho := {_fonte_trecho_lit(by_papel['remissao_origem'])}"
    )
    lines.append(
        f"def {thm}_cat_orig : BrLaw.Evidencia.EvidenciaCatalogo := {_evidencia_catalogo_lit(by_papel, 'cat_origem')}"
    )
    lines.append(
        f"def {thm}_cat_alvo : BrLaw.Evidencia.EvidenciaCatalogo := {_evidencia_catalogo_lit(by_papel, 'cat_alvo')}"
    )
    lines.append(
        f"theorem {thm} : BrLaw.Evidencia.RemissaoFuturaConfere "
        f"{thm}_citacao {thm}_cat_orig {thm}_cat_alvo "
        f"{art_val} {par_val} {int(payload['data_origem'])} {int(payload['data_alvo'])} "
        f":= by decide +kernel"
    )


def _render_unverified_remissao_futura(
    lines: list[str], item: dict, thm: str, payload: dict
) -> str:
    return f"BrLaw.Regras.remissaoFutura {payload['data_origem']} {payload['data_alvo']} = true"


def _validate_revogacao_duplicada(
    item: dict, payload: dict, evidencias: list[dict], item_id: str
) -> None:
    by_papel = _index_verified_evidences(evidencias, item_id)
    rev1_ev = _require_role(by_papel, "primeira_revogacao", item_id)
    rev2_ev = _require_role(by_papel, "segunda_revogacao", item_id)
    _require_catalog_group(by_papel, "cat_alvo", item_id)
    _require_catalog_group(by_papel, "cat_rev1", item_id)
    _require_catalog_group(by_papel, "cat_rev2", item_id)
    _base_data_lean(str(payload.get("base_data") or ""), item_id)
    dec1 = decode_repeal_clause_strict(str(rev1_ev["trecho_exato"]))
    dec2 = decode_repeal_clause_strict(str(rev2_ev["trecho_exato"]))
    if dec1 is None or dec1["artigo"] != 0 or dec2 is None or dec2["artigo"] != 0:
        raise ValueError(
            f"Verified claim {item_id} repeal quotes must be operative whole-norm repeals"
        )
    if int(payload["primeira"]) >= int(payload["segunda"]):
        raise ValueError(
            f"Verified claim {item_id} does not satisfy primeira < segunda"
        )


def _render_verified_revogacao_duplicada(
    lines: list[str],
    item: dict,
    thm: str,
    payload: dict,
    evidencias: list[dict],
    by_papel: dict[str, dict],
) -> None:
    base_lean = _base_data_lean(str(payload["base_data"]), item["id"])
    lines.append(
        f"def {thm}_cat_alvo : BrLaw.Evidencia.EvidenciaCatalogo := {_evidencia_catalogo_lit(by_papel, 'cat_alvo')}"
    )
    lines.append(
        f"def {thm}_rev1 : BrLaw.Evidencia.FonteTrecho := {_fonte_trecho_lit(by_papel['primeira_revogacao'])}"
    )
    lines.append(
        f"def {thm}_cat_rev1 : BrLaw.Evidencia.EvidenciaCatalogo := {_evidencia_catalogo_lit(by_papel, 'cat_rev1')}"
    )
    lines.append(
        f"def {thm}_rev2 : BrLaw.Evidencia.FonteTrecho := {_fonte_trecho_lit(by_papel['segunda_revogacao'])}"
    )
    lines.append(
        f"def {thm}_cat_rev2 : BrLaw.Evidencia.EvidenciaCatalogo := {_evidencia_catalogo_lit(by_papel, 'cat_rev2')}"
    )
    lines.append(
        f"theorem {thm} : BrLaw.Evidencia.RevogacaoDuplicadaConfere "
        f"{thm}_cat_alvo {thm}_rev1 {thm}_cat_rev1 {thm}_rev2 {thm}_cat_rev2 "
        f"{base_lean} {int(payload['primeira'])} {int(payload['segunda'])} := by decide +kernel"
    )


def _render_unverified_revogacao_duplicada(
    lines: list[str], item: dict, thm: str, payload: dict
) -> str:
    return f"BrLaw.Regras.revogacaoDuplicada {payload['primeira']} {payload['segunda']} = true"


def _validate_remissao_artigo_revogado(
    item: dict, payload: dict, evidencias: list[dict], item_id: str
) -> None:
    by_papel = _index_verified_evidences(evidencias, item_id)
    cit_ev = _require_role(by_papel, "remissao_origem", item_id)
    art_ev = _require_role(by_papel, "artigo_alvo_revogado", item_id)
    rev_ev = _require_role(by_papel, "revogacao_artigo_alvo", item_id)
    _require_catalog_group(by_papel, "cat_origem", item_id)
    _require_catalog_group(by_papel, "cat_alvo", item_id)
    _require_catalog_group(by_papel, "cat_revogadora", item_id)
    _base_data_lean(str(payload.get("base_data") or ""), item_id)
    _resultado_temporal_lean(str(payload.get("resultado_temporal") or ""), item_id)
    if int(payload.get("data_corte") or 0) <= 0:
        raise ValueError(f"Verified claim {item_id} is missing valid data_corte")
    rem = payload["remissao"]
    art_exp = int(rem["artigo"])
    dec_cit = decode_citation_strict(str(cit_ev["trecho_exato"]))
    if (
        dec_cit is None
        or dec_cit["artigo"] != art_exp
        or dec_cit["paragrafo"] != int(rem["paragrafo"])
    ):
        raise ValueError(
            f"Verified claim {item_id} citation quote does not decode to expected article"
        )
    if decode_article_header_strict(str(art_ev["trecho_exato"])) != art_exp:
        raise ValueError(
            f"Verified claim {item_id} baseline article header does not match {art_exp}"
        )
    dec_rev = decode_repeal_clause_strict(str(rev_ev["trecho_exato"]))
    if dec_rev is None or dec_rev["artigo"] != art_exp:
        raise ValueError(
            f"Verified claim {item_id} article repeal quote does not match {art_exp}"
        )


def _render_verified_remissao_artigo_revogado(
    lines: list[str],
    item: dict,
    thm: str,
    payload: dict,
    evidencias: list[dict],
    by_papel: dict[str, dict],
) -> None:
    rem = payload["remissao"]
    base_lean = _base_data_lean(str(payload["base_data"]), item["id"])
    res_lean = _resultado_temporal_lean(str(payload["resultado_temporal"]), item["id"])
    lines.append(
        f"def {thm}_citacao : BrLaw.Evidencia.FonteTrecho := {_fonte_trecho_lit(by_papel['remissao_origem'])}"
    )
    lines.append(
        f"def {thm}_cat_orig : BrLaw.Evidencia.EvidenciaCatalogo := {_evidencia_catalogo_lit(by_papel, 'cat_origem')}"
    )
    lines.append(
        f"def {thm}_art_alvo : BrLaw.Evidencia.FonteTrecho := {_fonte_trecho_lit(by_papel['artigo_alvo_revogado'])}"
    )
    lines.append(
        f"def {thm}_cat_alvo : BrLaw.Evidencia.EvidenciaCatalogo := {_evidencia_catalogo_lit(by_papel, 'cat_alvo')}"
    )
    lines.append(
        f"def {thm}_rev_art : BrLaw.Evidencia.FonteTrecho := {_fonte_trecho_lit(by_papel['revogacao_artigo_alvo'])}"
    )
    lines.append(
        f"def {thm}_cat_rev : BrLaw.Evidencia.EvidenciaCatalogo := {_evidencia_catalogo_lit(by_papel, 'cat_revogadora')}"
    )
    lines.append(
        f"theorem {thm} : BrLaw.Evidencia.RemissaoArtigoRevogadoConfere "
        f"{thm}_citacao {thm}_cat_orig {thm}_art_alvo {thm}_cat_alvo {thm}_rev_art {thm}_cat_rev "
        f"{base_lean} {int(payload['data_corte'])} {int(rem['artigo'])} {int(rem['paragrafo'])} "
        f"{res_lean} := by decide +kernel"
    )


def _render_unverified_avaliar_remissao(
    lines: list[str], item: dict, thm: str, payload: dict
) -> str:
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
    return (
        f"BrLaw.avaliar {thm}_alvo "
        f"⟨1, {rem['artigo']}, {rem['paragrafo']}, {rem['inciso']}⟩ = .{esp}"
    )


def _validate_remissao_dispositivo_duplicado(
    item: dict, payload: dict, evidencias: list[dict], item_id: str
) -> None:
    by_papel = _index_verified_evidences(evidencias, item_id)
    cit_ev = _require_role(by_papel, "remissao_origem", item_id)
    alvo_ev = _require_role(by_papel, "recorte_estrutural", item_id)
    _check_ev_kind(cit_ev, "texto_extraido", "", item_id)
    _check_ev_kind(alvo_ev, "texto_extraido", "", item_id)
    modo = str(payload.get("modo") or "")
    if modo not in ("interna_explicita", "interna_nomeada", "externa"):
        raise ValueError(f"Verified claim {item_id} has invalid modo {modo!r}")
    caminho = payload.get("caminho")
    if not isinstance(caminho, dict):
        raise ValueError(f"Verified claim {item_id} is missing caminho dict")
    art = int(caminho.get("artigo", 0))
    par = int(caminho.get("paragrafo", 0))
    inc = int(caminho.get("inciso", 0))
    ali = int(caminho.get("alinea", 0))
    pos1 = payload.get("pos1")
    pos2 = payload.get("pos2")
    if type(pos1) is not int or type(pos2) is not int or not (0 <= pos1 < pos2):
        raise ValueError(
            f"Verified claim {item_id} has invalid target positions ({pos1!r}, {pos2!r})"
        )
    dec_cit = decode_device_citation_strict(str(cit_ev["trecho_exato"]))
    if (
        dec_cit is None
        or dec_cit["artigo"] != art
        or dec_cit["paragrafo"] != par
        or dec_cit["inciso"] != inc
        or dec_cit["alinea"] != ali
    ):
        raise ValueError(
            f"Verified claim {item_id} citation quote does not decode to expected caminho"
        )
    if modo == "interna_explicita":
        if dec_cit["modo"] != "interna_explicita":
            raise ValueError(
                f"Verified claim {item_id} expected interna_explicita citation"
            )
        if (
            cit_ev.get("source_id") != alvo_ev.get("source_id")
            or str(cit_ev.get("urn") or "") != str(alvo_ev.get("urn") or "")
            or str(cit_ev.get("snapshot") or "") != str(alvo_ev.get("snapshot") or "")
            or str(cit_ev.get("sha256") or "") != str(alvo_ev.get("sha256") or "")
            or not str(cit_ev.get("sha256") or "")
        ):
            raise ValueError(
                f"Verified claim {item_id} internal citation/target identity mismatch"
            )
    else:
        if dec_cit["modo"] != "nomeada":
            raise ValueError(
                f"Verified claim {item_id} expected named citation for modo {modo!r}"
            )
        _require_catalog_group(by_papel, "cat_origem", item_id)
        _require_catalog_group(by_papel, "cat_alvo", item_id)
        if modo == "interna_nomeada":
            if (
                cit_ev.get("source_id") != alvo_ev.get("source_id")
                or str(cit_ev.get("urn") or "") != str(alvo_ev.get("urn") or "")
                or str(cit_ev.get("snapshot") or "")
                != str(alvo_ev.get("snapshot") or "")
                or str(cit_ev.get("sha256") or "") != str(alvo_ev.get("sha256") or "")
            ):
                raise ValueError(
                    f"Verified claim {item_id} interna_nomeada identity mismatch"
                )
        else:
            if cit_ev.get("source_id") == alvo_ev.get("source_id") or str(
                cit_ev.get("urn") or ""
            ) == str(alvo_ev.get("urn") or ""):
                raise ValueError(
                    f"Verified claim {item_id} externa requires distinct source and target"
                )
    if not verify_remissao_dispositivo_duplicado_alvo_strict(
        str(alvo_ev["trecho_exato"]),
        {"artigo": art, "paragrafo": par, "inciso": inc, "alinea": ali},
        pos1,
        pos2,
    ):
        raise ValueError(
            f"Verified claim {item_id} failed strict target duplicate witness verification"
        )


def _render_verified_remissao_dispositivo_duplicado(
    lines: list[str],
    item: dict,
    thm: str,
    payload: dict,
    evidencias: list[dict],
    by_papel: dict[str, dict],
) -> None:
    modo = str(payload["modo"])
    caminho = payload["caminho"]
    art = int(caminho["artigo"])
    par = int(caminho["paragrafo"])
    inc = int(caminho["inciso"])
    ali = int(caminho["alinea"])
    pos1 = int(payload["pos1"])
    pos2 = int(payload["pos2"])
    lines.append(
        f"def {thm}_citacao : BrLaw.Evidencia.FonteTrecho := "
        f"{_fonte_trecho_lit(by_papel['remissao_origem'])}"
    )
    if modo == "interna_explicita":
        ctx_expr = ".internaExplicita"
    else:
        lines.append(
            f"def {thm}_cat_orig : BrLaw.Evidencia.EvidenciaCatalogo := "
            f"{_evidencia_catalogo_lit(by_papel, 'cat_origem')}"
        )
        lines.append(
            f"def {thm}_cat_alvo : BrLaw.Evidencia.EvidenciaCatalogo := "
            f"{_evidencia_catalogo_lit(by_papel, 'cat_alvo')}"
        )
        ctor = "internaNomeada" if modo == "interna_nomeada" else "externa"
        ctx_expr = f"(.{ctor} {thm}_cat_orig {thm}_cat_alvo)"
    caminho_lit = (
        f"{{ artigo := {art}, paragrafo := {par}, inciso := {inc}, alinea := {ali} }}"
    )
    _emit_recorte_theorem(
        lines,
        thm,
        by_papel["recorte_estrutural"],
        f"BrLaw.Evidencia.RemissaoDispositivoDuplicadoConfere "
        f"{thm}_citacao {thm}_evidencia {ctx_expr} {caminho_lit} {pos1} {pos2}",
        "remissaoDispositivoDuplicadoConfere_of_partes",
        extra_proof_args="(by decide +kernel) ",
    )


def _render_unverified_hierarquia_normativa(
    lines: list[str], item: dict, thm: str, payload: dict
) -> str:
    return f"BrLaw.Regras.podeAlterar .{payload['origem']} .{payload['alvo']} = false"


def _render_unverified_colisao_normativa_simultanea(
    lines: list[str], item: dict, thm: str, payload: dict
) -> str:
    a = payload["a"]
    b = payload["b"]
    a_rev = "true" if a["revoga_outra"] else "false"
    b_rev = "true" if b["revoga_outra"] else "false"
    a_disp = _escape_lean_str(str(a["dispositivo"]))
    b_disp = _escape_lean_str(str(b["dispositivo"]))
    a_lit = (
        f"⟨{int(a['norma_id'])}, {int(a['data_vigencia'])}, {int(a['alvo_id'])}, "
        f'"{a_disp}", .{a["op"]}, {a_rev}⟩'
    )
    b_lit = (
        f"⟨{int(b['norma_id'])}, {int(b['data_vigencia'])}, {int(b['alvo_id'])}, "
        f'"{b_disp}", .{b["op"]}, {b_rev}⟩'
    )
    pred = (
        "BrLaw.Regras.autocontradicaoMesmoAto"
        if payload.get("modo") == "mesmo_ato"
        else "BrLaw.Regras.colisaoMesmaData"
    )
    return f"{pred} {a_lit} {b_lit} = true"


HANDLERS: dict[str, CategoryHandler] = {
    "remissao_norma_revogada": CategoryHandler(
        validate_verified=_validate_remissao_norma_revogada,
        render_verified=_render_verified_remissao_norma_revogada,
        render_unverified=_render_unverified_avaliar_remissao,
    ),
    "remissao_futura": CategoryHandler(
        validate_verified=_validate_remissao_futura,
        render_verified=_render_verified_remissao_futura,
        render_unverified=_render_unverified_remissao_futura,
    ),
    "revogacao_duplicada": CategoryHandler(
        validate_verified=_validate_revogacao_duplicada,
        render_verified=_render_verified_revogacao_duplicada,
        render_unverified=_render_unverified_revogacao_duplicada,
    ),
    "remissao_artigo_revogado": CategoryHandler(
        validate_verified=_validate_remissao_artigo_revogado,
        render_verified=_render_verified_remissao_artigo_revogado,
        render_unverified=_render_unverified_avaliar_remissao,
    ),
    "remissao_artigo_inexistente": CategoryHandler(
        render_unverified=_render_unverified_avaliar_remissao,
    ),
    "remissao_dispositivo_duplicado": CategoryHandler(
        validate_verified=_validate_remissao_dispositivo_duplicado,
        render_verified=_render_verified_remissao_dispositivo_duplicado,
    ),
    "hierarquia_normativa": CategoryHandler(
        render_unverified=_render_unverified_hierarquia_normativa,
    ),
    "colisao_normativa_simultanea": CategoryHandler(
        render_unverified=_render_unverified_colisao_normativa_simultanea,
    ),
}
