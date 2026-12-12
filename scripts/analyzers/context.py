"""Shared corpus analysis context and formatting helpers."""

from __future__ import annotations

from dataclasses import dataclass, field

from scripts.parse_norma import ParsedNorma, TextSpan
from scripts.sources.sapl import NormaMeta


def _hierarquia_lean(tipo_sigla: str) -> str | None:
    t = tipo_sigla.upper()
    if t == "LO":
        return "leiOrdinaria"
    if t == "LC":
        return "leiComplementar"
    if t in ("LOM", "ELO"):
        return "leiOrganica"
    return None


def _fmt_money(centavos: int, prefix: str = "R$") -> str:
    reais, cents = divmod(centavos, 100)
    return f"{prefix} {reais:_},{cents:02d}".replace("_", ".")


def _fmt_brl(centavos: int) -> str:
    return _fmt_money(centavos, "R$")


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


def _fmt_dia(d: int) -> str:
    return f"{d // 10000:04d}-{(d // 100) % 100:02d}-{d % 100:02d}"


@dataclass
class CorpusContext:
    """Shared corpus indexes and repeal/amendment maps across analyzer passes."""

    catalog: list[NormaMeta]
    parsed_by_urn: dict[str, ParsedNorma]
    data_corte: int
    by_key: dict[tuple[str, str, int], NormaMeta]
    by_key_all: dict[tuple[str, str, int], list[NormaMeta]]
    by_urn: dict[str, NormaMeta]
    urn_source_ids: dict[str, set[int]]
    revogada_norma: dict[str, list[str]] = field(default_factory=dict)
    revogada_norma_eventos: dict[
        str, list[tuple[int, NormaMeta, str, TextSpan | None, bool]]
    ] = field(default_factory=dict)
    revogado_artigo: dict[tuple[str, int], list[str]] = field(default_factory=dict)
    revogado_artigo_eventos: dict[
        tuple[str, int], list[tuple[int, NormaMeta, TextSpan | None, bool]]
    ] = field(default_factory=dict)
    alterado_artigo: set[tuple[str, int]] = field(default_factory=set)

    def is_unique_key(self, meta: NormaMeta) -> bool:
        from scripts.analyze import _norm_key

        return (
            len(
                self.by_key_all.get(
                    _norm_key(meta.tipo_sigla, meta.numero, meta.ano), ()
                )
            )
            == 1
        )

    def catalog_meta_verifiable(self, meta: NormaMeta) -> bool:
        from scripts.analyze import _catalog_meta_verifiable

        return _catalog_meta_verifiable(meta)


def build_corpus_context(
    catalog: list[NormaMeta],
    parsed_by_urn: dict[str, ParsedNorma],
    as_of_date: int | str | None = None,
) -> CorpusContext:
    """Build shared corpus indexes and propagate explicit repeals and amendments."""
    from scripts.analyze import _iso_to_int, _norm_key, _resolve_as_of_date

    data_corte = _resolve_as_of_date(catalog, as_of_date)
    by_key: dict[tuple[str, str, int], NormaMeta] = {}
    by_key_all: dict[tuple[str, str, int], list[NormaMeta]] = {}
    by_urn: dict[str, NormaMeta] = {}
    urn_source_ids: dict[str, set[int]] = {}
    for meta in catalog:
        k = _norm_key(meta.tipo_sigla, meta.numero, meta.ano)
        by_key[k] = meta
        by_key_all.setdefault(k, []).append(meta)
        by_urn[meta.urn] = meta
        urn_source_ids.setdefault(meta.urn, set()).add(meta.source_id)

    revogada_norma: dict[str, list[str]] = {}
    revogada_norma_eventos: dict[
        str, list[tuple[int, NormaMeta, str, TextSpan | None, bool]]
    ] = {}
    revogado_artigo: dict[tuple[str, int], list[str]] = {}
    revogado_artigo_eventos: dict[
        tuple[str, int], list[tuple[int, NormaMeta, TextSpan | None, bool]]
    ] = {}
    for meta in catalog:
        parsed = parsed_by_urn.get(meta.urn)
        if not parsed:
            continue
        if parsed.self_revogada:
            revogada_norma.setdefault(meta.urn, []).append("cabecalho_oficial")
        meta_date = _iso_to_int(meta.data) or 0
        for rev in parsed.revogacoes:
            target = by_key.get(
                _norm_key(rev.target_tipo, rev.target_numero, rev.target_ano)
            )
            if not target or target.urn == meta.urn:
                continue
            if rev.artigo == 0:
                revogada_norma.setdefault(target.urn, []).append(meta.urn)
                revogada_norma_eventos.setdefault(target.urn, []).append(
                    (
                        meta_date,
                        meta,
                        rev.snippet,
                        rev.span,
                        rev.clausula_inicio_provado,
                    )
                )
            else:
                revogado_artigo.setdefault((target.urn, rev.artigo), []).append(
                    meta.urn
                )
                revogado_artigo_eventos.setdefault((target.urn, rev.artigo), []).append(
                    (meta_date, meta, rev.span, rev.clausula_inicio_provado)
                )

    alterado_artigo: set[tuple[str, int]] = set()
    for meta in catalog:
        if meta.urn in revogada_norma:
            continue
        parsed = parsed_by_urn.get(meta.urn)
        if not parsed:
            continue
        for alt in parsed.artigos_alterados:
            target = by_key.get(
                _norm_key(alt.target_tipo, alt.target_numero, alt.target_ano)
            )
            if target and target.urn != meta.urn:
                alterado_artigo.add((target.urn, alt.artigo))

    return CorpusContext(
        catalog=catalog,
        parsed_by_urn=parsed_by_urn,
        data_corte=data_corte,
        by_key=by_key,
        by_key_all=by_key_all,
        by_urn=by_urn,
        urn_source_ids=urn_source_ids,
        revogada_norma=revogada_norma,
        revogada_norma_eventos=revogada_norma_eventos,
        revogado_artigo=revogado_artigo,
        revogado_artigo_eventos=revogado_artigo_eventos,
        alterado_artigo=alterado_artigo,
    )
