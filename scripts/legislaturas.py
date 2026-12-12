"""Official Marechal Cândido Rondon SAPL legislature intervals and aggregate metrics.

Offline snapshot sourced from SAPL API; never performs live network requests.
"""

from __future__ import annotations

import re
from collections.abc import Collection, Mapping, Sequence
from dataclasses import dataclass
from datetime import date

SAPL_LEGISLATURAS_SOURCE_URL = "https://sapl.marechalcandidorondon.pr.leg.br/api/parlamentares/legislatura/?format=json&page_size=30"
SAPL_LEGISLATURAS_SOURCE_NAME = "SAPL Câmara Municipal de Marechal Cândido Rondon"
SAPL_LEGISLATURAS_CAPTURED_AT = "2026-12-11"
PREFEITURA_PREFEITOS_SOURCE_URL = (
    "https://www.mcr.pr.gov.br/cidadao/pagina/prefeitos-de-marechal-candido-rondon"
)
PREFEITURA_PREFEITOS_SOURCE_NAME = (
    "Prefeitura de Marechal Cândido Rondon (Galeria de Prefeitos)"
)
PREFEITURA_PREFEITOS_CAPTURED_AT = "2026-12-11"
UNIDENTIFIED_PERIOD_LABEL = "Período não identificado"

PREFEITO_SOURCES: dict[str, str] = {
    "prefeitura": PREFEITURA_PREFEITOS_SOURCE_URL,
    "prefeitura_mirror": "https://marechalcandidorondon.atende.net/cidadao/pagina/prefeitos-de-marechal-candido-rondon",
    "prefeito_atual": "https://www.mcr.pr.gov.br/cidadao/pagina/prefeito",
    "unioeste": "https://tede.unioeste.br/bitstream/tede/6112/5/Edina_Rautenberg_2022.pdf",
    "lamb_posse": "https://memoriarondonense.com.br/colunas/um-capitulo-pouco-conhecido-da-historia-de-marechal-candido-rondon/",
    "poersch_posse": "https://memoriarondonense.com.br/calendario-historico/21-de-fevereiro/",
    "exoneracao_bauermann": "https://memoriarondonense.com.br/calendario-historico/13-de-abril/",
    "dieter_posse": "https://memoriarondonense.com.br/galeria/posse-de-dieter-leonard-seyboth-mandato-temporario/",
    "lei_597": "https://sapl.marechalcandidorondon.pr.leg.br/norma/12673",
    "lei_599": "https://sapl.marechalcandidorondon.pr.leg.br/norma/12710",
    "lei_871": "https://sapl.marechalcandidorondon.pr.leg.br/norma/13664",
    "lei_1281": "https://sapl.marechalcandidorondon.pr.leg.br/norma/14986",
    "lei_1294": "https://sapl.marechalcandidorondon.pr.leg.br/norma/15199",
    "lei_1511": "https://sapl.marechalcandidorondon.pr.leg.br/norma/12087",
    "lei_1512": "https://sapl.marechalcandidorondon.pr.leg.br/norma/12088",
    "lei_1526": "https://sapl.marechalcandidorondon.pr.leg.br/norma/12104",
}

PREFEITO_HISTORICAL_NOTES: tuple[str, ...] = (
    "Intervalos de prefeitos são metadados históricos de contexto por legislatura; não atribuem autoria nem responsabilidade por normas ou achados.",
    "1965-12-02: a galeria municipal lista o fim de Arlindo Alberto Lamb e o início de Werner Wanderer na mesma data; o dia 1965-12-02 acompanha o início da 2ª Legislatura.",
    "1970: a posse documentada de Dealmo Selmiro Poersch na Câmara ocorreu em 1970-02-21 (Decreto 18.275 de 1970-02-18; Lei 599 de 1970-03-20 já traz Dealmo como prefeito), divergindo da galeria (1970-12-22).",
    "1978: Almiro Bauermann (grafado Bauerman na galeria) foi exonerado pelo Decreto 4.845 (1978-04-13); Verno Scherer assumiu interinamente em 1978-04-17 (tese Unioeste; Lei 1294) e como nomeado em 1979-03-01 (Decreto 6.373).",
    "1985: há janela de transição disputada entre 1985-05-31 (posse de Dieter Leonhard Seyboth registrada no acervo) e 1985-06-04 (exoneração formal de Verno Scherer, Decreto 5.586). A Lei 1512 (1985-06-07) traz assinatura de Hensel em exercício sem duração verificada; não consta como mandato próprio.",
    "Substituições breves em licenças (ex.: vice-prefeito em exercício temporário) não alteram os rótulos canônicos da legislatura.",
)

_RE_ISO_DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


@dataclass(frozen=True)
class Legislatura:
    numero: int
    data_inicio: str  # Inclusive ISO YYYY-MM-DD
    data_fim: str  # Inclusive ISO YYYY-MM-DD

    @property
    def rotulo(self) -> str:
        return f"{self.numero}ª Legislatura"


@dataclass(frozen=True)
class PrefeitoMandato:
    nome: str
    data_inicio: str  # Inclusive ISO YYYY-MM-DD
    data_fim: str  # Inclusive ISO YYYY-MM-DD
    tipo: str
    fontes: tuple[str, ...]


@dataclass(frozen=True)
class DateOverride:
    source_id: int
    norma: str
    data_catalogo: str
    data_efetiva: str
    motivo: str
    url_norma: str


OFFICIAL_LEGISLATURAS: tuple[Legislatura, ...] = (
    Legislatura(1, "1961-12-02", "1965-12-01"),
    Legislatura(2, "1965-12-02", "1970-01-30"),
    Legislatura(3, "1970-01-31", "1973-01-30"),
    Legislatura(4, "1973-01-31", "1977-01-30"),
    Legislatura(5, "1977-01-31", "1983-01-31"),
    Legislatura(6, "1983-02-01", "1988-12-31"),
    Legislatura(7, "1989-01-01", "1992-12-31"),
    Legislatura(8, "1993-01-01", "1996-12-31"),
    Legislatura(9, "1997-01-01", "2000-12-31"),
    Legislatura(10, "2001-01-01", "2004-12-31"),
    Legislatura(11, "2005-01-01", "2008-12-31"),
    Legislatura(12, "2009-01-01", "2012-12-31"),
    Legislatura(13, "2013-01-01", "2016-12-31"),
    Legislatura(14, "2017-01-01", "2020-12-31"),
    Legislatura(15, "2021-01-01", "2024-12-31"),
    Legislatura(16, "2025-01-01", "2028-12-31"),
)

OFFICIAL_PREFEITOS: tuple[PrefeitoMandato, ...] = (
    PrefeitoMandato(
        "Arlindo Alberto Lamb",
        "1961-12-02",
        "1965-12-01",
        "eleito",
        ("prefeitura", "unioeste", "lamb_posse"),
    ),
    PrefeitoMandato(
        "Werner Wanderer",
        "1965-12-02",
        "1970-02-20",
        "eleito",
        ("prefeitura", "unioeste", "poersch_posse", "lei_597"),
    ),
    PrefeitoMandato(
        "Dealmo Selmiro Poersch",
        "1970-02-21",
        "1972-08-17",
        "nomeado",
        ("poersch_posse", "unioeste", "lei_599", "lei_871", "prefeitura"),
    ),
    PrefeitoMandato(
        "Almiro Bauermann",
        "1972-08-18",
        "1978-04-16",
        "nomeado",
        ("prefeitura", "unioeste", "exoneracao_bauermann", "lei_1281"),
    ),
    PrefeitoMandato(
        "Verno Scherer",
        "1978-04-17",
        "1979-02-28",
        "interino",
        ("unioeste", "lei_1294"),
    ),
    PrefeitoMandato(
        "Verno Scherer",
        "1979-03-01",
        "1985-05-30",
        "nomeado",
        ("prefeitura", "unioeste", "dieter_posse"),
    ),
    PrefeitoMandato(
        "Dieter Leonhard Seyboth",
        "1985-05-31",
        "1985-12-31",
        "interino",
        ("dieter_posse", "lei_1511", "lei_1526"),
    ),
    PrefeitoMandato(
        "Ilmar Priesnitz",
        "1986-01-01",
        "1988-12-31",
        "eleito",
        ("prefeitura", "dieter_posse"),
    ),
    PrefeitoMandato(
        "Dieter Leonhard Seyboth",
        "1989-01-01",
        "1992-12-31",
        "eleito",
        ("prefeitura", "lei_1526"),
    ),
    PrefeitoMandato(
        "Ademir Bier", "1993-01-01", "1996-12-31", "eleito", ("prefeitura",)
    ),
    PrefeitoMandato(
        "Aríston Limberger", "1997-01-01", "2000-12-31", "eleito", ("prefeitura",)
    ),
    PrefeitoMandato(
        "Edson Wasem", "2001-01-01", "2008-12-31", "eleito", ("prefeitura",)
    ),
    PrefeitoMandato(
        "Moacir Froehlich", "2009-01-01", "2016-12-31", "eleito", ("prefeitura",)
    ),
    PrefeitoMandato(
        "Marcio Rauber", "2017-01-01", "2024-12-31", "eleito", ("prefeitura",)
    ),
    PrefeitoMandato(
        "Adriano Backes",
        "2025-01-01",
        "2028-12-31",
        "eleito_em_exercicio_fim_previsto",
        ("prefeitura", "prefeito_atual"),
    ),
)

DATE_OVERRIDES: dict[int, DateOverride] = {
    11292: DateOverride(
        source_id=11292,
        norma="LO 5553/2024",
        data_catalogo="2025-01-18",
        data_efetiva="2024-12-18",
        motivo=(
            "Cabeçalho e fecho do PDF oficial registram 18/12/2024, enquanto o catálogo SAPL "
            "registra 18/01/2025; ajuste aplicado apenas ao agrupamento por legislatura, "
            "mantendo o achado MCR-00069 inalterado."
        ),
        url_norma="https://sapl.marechalcandidorondon.pr.leg.br/norma/11292",
    ),
}


def parse_strict_iso_date(raw: object) -> date | None:
    """Parse strict YYYY-MM-DD calendar dates; return None for missing or invalid values."""
    if not isinstance(raw, str):
        return None
    s = raw.strip()
    if not _RE_ISO_DATE.match(s):
        return None
    try:
        return date.fromisoformat(s)
    except ValueError:
        return None


def validate_legislaturas(
    legislaturas: Sequence[Legislatura],
    overrides: Mapping[int, DateOverride] | None = None,
) -> None:
    """Validate legislature numbers, inclusive date bounds, non-overlap, and overrides."""
    if not legislaturas:
        raise ValueError("Legislature list must not be empty.")

    seen_ids: set[int] = set()
    parsed_intervals: list[tuple[date, date, int]] = []
    for leg in legislaturas:
        if (
            isinstance(leg.numero, bool)
            or not isinstance(leg.numero, int)
            or leg.numero <= 0
        ):
            raise ValueError(f"Invalid legislature number: {leg.numero!r}")
        if leg.numero in seen_ids:
            raise ValueError(f"Duplicate legislature number: {leg.numero}")
        seen_ids.add(leg.numero)

        start = parse_strict_iso_date(leg.data_inicio)
        end = parse_strict_iso_date(leg.data_fim)
        if start is None or end is None:
            raise ValueError(
                f"Invalid ISO date bounds for legislature {leg.numero}: "
                f"{leg.data_inicio!r}..{leg.data_fim!r}"
            )
        if start > end:
            raise ValueError(
                f"Legislature {leg.numero} start date {leg.data_inicio} is after end date {leg.data_fim}."
            )
        parsed_intervals.append((start, end, leg.numero))

    parsed_intervals.sort(key=lambda item: (item[0], item[1], item[2]))
    for idx in range(1, len(parsed_intervals)):
        prev_start, prev_end, prev_num = parsed_intervals[idx - 1]
        curr_start, _curr_end, curr_num = parsed_intervals[idx]
        if curr_start <= prev_end:
            raise ValueError(
                f"Overlapping legislature intervals: {prev_num} ({prev_start}..{prev_end}) "
                f"and {curr_num} starting {curr_start}."
            )

    if overrides is not None:
        for key, ov in overrides.items():
            if isinstance(key, bool) or not isinstance(key, int) or key <= 0:
                raise ValueError(f"Invalid override source_id key: {key!r}")
            if ov.source_id != key:
                raise ValueError(
                    f"Override key {key} does not match override.source_id {ov.source_id}."
                )
            if parse_strict_iso_date(ov.data_efetiva) is None:
                raise ValueError(
                    f"Invalid override effective date for source_id={key}: {ov.data_efetiva!r}"
                )
            if ov.data_catalogo and parse_strict_iso_date(ov.data_catalogo) is None:
                raise ValueError(
                    f"Invalid override catalog date for source_id={key}: {ov.data_catalogo!r}"
                )


def _field(obj: object, name: str) -> object:
    if isinstance(obj, Mapping):
        return obj.get(name)
    return getattr(obj, name, None)


def resolve_origin_law_ids(
    achados: Sequence[object],
    catalog: Sequence[object],
) -> list[int | None]:
    """Resolve each finding's origin to a catalog source_id via exact urn_origem and url_origem tiebreak.

    Never joins target fields (urn_alvo/url_alvo) and never double-counts ambiguous URNs.
    Works with both dataclass instances (Achado/NormaMeta) and JSON dict records.
    """
    by_urn: dict[str, list[tuple[int, str]]] = {}
    for entry in catalog:
        urn = str(_field(entry, "urn") or "").strip()
        if not urn:
            continue
        raw_sid = _field(entry, "source_id")
        if raw_sid is None or isinstance(raw_sid, bool):
            continue
        sid = int(raw_sid)
        url_norma = str(_field(entry, "url_norma") or "").strip()
        by_urn.setdefault(urn, []).append((sid, url_norma))

    resolved: list[int | None] = []
    for item in achados:
        urn = str(_field(item, "urn_origem") or "").strip()
        if not urn:
            resolved.append(None)
            continue
        candidates = by_urn.get(urn) or []
        if len(candidates) == 1:
            resolved.append(candidates[0][0])
            continue
        if len(candidates) > 1:
            url_origem = str(_field(item, "url_origem") or "").strip()
            if url_origem:
                matched = [sid for sid, url in candidates if url == url_origem]
                if len(matched) == 1:
                    resolved.append(matched[0])
                    continue
        resolved.append(None)
    return resolved


def resolve_norm_date(
    meta: object,
    overrides: Mapping[int, DateOverride] | None = None,
) -> tuple[date | None, DateOverride | None]:
    """Return effective catalog date for a norm, strictly from catalog `data` or a source_id override.

    Never falls back to `ano` or `data_publicacao`.
    """
    active_overrides = DATE_OVERRIDES if overrides is None else overrides
    raw_sid = _field(meta, "source_id")
    raw_data = _field(meta, "data")
    data_str = raw_data.strip() if isinstance(raw_data, str) else ""

    if (
        isinstance(raw_sid, int)
        and not isinstance(raw_sid, bool)
        and raw_sid in active_overrides
    ):
        ov = active_overrides[raw_sid]
        if not ov.data_catalogo or data_str == ov.data_catalogo:
            return parse_strict_iso_date(ov.data_efetiva), ov

    return parse_strict_iso_date(data_str), None


def assign_legislatura(
    effective_date: date | None,
    legislaturas: Sequence[Legislatura] = OFFICIAL_LEGISLATURAS,
) -> Legislatura | None:
    """Assign a date to its inclusive official legislature interval, or None if missing/out of range."""
    if effective_date is None:
        return None
    for leg in legislaturas:
        start = date.fromisoformat(leg.data_inicio)
        end = date.fromisoformat(leg.data_fim)
        if start <= effective_date <= end:
            return leg
    return None


def _rate_per_100(findings: int, catalog_norms: int) -> float | None:
    if catalog_norms <= 0:
        return None
    return round((100.0 * findings) / catalog_norms, 1)


def validate_prefeitos(prefeitos: Sequence[PrefeitoMandato]) -> None:
    """Validate mayor intervals: non-empty names, inclusive ISO dates, non-overlap, and cited sources."""
    if not prefeitos:
        raise ValueError("Mayor interval list must not be empty.")

    parsed: list[tuple[date, date, str]] = []
    for item in prefeitos:
        if not isinstance(item.nome, str) or not item.nome.strip():
            raise ValueError(f"Invalid mayor name: {item.nome!r}")
        start = parse_strict_iso_date(item.data_inicio)
        end = parse_strict_iso_date(item.data_fim)
        if start is None or end is None:
            raise ValueError(
                f"Invalid ISO date bounds for mayor {item.nome!r}: "
                f"{item.data_inicio!r}..{item.data_fim!r}"
            )
        if start > end:
            raise ValueError(
                f"Mayor {item.nome!r} start date {item.data_inicio} is after end date {item.data_fim}."
            )
        if not item.fontes:
            raise ValueError(
                f"Mayor interval {item.nome!r} must cite at least one source."
            )
        parsed.append((start, end, item.nome))

    parsed.sort(key=lambda entry: (entry[0], entry[1], entry[2]))
    for idx in range(1, len(parsed)):
        prev_start, prev_end, prev_name = parsed[idx - 1]
        curr_start, _curr_end, curr_name = parsed[idx]
        if curr_start <= prev_end:
            raise ValueError(
                f"Overlapping mayor intervals: {prev_name} ({prev_start}..{prev_end}) "
                f"and {curr_name} starting {curr_start}."
            )


def prefeitos_for_interval(
    data_inicio: str,
    data_fim: str,
    prefeitos: Sequence[PrefeitoMandato] = OFFICIAL_PREFEITOS,
) -> list[str]:
    """Return distinct overlapping mayor names in chronological order, deduplicating consecutive statuses."""
    start = parse_strict_iso_date(data_inicio)
    end = parse_strict_iso_date(data_fim)
    if start is None or end is None or start > end:
        return []

    overlapping: list[tuple[date, date, str]] = []
    for item in prefeitos:
        m_start = parse_strict_iso_date(item.data_inicio)
        m_end = parse_strict_iso_date(item.data_fim)
        if m_start is None or m_end is None:
            continue
        if m_start <= end and m_end >= start:
            overlapping.append((m_start, m_end, item.nome))

    overlapping.sort(key=lambda entry: (entry[0], entry[1]))
    names: list[str] = []
    for _m_start, _m_end, nome in overlapping:
        if not names or names[-1] != nome:
            names.append(nome)
    return names


def mayor_source_metadata() -> dict:
    """Return canonical serialized source metadata for municipal mayors."""
    return {
        "nome": PREFEITURA_PREFEITOS_SOURCE_NAME,
        "url": PREFEITURA_PREFEITOS_SOURCE_URL,
        "capturado_em": PREFEITURA_PREFEITOS_CAPTURED_AT,
    }


def backfill_legislature_mayors(
    leg_data: Mapping[str, object],
    *,
    legislaturas: Sequence[Legislatura] = OFFICIAL_LEGISLATURAS,
    prefeitos: Sequence[PrefeitoMandato] = OFFICIAL_PREFEITOS,
) -> dict:
    """Backfill missing mayor metadata on persisted legislature aggregates without altering counts."""
    canonical_by_key: dict[tuple[int, str, str], list[str]] = {
        (leg.numero, leg.data_inicio, leg.data_fim): prefeitos_for_interval(
            leg.data_inicio, leg.data_fim, prefeitos
        )
        for leg in legislaturas
    }

    out = dict(leg_data)
    raw_rows = leg_data.get("legislaturas")
    if isinstance(raw_rows, list):
        updated_rows: list[object] = []
        for row in raw_rows:
            if not isinstance(row, Mapping):
                updated_rows.append(row)
                continue
            row_copy = dict(row)
            existing = row_copy.get("prefeitos")
            has_existing = isinstance(existing, list) and any(
                isinstance(name, str) and name.strip() for name in existing
            )
            if not has_existing:
                num = row_copy.get("numero")
                inicio = row_copy.get("data_inicio")
                fim = row_copy.get("data_fim")
                if (
                    isinstance(num, int)
                    and not isinstance(num, bool)
                    and isinstance(inicio, str)
                    and isinstance(fim, str)
                ):
                    matched = canonical_by_key.get((num, inicio, fim))
                    if matched is not None:
                        row_copy["prefeitos"] = list(matched)
            updated_rows.append(row_copy)
        out["legislaturas"] = updated_rows

    existing_source = out.get("fonte_prefeitos")
    if not isinstance(existing_source, Mapping) or not existing_source.get("url"):
        out["fonte_prefeitos"] = mayor_source_metadata()

    return out


def compute_legislature_aggregates(
    catalog: Sequence[object],
    achados: Sequence[object],
    *,
    usable_text_source_ids: Collection[int] | None = None,
    legislaturas: Sequence[Legislatura] = OFFICIAL_LEGISLATURAS,
    overrides: Mapping[int, DateOverride] | None = None,
    prefeitos: Sequence[PrefeitoMandato] = OFFICIAL_PREFEITOS,
) -> dict:
    """Compute per-legislature catalog, usable-text, affected-norm, finding, and rate aggregates."""
    active_overrides = DATE_OVERRIDES if overrides is None else overrides
    validate_legislaturas(legislaturas, active_overrides)
    validate_prefeitos(prefeitos)

    usable_sids: set[int] = set(usable_text_source_ids or ())
    leg_bounds: list[tuple[Legislatura, date, date]] = [
        (leg, date.fromisoformat(leg.data_inicio), date.fromisoformat(leg.data_fim))
        for leg in legislaturas
    ]

    catalog_sids_by_bucket: dict[int | None, set[int]] = {
        leg.numero: set() for leg in legislaturas
    }
    catalog_sids_by_bucket[None] = set()
    usable_sids_by_bucket: dict[int | None, set[int]] = {
        leg.numero: set() for leg in legislaturas
    }
    usable_sids_by_bucket[None] = set()
    affected_sids_by_bucket: dict[int | None, set[int]] = {
        leg.numero: set() for leg in legislaturas
    }
    affected_sids_by_bucket[None] = set()
    findings_by_bucket: dict[int | None, int] = {leg.numero: 0 for leg in legislaturas}
    findings_by_bucket[None] = 0
    cat_by_bucket: dict[int | None, dict[str, int]] = {
        leg.numero: {} for leg in legislaturas
    }
    cat_by_bucket[None] = {}
    grau_by_bucket: dict[int | None, dict[str, int]] = {
        leg.numero: {} for leg in legislaturas
    }
    grau_by_bucket[None] = {}

    bucket_by_sid: dict[int, int | None] = {}
    applied_overrides: list[dict] = []
    seen_override_sids: set[int] = set()
    max_effective_date: date | None = None

    for meta in catalog:
        raw_sid = _field(meta, "source_id")
        if raw_sid is None or isinstance(raw_sid, bool):
            continue
        sid = int(raw_sid)
        if sid in bucket_by_sid:
            continue

        eff_date, used_override = resolve_norm_date(meta, active_overrides)
        if used_override is not None and sid not in seen_override_sids:
            seen_override_sids.add(sid)
            applied_overrides.append(
                {
                    "source_id": used_override.source_id,
                    "norma": used_override.norma,
                    "data_catalogo": used_override.data_catalogo,
                    "data_efetiva": used_override.data_efetiva,
                    "motivo": used_override.motivo,
                    "url_norma": used_override.url_norma,
                }
            )

        if eff_date is not None and (
            max_effective_date is None or eff_date > max_effective_date
        ):
            max_effective_date = eff_date

        bucket: int | None = None
        if eff_date is not None:
            for leg, start, end in leg_bounds:
                if start <= eff_date <= end:
                    bucket = leg.numero
                    break

        bucket_by_sid[sid] = bucket
        catalog_sids_by_bucket[bucket].add(sid)
        if sid in usable_sids:
            usable_sids_by_bucket[bucket].add(sid)

    origin_ids = resolve_origin_law_ids(achados, catalog)
    unlinked_findings = 0
    for item, sid in zip(achados, origin_ids, strict=True):
        if sid is None or sid not in bucket_by_sid:
            unlinked_findings += 1
            continue
        bucket = bucket_by_sid[sid]
        affected_sids_by_bucket[bucket].add(sid)
        findings_by_bucket[bucket] += 1
        cat = str(_field(item, "categoria") or "").strip() or "desconhecida"
        cat_by_bucket[bucket][cat] = cat_by_bucket[bucket].get(cat, 0) + 1
        grau = str(_field(item, "grau") or "").strip() or "desconhecido"
        grau_by_bucket[bucket][grau] = grau_by_bucket[bucket].get(grau, 0) + 1

    legislaturas_rows: list[dict] = []
    for leg, start, end in sorted(
        leg_bounds, key=lambda item: item[0].numero, reverse=True
    ):
        cat_n = len(catalog_sids_by_bucket[leg.numero])
        txt_n = len(usable_sids_by_bucket[leg.numero])
        aff_n = len(affected_sids_by_bucket[leg.numero])
        f_n = findings_by_bucket[leg.numero]
        em_andamento = bool(
            max_effective_date is not None and start <= max_effective_date < end
        )
        legislaturas_rows.append(
            {
                "numero": leg.numero,
                "rotulo": leg.rotulo,
                "data_inicio": leg.data_inicio,
                "data_fim": leg.data_fim,
                "prefeitos": prefeitos_for_interval(
                    leg.data_inicio, leg.data_fim, prefeitos
                ),
                "em_andamento": em_andamento,
                "normas_catalogo": cat_n,
                "normas_com_texto": txt_n,
                "normas_afetadas": aff_n,
                "achados": f_n,
                "achados_por_100_normas": _rate_per_100(f_n, cat_n),
                "por_categoria": dict(sorted(cat_by_bucket[leg.numero].items())),
                "por_grau": dict(sorted(grau_by_bucket[leg.numero].items())),
            }
        )

    unid_cat = len(catalog_sids_by_bucket[None])
    unid_txt = len(usable_sids_by_bucket[None])
    unid_aff = len(affected_sids_by_bucket[None])
    unid_f = findings_by_bucket[None]
    periodo_nao_identificado = {
        "rotulo": UNIDENTIFIED_PERIOD_LABEL,
        "normas_catalogo": unid_cat,
        "normas_com_texto": unid_txt,
        "normas_afetadas": unid_aff,
        "achados": unid_f,
        "achados_por_100_normas": _rate_per_100(unid_f, unid_cat),
        "por_categoria": dict(sorted(cat_by_bucket[None].items())),
        "por_grau": dict(sorted(grau_by_bucket[None].items())),
    }

    reconciliacao = {
        "normas_catalogo_total": sum(r["normas_catalogo"] for r in legislaturas_rows)
        + unid_cat,
        "normas_com_texto_total": sum(r["normas_com_texto"] for r in legislaturas_rows)
        + unid_txt,
        "normas_afetadas_total": sum(r["normas_afetadas"] for r in legislaturas_rows)
        + unid_aff,
        "achados_total": sum(r["achados"] for r in legislaturas_rows)
        + unid_f
        + unlinked_findings,
        "achados_nao_vinculados": unlinked_findings,
    }

    return {
        "versao": 1,
        "fonte": {
            "nome": SAPL_LEGISLATURAS_SOURCE_NAME,
            "url": SAPL_LEGISLATURAS_SOURCE_URL,
            "capturado_em": SAPL_LEGISLATURAS_CAPTURED_AT,
        },
        "fonte_prefeitos": mayor_source_metadata(),
        "dados_ate": max_effective_date.isoformat()
        if max_effective_date is not None
        else None,
        "overrides_aplicados": sorted(applied_overrides, key=lambda o: o["source_id"]),
        "legislaturas": legislaturas_rows,
        "periodo_nao_identificado": periodo_nao_identificado,
        "reconciliacao": reconciliacao,
    }


validate_legislaturas(OFFICIAL_LEGISLATURAS, DATE_OVERRIDES)
validate_prefeitos(OFFICIAL_PREFEITOS)
