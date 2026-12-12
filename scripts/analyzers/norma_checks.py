"""Per-norm substantive, temporal, budget, numeral, date, and repeated-word detectors."""

from __future__ import annotations

from scripts.analyze import (
    _DELEG_DETALHE,
    CF88_EFFECTIVE_DATE,
    Achado,
    EvidenciaFonte,
    _detect_anterioridade_tributaria,
    _iso_to_int,
    _norm_key,
    catalog_field_evidence,
    decode_catalog_date_field_strict,
    decode_deadline_strict,
    decode_delegation_clause_strict,
    decode_fixed_vigencia_clause_strict,
    decode_repeated_word_pair_strict,
    decode_sanction_date_strict,
    decode_signature_date_strict,
    decode_sm_multiplier_bps_strict,
    decode_vigencia_tributaria_strict,
    decode_written_date_strict,
    is_complete_closing_strict,
    is_generic_repeal_clause_strict,
    is_self_annex_reference_strict,
    is_sm_indexation_clause_strict,
    is_supported_credit_block_strict,
    is_supported_numeral_quote_strict,
    tax_clause_matches_species_strict,
    tax_violation_kinds,
    text_span_evidence,
    verify_comando_alterador_divergente_strict,
)
from scripts.analyzers.context import (
    CorpusContext,
    _fmt_brl,
    _fmt_money,
    _fmt_pct,
    _hierarquia_lean,
)
from scripts.desig import decode_artigo
from scripts.parse_norma import RE_LOA_OR_BUDGET_LAW, ParsedNorma
from scripts.sources.sapl import NormaMeta
from scripts.text_utils import is_valid_ymd


def analyze_norma_substantive(
    ctx: CorpusContext,
    meta: NormaMeta,
    parsed: ParsedNorma,
    label_origem: str,
    data_sancao_int: int | None,
    data_pub_int: int | None,
    achados: list[Achado],
) -> None:
    """Run per-norm temporal, technique, tax, SM, annex, delegation, command, and hierarchy checks."""
    by_key = ctx.by_key

    # 1c. Publication date earlier than enactment/sanction date
    if data_sancao_int and data_pub_int and data_pub_int < data_sancao_int:
        evidencias = [
            catalog_field_evidence(meta, "data", "metadado_sancao"),
            catalog_field_evidence(meta, "data_publicacao", "metadado_publicacao"),
        ]
        pub_ant_verified = (
            decode_catalog_date_field_strict("data", evidencias[0].trecho_exato)
            == data_sancao_int
            and decode_catalog_date_field_strict(
                "data_publicacao", evidencias[1].trecho_exato
            )
            == data_pub_int
        )
        achados.append(
            Achado(
                prefixo="pub_ant",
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
                trecho=f"{evidencias[0].trecho_exato}; {evidencias[1].trecho_exato}",
                payload={
                    "data_sancao": data_sancao_int,
                    "data_publicacao": data_pub_int,
                },
                evidencias=evidencias,
                extracao="verificada_no_kernel"
                if pub_ant_verified
                else "nao_verificada",
            )
        )

    # 1c-bis. Fixed-date vigência clause earlier than both catalog sanction and internal signature,
    # without express retroactivity (LINDB art. 1º; LC 95/1998 art. 8º; CF/88 art. 5º, XXXVI)
    vf = parsed.vigencia_fixa
    if (
        vf is not None
        and not vf.declara_retroatividade
        and not parsed.has_duplicate_scan
        and data_sancao_int
        and vf.data_assinatura_texto is not None
        and vf.data_vigencia < data_sancao_int
        and vf.data_vigencia < vf.data_assinatura_texto
    ):
        evidencias = [
            text_span_evidence(meta, parsed, vf.clausula_span, "clausula_vigencia"),
            text_span_evidence(
                meta, parsed, vf.assinatura_span, "data_assinatura_texto"
            ),
            catalog_field_evidence(meta, "data", "data_sancao_catalogo"),
        ]
        vig_ant_verified = (
            decode_fixed_vigencia_clause_strict(evidencias[0].trecho_exato)
            == (vf.data_vigencia, False)
            and decode_signature_date_strict(evidencias[1].trecho_exato)
            == vf.data_assinatura_texto
            and decode_catalog_date_field_strict("data", evidencias[2].trecho_exato)
            == data_sancao_int
        )
        achados.append(
            Achado(
                prefixo="vig_ant",
                categoria="vigencia_anterior_sancao",
                grau="certo",
                urn_origem=meta.urn,
                norma_origem=label_origem,
                url_origem=meta.url_norma,
                urn_alvo=meta.urn,
                norma_alvo=label_origem,
                url_alvo=meta.url_norma,
                artigo=0,
                paragrafo=0,
                detalhe=(
                    f"Vigência fixa ({vf.data_vigencia}) anterior à sanção no catálogo "
                    f"({data_sancao_int}) e à assinatura no texto ({vf.data_assinatura_texto}), "
                    f"sem retroatividade expressa"
                ),
                trecho=f"{vf.clausula_snippet} | {vf.assinatura_snippet}",
                payload={
                    "data_vigencia": vf.data_vigencia,
                    "data_sancao_catalogo": data_sancao_int,
                    "data_assinatura_texto": vf.data_assinatura_texto,
                    "declara_retroatividade": False,
                },
                evidencias=evidencias,
                extracao="verificada_no_kernel"
                if vig_ant_verified
                else "nao_verificada",
            )
        )

    # 1d. Generic repeal clause post-LC 107/2001 (2001-04-27)
    if (
        parsed.clausula_revogacao_generica
        and data_sancao_int
        and data_sancao_int >= 20010427
    ):
        evidencias = [
            text_span_evidence(
                meta,
                parsed,
                parsed.clausula_revogacao_generica_span,
                "clausula_revogacao_generica",
            ),
            catalog_field_evidence(meta, "data", "data_norma"),
        ]
        rev_gen_verified = (
            is_generic_repeal_clause_strict(evidencias[0].trecho_exato)
            and decode_sanction_date_strict(evidencias[1].trecho_exato)
            == data_sancao_int
        )
        achados.append(
            Achado(
                prefixo="rev_gen",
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
                payload={"data_norma": data_sancao_int},
                evidencias=evidencias,
                extracao="verificada_no_kernel"
                if rev_gen_verified
                else "nao_verificada",
            )
        )

    # 1d-bis. Tax anteriority and irretroactivity (CF/88 art. 150, III, a/b/c and § 1º; CTN art. 104)
    tax_hit = _detect_anterioridade_tributaria(meta, parsed)
    if tax_hit is not None:
        pub_y, pub_m, pub_d = tax_hit["publicacao"]
        eff_y, eff_m, eff_d = tax_hit["efeitos"]
        pub_field = tax_hit["pub_field"]
        especie = tax_hit["especie"]
        ev_trib = text_span_evidence(
            meta, parsed, tax_hit["trib_span"], "clausula_tributaria"
        )
        ev_vig = text_span_evidence(
            meta, parsed, tax_hit["vig_span"], "clausula_vigencia"
        )
        ev_pub = catalog_field_evidence(meta, pub_field, "data_publicacao")
        evidencias = [ev_trib, ev_vig, ev_pub]
        pub_int_decoded = decode_catalog_date_field_strict(
            pub_field, ev_pub.trecho_exato
        )
        pub_int_expected = pub_y * 10000 + pub_m * 100 + pub_d
        ant_verified = (
            pub_int_decoded == pub_int_expected
            and decode_vigencia_tributaria_strict(
                ev_vig.trecho_exato, (pub_y, pub_m, pub_d)
            )
            == (eff_y, eff_m, eff_d)
            and tax_clause_matches_species_strict(ev_trib.trecho_exato, especie)
            and bool(
                tax_violation_kinds(
                    (pub_y, pub_m, pub_d), (eff_y, eff_m, eff_d), especie, True
                )
            )
        )
        viols_label = ", ".join(tax_hit["violations"])
        achados.append(
            Achado(
                prefixo="ant_trib",
                categoria="anterioridade_e_irretroatividade_tributaria",
                grau="certo",
                urn_origem=meta.urn,
                norma_origem=label_origem,
                url_origem=meta.url_norma,
                urn_alvo=meta.urn,
                norma_alvo=label_origem,
                url_alvo=meta.url_norma,
                artigo=0,
                paragrafo=0,
                detalhe=(
                    f"Violação tributária ({viols_label}; espécie={especie}): "
                    f"publicação {pub_y:04d}-{pub_m:02d}-{pub_d:02d}, "
                    f"efeitos {eff_y:04d}-{eff_m:02d}-{eff_d:02d} (CF/88 art. 150, III)"
                ),
                trecho=f"{tax_hit['trib_quote']} | {tax_hit['vig_quote']}",
                payload={
                    "especie": especie,
                    "publicacao": [pub_y, pub_m, pub_d],
                    "efeitos": [eff_y, eff_m, eff_d],
                    "onera_contribuinte": True,
                    "violacoes": tax_hit["violations"],
                },
                evidencias=evidencias,
                extracao="verificada_no_kernel" if ant_verified else "nao_verificada",
            )
        )

    # 1d-ter. Minimum-wage indexation post-CF/88 (1988-10-05; CF/88 art. 7º, IV; SV 4/STF)
    if (
        parsed.vinculacoes_salario_minimo
        and data_sancao_int
        and data_sancao_int >= CF88_EFFECTIVE_DATE
    ):
        for vinc in parsed.vinculacoes_salario_minimo:
            evidencias = [
                text_span_evidence(
                    meta, parsed, vinc.span, "clausula_vinculacao_salario_minimo"
                ),
                catalog_field_evidence(meta, "data", "data_norma"),
            ]
            vinc_verified = (
                is_sm_indexation_clause_strict(evidencias[0].trecho_exato)
                and decode_sm_multiplier_bps_strict(evidencias[0].trecho_exato)
                == vinc.multiplicador_bps
                and decode_sanction_date_strict(evidencias[1].trecho_exato)
                == data_sancao_int
                and vinc.multiplicador_bps > 0
            )
            pct = vinc.multiplicador_bps / 100
            pct_str = f"{pct:g}%".replace(".", ",")
            achados.append(
                Achado(
                    prefixo="vinc_sm",
                    categoria="vinculacao_salario_minimo",
                    grau="certo",
                    urn_origem=meta.urn,
                    norma_origem=label_origem,
                    url_origem=meta.url_norma,
                    urn_alvo=meta.urn,
                    norma_alvo=label_origem,
                    url_alvo=meta.url_norma,
                    artigo=vinc.artigo,
                    paragrafo=vinc.paragrafo,
                    detalhe=(
                        f"Vinculação ao salário mínimo ({pct_str} do SM) vedada pela CF/88 art. 7º, IV "
                        f"e Súmula Vinculante 4/STF ({data_sancao_int})"
                    ),
                    trecho=vinc.snippet,
                    payload={
                        "data_norma": data_sancao_int,
                        "uso": "indexadorAuxilioBolsaTaxa",
                        "multiplicador_bps": vinc.multiplicador_bps,
                    },
                    evidencias=evidencias,
                    extracao="verificada_no_kernel"
                    if vinc_verified
                    else "nao_verificada",
                )
            )

    # 1d2. Missing essential annex/table referenced as part of this act
    has_sapl_anexos = bool(getattr(meta, "anexos", None))
    if (
        parsed.fecho_completo_span is not None
        and parsed.anexos_referenciados
        and not parsed.has_separate_annex_download
        and not parsed.has_trailing_content_after_signature
        and not parsed.has_duplicate_scan
        and not has_sapl_anexos
    ):
        presentes_set = set(parsed.anexos_presentes)
        all_ref_ids = [ref.anexo_id for ref in parsed.anexos_referenciados]
        fecho_ev = text_span_evidence(
            meta, parsed, parsed.fecho_completo_span, "fecho_norma"
        )
        for ref in parsed.anexos_referenciados:
            if ref.anexo_id in presentes_set:
                continue
            ref_ev = text_span_evidence(meta, parsed, ref.span, "referencia_anexo")
            evidencias = [ref_ev, fecho_ev]
            anexo_verified = (
                ref_ev.fim <= fecho_ev.fim
                and is_self_annex_reference_strict(ref_ev.trecho_exato, ref.anexo_id)
                and is_complete_closing_strict(fecho_ev.trecho_exato)
            )
            achados.append(
                Achado(
                    prefixo="anexo_aus",
                    categoria="anexo_normativo_ausente",
                    grau="certo",
                    urn_origem=meta.urn,
                    norma_origem=label_origem,
                    url_origem=meta.url_norma,
                    urn_alvo=meta.urn,
                    norma_alvo=label_origem,
                    url_alvo=meta.url_norma,
                    artigo=ref.artigo,
                    paragrafo=0,
                    detalhe=(
                        f"{ref.anexo_id} referenciado como parte integrante do ato não consta no texto "
                        f"publicado (CF/88 art. 37, caput; LINDB art. 1º; LC 95/1998 art. 3º). "
                        f"Pode indicar omissão na publicação oficial ou arquivamento separado do anexo "
                        f"fora do PDF principal no portal SAPL."
                    ),
                    trecho=ref.snippet,
                    payload={
                        "anexo": ref.anexo_id,
                        "anexos_referenciados": all_ref_ids,
                        "anexos_presentes": list(parsed.anexos_presentes),
                    },
                    evidencias=evidencias,
                    extracao="verificada_no_kernel"
                    if anexo_verified
                    else "nao_verificada",
                )
            )

    # 1d3. Delegation to Decreto in matters under strict legal reserve
    for deleg in parsed.delegacoes_decreto:
        evidencias = [
            text_span_evidence(meta, parsed, deleg.span, "clausula_delegacao_decreto"),
        ]
        decoded_deleg = decode_delegation_clause_strict(evidencias[0].trecho_exato)
        deleg_verified = decoded_deleg == (deleg.materia, "decreto", False)
        achados.append(
            Achado(
                prefixo="deleg_dec",
                categoria="delegacao_decreto_reserva_legal",
                grau="certo",
                urn_origem=meta.urn,
                norma_origem=label_origem,
                url_origem=meta.url_norma,
                urn_alvo=meta.urn,
                norma_alvo=label_origem,
                url_alvo=meta.url_norma,
                artigo=deleg.artigo,
                paragrafo=deleg.paragrafo,
                detalhe=_DELEG_DETALHE[deleg.materia],
                trecho=deleg.snippet,
                payload={
                    "materia": deleg.materia,
                    "instrumento": "decreto",
                    "possui_limite_inflacao_ou_faixa_legal": False,
                },
                evidencias=evidencias,
                extracao="verificada_no_kernel" if deleg_verified else "nao_verificada",
            )
        )

    # 1d-ter. Divergent amending command (LC 95/1998, art. 12, III): Art. X declared, Art. Y transcribed
    for cmd in parsed.comandos_alteradores_divergentes:
        ev_cmd = text_span_evidence(
            meta, parsed, cmd.span, "comando_alterador_divergente"
        )
        cmd_verified = verify_comando_alterador_divergente_strict(
            ev_cmd.trecho_exato,
            cmd.art_comando,
            cmd.art_transcrito,
            cmd.texto_comando,
            cmd.texto_transcrito,
        )
        achados.append(
            Achado(
                prefixo="cmd_div",
                categoria="comando_alterador_divergente",
                grau="certo",
                urn_origem=meta.urn,
                norma_origem=label_origem,
                url_origem=meta.url_norma,
                urn_alvo=meta.urn,
                norma_alvo=label_origem,
                url_alvo=meta.url_norma,
                artigo=cmd.art_comando,
                paragrafo=0,
                detalhe=(
                    f"Comando alterador declara o {decode_artigo(cmd.art_comando)}, "
                    f"mas transcreve o {decode_artigo(cmd.art_transcrito)}"
                ),
                trecho=cmd.snippet,
                payload={
                    "art_comando": cmd.art_comando,
                    "art_transcrito": cmd.art_transcrito,
                    "texto_comando": cmd.texto_comando,
                    "texto_transcrito": cmd.texto_transcrito,
                },
                evidencias=[ev_cmd],
                extracao="verificada_no_kernel" if cmd_verified else "nao_verificada",
            )
        )

    # 1e. Norm hierarchy violation: Lei Ordinária repealing or amending Lei Complementar / Lei Orgânica
    h_orig = _hierarquia_lean(meta.tipo_sigla)
    if h_orig == "leiOrdinaria":
        seen_hier: set[str] = set()
        for rev in parsed.revogacoes:
            target = by_key.get(
                _norm_key(rev.target_tipo, rev.target_numero, rev.target_ano)
            )
            if not target or target.urn in seen_hier:
                continue
            h_alvo = _hierarquia_lean(target.tipo_sigla)
            if h_alvo in ("leiComplementar", "leiOrganica"):
                seen_hier.add(target.urn)
                label_alvo = f"{target.tipo_sigla} {target.numero}/{target.ano}"
                evidencias = [
                    text_span_evidence(meta, parsed, rev.span, "clausula_revogacao"),
                    catalog_field_evidence(meta, "tipo_sigla", "tipo_origem"),
                    catalog_field_evidence(target, "tipo_sigla", "tipo_alvo"),
                ]
                achados.append(
                    Achado(
                        prefixo="hier",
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
                        payload={"origem": h_orig, "alvo": h_alvo},
                        evidencias=evidencias,
                        extracao="nao_verificada",
                    )
                )
        for alt in parsed.alteracoes:
            target = by_key.get(
                _norm_key(alt.target_tipo, alt.target_numero, alt.target_ano)
            )
            if not target or target.urn in seen_hier:
                continue
            h_alvo = _hierarquia_lean(target.tipo_sigla)
            if h_alvo in ("leiComplementar", "leiOrganica"):
                seen_hier.add(target.urn)
                label_alvo = f"{target.tipo_sigla} {target.numero}/{target.ano}"
                evidencias = [
                    text_span_evidence(meta, parsed, alt.span, "clausula_alteracao"),
                    catalog_field_evidence(meta, "tipo_sigla", "tipo_origem"),
                    catalog_field_evidence(target, "tipo_sigla", "tipo_alvo"),
                ]
                achados.append(
                    Achado(
                        prefixo="hier",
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
                        payload={"origem": h_orig, "alvo": h_alvo},
                        evidencias=evidencias,
                        extracao="nao_verificada",
                    )
                )


def analyze_norma_budget_and_numerals(
    meta: NormaMeta,
    parsed: ParsedNorma,
    label_origem: str,
    data_sancao_int: int | None,
    achados: list[Achado],
) -> None:
    """Run per-norm budget-credit and written-vs-numeric numeral checks."""
    # 1g. Budget credit arithmetic (Lei 4.320/1964, art. 43)
    for cred in parsed.creditos_orcamentarios:
        soma = sum(cred.parcelas)
        if soma != cred.declarado:
            evidencias = [
                text_span_evidence(meta, parsed, cred.head_span, "credito_declarado")
            ]
            for p_span in cred.parcela_spans:
                evidencias.append(text_span_evidence(meta, parsed, p_span, "dotacao"))
            evidencias.append(
                text_span_evidence(meta, parsed, cred.total_span, "total_tabela")
            )
            cred_verified = False
            if cred.block_span is not None:
                ev_bloco = text_span_evidence(
                    meta, parsed, cred.block_span, "bloco_credito"
                )
                evidencias.append(ev_bloco)
                cred_verified = is_supported_credit_block_strict(
                    ev_bloco.trecho_exato, cred.declarado, cred.parcelas
                )
            achados.append(
                Achado(
                    prefixo="cred_soma",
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
                    payload={"declarado": cred.declarado, "parcelas": cred.parcelas},
                    evidencias=evidencias,
                    extracao="verificada_no_kernel"
                    if cred_verified
                    else "nao_verificada",
                )
            )

    # 1g-bis. Budget credit legality (CF/88 art. 167, V and VII; Lei 4.320/1964 art. 43, § 1º)
    if meta.tipo_sigla != "LOM" and not RE_LOA_OR_BUDGET_LAW.search(meta.ementa or ""):
        for cleg in parsed.creditos_legais:
            evidencias = []
            if cleg.auth_span is not None:
                evidencias.append(
                    text_span_evidence(
                        meta, parsed, cleg.auth_span, "credito_autorizacao"
                    )
                )
            if cleg.fonte_span is not None:
                evidencias.append(
                    text_span_evidence(meta, parsed, cleg.fonte_span, "credito_fonte")
                )
            detalhe = cleg.motivo
            if (
                cleg.fonte == "art43Especificada"
                and cleg.teto_centavos is not None
                and cleg.cobertura_centavos is not None
            ):
                detalhe = (
                    f"Cobertura declarada no art. 43 ({_fmt_brl(cleg.cobertura_centavos)}) é inferior "
                    f"ao crédito autorizado ({_fmt_brl(cleg.teto_centavos)})"
                )
            achados.append(
                Achado(
                    prefixo="cred_legal",
                    categoria="credito_adicional_sem_fonte_ou_ilimitado",
                    grau="certo",
                    urn_origem=meta.urn,
                    norma_origem=label_origem,
                    url_origem=meta.url_norma,
                    urn_alvo=meta.urn,
                    norma_alvo=label_origem,
                    url_alvo=meta.url_norma,
                    artigo=cleg.artigo,
                    paragrafo=0,
                    detalhe=detalhe,
                    trecho=cleg.snippet,
                    payload={
                        "eh_loa": cleg.eh_loa,
                        "eh_extraordinario": cleg.eh_extraordinario,
                        "teto_centavos": cleg.teto_centavos,
                        "fonte": cleg.fonte,
                        "cobertura_centavos": cleg.cobertura_centavos,
                    },
                    evidencias=evidencias,
                    extracao="nao_verificada",
                )
            )

    # 1h. Written-out numerals vs numeric amounts (BRL, historic currencies, and percentages)
    for num in parsed.numerais:
        if num.numerico != num.por_extenso:
            if num.unidade == "centavos":
                prefix = "R$" if num.moeda in (None, "BRL") else num.moeda

                def fmt(v: int, p: str = prefix) -> str:
                    return _fmt_money(v, p)
            elif num.unidade == "centesimos_percentuais":
                fmt = _fmt_pct
            else:
                raise ValueError(f"Unsupported numeral unit: {num.unidade}")
            payload: dict[str, object] = {
                "unidade": num.unidade,
                "numerico": num.numerico,
                "por_extenso": num.por_extenso,
                "par_original": num.par_original,
            }
            if num.unidade == "centavos" and num.moeda not in (None, "BRL"):
                payload["moeda"] = num.moeda
            num_evidencias: list[EvidenciaFonte] = []
            num_verified = False
            if num.span is not None:
                ev_num = text_span_evidence(meta, parsed, num.span, "numeral_extenso")
                num_evidencias.append(ev_num)
                raw_sym = num.raw_currency
                if raw_sym is None and num.unidade == "centavos":
                    if ev_num.trecho_exato.startswith("Cr$"):
                        raw_sym = "Cr$"
                    elif ev_num.trecho_exato.startswith("CR$"):
                        raw_sym = "CR$"
                needs_date = raw_sym in ("Cr$", "CR$")
                if is_supported_numeral_quote_strict(ev_num.trecho_exato):
                    if needs_date:
                        if data_sancao_int is not None:
                            ev_data_norma = catalog_field_evidence(
                                meta, "data", "data_norma"
                            )
                            if (
                                decode_catalog_date_field_strict(
                                    "data", ev_data_norma.trecho_exato
                                )
                                == data_sancao_int
                            ):
                                num_evidencias.append(ev_data_norma)
                                num_verified = True
                    else:
                        num_verified = True
            achados.append(
                Achado(
                    prefixo="num_extenso",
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
                    payload=payload,
                    evidencias=num_evidencias,
                    extracao="verificada_no_kernel"
                    if num_verified
                    else "nao_verificada",
                )
            )


def analyze_norma_dates_and_words(
    meta: NormaMeta,
    parsed: ParsedNorma,
    label_origem: str,
    achados: list[Achado],
) -> None:
    """Run per-norm impossible calendar date, expired deadline, and repeated-word checks."""
    # 3. Impossible calendar dates & expired deadlines at publication
    pub_int = _iso_to_int(meta.data_publicacao or meta.data)
    for d in parsed.datas:
        if not is_valid_ymd(d.ano, d.mes, d.dia):
            ev_data = text_span_evidence(meta, parsed, d.span, "data_citada")
            decoded = decode_written_date_strict(ev_data.trecho_exato)
            extracao_mode = (
                "verificada_no_kernel"
                if decoded == (d.dia, d.mes, d.ano)
                else "nao_verificada"
            )
            achados.append(
                Achado(
                    prefixo="data_imp",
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
                    payload={"dia": d.dia, "mes": d.mes, "ano": d.ano},
                    evidencias=[ev_data],
                    extracao=extracao_mode,
                )
            )
        elif d.is_prazo and pub_int is not None:
            prazo_int = d.ano * 10000 + d.mes * 100 + d.dia
            if prazo_int < pub_int:
                pub_field = "data_publicacao" if meta.data_publicacao else "data"
                ev_prazo = text_span_evidence(
                    meta, parsed, d.full_span or d.span, "prazo_citado"
                )
                ev_pub = catalog_field_evidence(meta, pub_field, "data_publicacao")
                evidencias = [ev_prazo, ev_pub]
                prazo_verified = (
                    bool(meta.data_publicacao)
                    and decode_deadline_strict(ev_prazo.trecho_exato) == prazo_int
                    and decode_catalog_date_field_strict(
                        "data_publicacao", ev_pub.trecho_exato
                    )
                    == pub_int
                )
                achados.append(
                    Achado(
                        prefixo="prazo",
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
                        payload={"prazo": prazo_int, "publicacao": pub_int},
                        evidencias=evidencias,
                        extracao="verificada_no_kernel"
                        if prazo_verified
                        else "nao_verificada",
                    )
                )

    # 4. Repeated adjacent words
    for rep in parsed.repeticoes:
        ev_rep = text_span_evidence(meta, parsed, rep.span, "palavra_repetida")
        decoded_pair = decode_repeated_word_pair_strict(ev_rep.trecho_exato)
        extracao_mode = (
            "verificada_no_kernel"
            if rep.span is not None
            and decoded_pair == (rep.palavra, rep.palavra)
            and rep.palavra != ""
            else "nao_verificada"
        )
        achados.append(
            Achado(
                prefixo="rep",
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
                payload={"palavras": [rep.palavra, rep.palavra]},
                evidencias=[ev_rep],
                extracao=extracao_mode,
            )
        )
