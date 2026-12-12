"""Quorum rule evaluation against recorded SAPL votes.

Keeps quorum rule and membership selection separate from SAPL vote records,
mirrors `BrLaw/Quorum.lean` thresholds and semantics, and writes `resultados/quorum.json`.
"""

from __future__ import annotations

import json
import re
from collections.abc import Iterable
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from scripts.sources.sapl import NormaMeta
from scripts.text_utils import normalize_ascii as _normalize_ascii

RULE_LABELS = {
    "maioriaAbsoluta": "maioria absoluta",
    "doisTercos": "dois terços",
}

VALID_RULES = frozenset(RULE_LABELS)


@dataclass
class QuorumConfig:
    """Separately supplied quorum rules and total house membership."""

    membros: Any = None
    regras_por_tipo: dict[str, str] = field(default_factory=dict)
    regras_por_norma: dict[str, str] = field(default_factory=dict)
    membros_por_norma: dict[str, Any] = field(default_factory=dict)
    materia_por_norma: dict[str, Any] = field(default_factory=dict)
    turnos_por_tipo: dict[str, Any] = field(default_factory=dict)
    turnos_por_norma: dict[str, Any] = field(default_factory=dict)

    @classmethod
    def from_dict(cls, raw: dict[str, Any]) -> QuorumConfig:
        return cls(
            membros=raw.get("membros"),
            regras_por_tipo=dict(raw.get("regras_por_tipo") or {}),
            regras_por_norma=dict(raw.get("regras_por_norma") or {}),
            membros_por_norma=dict(raw.get("membros_por_norma") or {}),
            materia_por_norma=dict(raw.get("materia_por_norma") or {}),
            turnos_por_tipo=dict(raw.get("turnos_por_tipo") or {}),
            turnos_por_norma=dict(raw.get("turnos_por_norma") or {}),
        )


def load_quorum_config(path: Path) -> QuorumConfig:
    raw = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(raw, dict):
        raise ValueError("Quorum config JSON must be an object.")
    return QuorumConfig.from_dict(raw)


def coerce_quorum_config(
    config: QuorumConfig | dict[str, Any] | None,
) -> QuorumConfig | None:
    if config is None:
        return None
    if isinstance(config, QuorumConfig):
        return config
    if isinstance(config, dict):
        return QuorumConfig.from_dict(config)
    raise TypeError(f"Unsupported quorum config type: {type(config).__name__}")


def limiar_quorum(regra: str, membros: int) -> int:
    """Minimum yes votes required for `regra` given positive `membros`."""
    if isinstance(membros, bool) or not isinstance(membros, int) or membros <= 0:
        raise ValueError(f"membros must be a positive int, got {membros!r}")
    if regra == "maioriaAbsoluta":
        return membros // 2 + 1
    if regra == "doisTercos":
        return (2 * membros + 2) // 3
    raise ValueError(f"Unknown quorum rule: {regra!r}")


def _parse_non_neg_int(val: Any) -> tuple[int | None, bool]:
    """Return `(value, is_valid)`. `None` is missing `(None, True)`.
    Rejects `bool`, `float`, negative ints, and non-integers."""
    if val is None:
        return None, True
    if isinstance(val, bool):
        return None, False
    if isinstance(val, int):
        return (val, True) if val >= 0 else (None, False)
    return None, False


def _parse_pos_int(val: Any) -> tuple[int | None, bool]:
    """Return `(value, is_valid)` for strictly positive integers. `None` -> `(None, True)`."""
    parsed, ok = _parse_non_neg_int(val)
    if not ok:
        return None, False
    if parsed is None:
        return None, True
    if parsed == 0:
        return None, False
    return parsed, True


def _extract_sapl_outcome(record: dict[str, Any]) -> tuple[str, bool | None]:
    """Return `(label, approved_flag)` from a SAPL vote record.

    `approved_flag` is `True` only when SAPL explicitly marks the vote approved,
    `False` when marked rejected, and `None` when absent or indeterminate.
    """
    natureza = (
        str(record.get("resultado_natureza") or record.get("natureza") or "")
        .strip()
        .upper()
    )
    raw_tipo = record.get("tipo_resultado_votacao")
    tipo_str = raw_tipo if isinstance(raw_tipo, str) else ""
    label = str(
        record.get("resultado_nome")
        or record.get("resultado")
        or tipo_str
        or record.get("__str__")
        or ""
    ).strip()

    if natureza == "A":
        return label or "Aprovado", True
    if natureza == "R":
        return label or "Rejeitado", False

    norm = _normalize_ascii(label)
    if not norm:
        return "", None
    if any(
        tok in norm
        for tok in ("rejeitad", "nao aprovad", "desaprovad", "prejudicad", "retirad")
    ):
        return label, False
    if "aprovad" in norm:
        return label, True
    return label, None


def _extract_counts(
    record: dict[str, Any],
) -> tuple[int | None, int | None, int | None, bool]:
    """Extract `(sim, nao, abstencoes, valid)` from a SAPL or normalized vote dict."""
    raw_sim = (
        record["numero_votos_sim"]
        if "numero_votos_sim" in record
        else record.get("sim")
    )
    raw_nao = (
        record["numero_votos_nao"]
        if "numero_votos_nao" in record
        else record.get("nao")
    )
    raw_abs = (
        record["numero_votos_abstencoes"]
        if "numero_votos_abstencoes" in record
        else record.get("abstencoes")
    )

    sim, sim_ok = _parse_non_neg_int(raw_sim)
    nao, nao_ok = _parse_non_neg_int(raw_nao)
    abst, abs_ok = _parse_non_neg_int(raw_abs)

    if not (sim_ok and nao_ok and abs_ok):
        return None, None, None, False
    return sim, nao, abst, True


def _vote_result(
    status: str,
    motivo: str,
    *,
    regra: str | None = None,
    membros: int | None = None,
    limiar: int | None = None,
    sim: int | None = None,
    nao: int | None = None,
    abstencoes: int | None = None,
    votos_validos: int | None = None,
    total_registrado: int | None = None,
) -> dict[str, Any]:
    return {
        "status": status,
        "motivo": motivo,
        "regra": regra,
        "membros": membros,
        "limiar": limiar,
        "sim": sim,
        "nao": nao,
        "abstencoes": abstencoes,
        "votos_validos": votos_validos,
        "total_registrado": total_registrado,
    }


def evaluate_vote(
    regra: str | None,
    membros: Any,
    registro: dict[str, Any] | None,
) -> dict[str, Any]:
    """Evaluate a single optional vote record against separately supplied rule and membership."""
    membros_val, membros_ok = _parse_pos_int(membros)
    if not membros_ok:
        return _vote_result("dadosInvalidos", "membros_invalido", regra=regra)

    if regra is None:
        return _vote_result("desconhecido", "regra_ausente", membros=membros_val)

    if regra not in VALID_RULES:
        return _vote_result(
            "dadosInvalidos", "regra_invalida", regra=regra, membros=membros_val
        )

    if membros_val is None:
        return _vote_result("desconhecido", "membros_ausentes", regra=regra)

    limiar = limiar_quorum(regra, membros_val)

    if registro is None:
        return _vote_result(
            "desconhecido",
            "votacao_indisponivel",
            regra=regra,
            membros=membros_val,
            limiar=limiar,
        )

    sim, nao, abst, counts_ok = _extract_counts(registro)
    if not counts_ok:
        return _vote_result(
            "dadosInvalidos",
            "contagem_invalida",
            regra=regra,
            membros=membros_val,
            limiar=limiar,
        )

    if sim is None or nao is None:
        return _vote_result(
            "desconhecido",
            "contagem_ausente",
            regra=regra,
            membros=membros_val,
            limiar=limiar,
            sim=sim,
            nao=nao,
            abstencoes=abst,
        )

    abst_val = abst if abst is not None else 0
    votos_validos = sim + nao
    total_registrado = votos_validos + abst_val

    if total_registrado > membros_val:
        return _vote_result(
            "dadosInvalidos",
            "total_excede_membros",
            regra=regra,
            membros=membros_val,
            limiar=limiar,
            sim=sim,
            nao=nao,
            abstencoes=abst_val,
            votos_validos=votos_validos,
            total_registrado=total_registrado,
        )

    status, motivo = (
        ("atingiu", "quorum_atingido")
        if sim >= limiar
        else ("insuficiente", "abaixo_do_limiar")
    )
    return _vote_result(
        status,
        motivo,
        regra=regra,
        membros=membros_val,
        limiar=limiar,
        sim=sim,
        nao=nao,
        abstencoes=abst_val,
        votos_validos=votos_validos,
        total_registrado=total_registrado,
    )


def _norm_label(meta: NormaMeta) -> str:
    return f"{meta.tipo_sigla} {meta.numero}/{meta.ano}"


def _lookup_norm_override(mapping: dict[str, Any], meta: NormaMeta) -> tuple[bool, Any]:
    if meta.urn in mapping:
        return True, mapping[meta.urn]
    label = _norm_label(meta)
    if label in mapping:
        return True, mapping[label]
    return False, None


def resolve_rule_for_norm(meta: NormaMeta, config: QuorumConfig | None) -> str | None:
    if config is None:
        return None
    found, val = _lookup_norm_override(config.regras_por_norma, meta)
    if found:
        return val
    sigla = meta.tipo_sigla.upper()
    if sigla in config.regras_por_tipo:
        return config.regras_por_tipo[sigla]
    if meta.tipo_sigla in config.regras_por_tipo:
        return config.regras_por_tipo[meta.tipo_sigla]
    return None


def resolve_membership_for_norm(meta: NormaMeta, config: QuorumConfig | None) -> Any:
    if config is None:
        return None
    found, val = _lookup_norm_override(config.membros_por_norma, meta)
    if found:
        return val
    return config.membros


def resolve_materia_for_norm(
    meta: NormaMeta, config: QuorumConfig | None
) -> tuple[int | None, bool]:
    if config is not None:
        found, val = _lookup_norm_override(config.materia_por_norma, meta)
        if found:
            return _parse_pos_int(val)
    return _parse_pos_int(meta.materia_id)


def _parse_required_rounds(val: Any) -> tuple[int | None, bool]:
    parsed, ok = _parse_pos_int(val)
    if not ok:
        return None, False
    if parsed is None:
        return None, True
    if parsed not in (1, 2):
        return None, False
    return parsed, True


def resolve_required_rounds_for_norm(
    meta: NormaMeta,
    config: QuorumConfig | None,
    regra: str | None = None,
) -> tuple[int | None, bool]:
    """Return `(required_rounds, is_valid)` supplied separately from SAPL votes."""
    if config is not None:
        found, val = _lookup_norm_override(config.turnos_por_norma, meta)
        if found:
            return _parse_required_rounds(val)
        sigla = meta.tipo_sigla.upper()
        if sigla in config.turnos_por_tipo:
            return _parse_required_rounds(config.turnos_por_tipo[sigla])
        if meta.tipo_sigla in config.turnos_por_tipo:
            return _parse_required_rounds(config.turnos_por_tipo[meta.tipo_sigla])
    if meta.tipo_sigla.upper() == "ELO" or regra == "doisTercos":
        return 2, True
    return None, True


def select_materia_ids_for_quorum(
    catalog: list[NormaMeta], config: QuorumConfig | None
) -> list[int]:
    """Return deduplicated matter IDs for norms explicitly covered by `config`."""
    if config is None:
        return []
    out: list[int] = []
    seen: set[int] = set()
    for meta in catalog:
        if resolve_rule_for_norm(meta, config) is None:
            continue
        mid, ok = resolve_materia_for_norm(meta, config)
        if ok and mid is not None and mid not in seen:
            seen.add(mid)
            out.append(mid)
    return out


def _vote_sort_key(rec: dict[str, Any]) -> tuple[str, int]:
    date_str = str(rec.get("data_hora") or rec.get("data") or "")
    vid, ok = _parse_non_neg_int(rec.get("id"))
    return (date_str, vid if (ok and vid is not None) else 0)


def _index_votacoes_by_materia(
    votacoes: list[dict[str, Any]] | None,
) -> dict[int, list[dict[str, Any]]]:
    by_materia: dict[int, list[dict[str, Any]]] = {}
    if not votacoes:
        return by_materia
    for rec in votacoes:
        if not isinstance(rec, dict):
            continue
        raw_mid = rec["materia"] if "materia" in rec else rec.get("materia_id")
        mid, ok = _parse_pos_int(raw_mid)
        if ok and mid is not None:
            by_materia.setdefault(mid, []).append(rec)
    for recs in by_materia.values():
        recs.sort(key=_vote_sort_key)
    return by_materia


_ROUND_1_RE = re.compile(
    r"\b(?:1\s*[oº°]?|primeir[oa])\s+(?:turno|votacao|discussao)\b"
)
_ROUND_2_RE = re.compile(r"\b(?:2\s*[oº°]?|segund[oa])\s+(?:turno|votacao|discussao)\b")
_ROUND_SINGLE_RE = re.compile(
    r"\b(?:(?:turno|votacao|discussao)\s+unic[oa]|unic[oa]\s+(?:turno|votacao|discussao))\b"
)


def _extract_round(rec: dict[str, Any]) -> str | None:
    """Identify the passage round (`1_turno`, `2_turno`, `turno_unico`) or `None`."""
    explicit = rec.get("turno")
    if isinstance(explicit, int) and not isinstance(explicit, bool):
        if explicit == 1:
            return "1_turno"
        if explicit == 2:
            return "2_turno"
    elif isinstance(explicit, str) and explicit.strip():
        norm = _normalize_ascii(explicit.strip())
        if norm in (
            "1",
            "1o",
            "1_turno",
            "primeiro",
            "primeiro_turno",
        ) or _ROUND_1_RE.search(norm):
            return "1_turno"
        if norm in (
            "2",
            "2o",
            "2_turno",
            "segundo",
            "segundo_turno",
        ) or _ROUND_2_RE.search(norm):
            return "2_turno"
        if norm in ("unico", "turno_unico") or _ROUND_SINGLE_RE.search(norm):
            return "turno_unico"

    for key in ("resultado_nome", "resultado", "observacao", "__str__"):
        raw = rec.get(key)
        if not isinstance(raw, str) or not raw.strip():
            continue
        norm = _normalize_ascii(raw)
        has_1 = bool(_ROUND_1_RE.search(norm))
        has_2 = bool(_ROUND_2_RE.search(norm))
        has_single = bool(_ROUND_SINGLE_RE.search(norm))
        if sum((has_1, has_2, has_single)) == 1:
            if has_1:
                return "1_turno"
            if has_2:
                return "2_turno"
            return "turno_unico"
    return None


def _extract_votacoes_input(
    votacoes: list[dict[str, Any]] | dict[str, Any] | None,
    incomplete_materia_ids: Iterable[int] | None = None,
) -> tuple[list[dict[str, Any]], set[int]]:
    records: list[dict[str, Any]] = []
    incomplete: set[int] = set()

    if isinstance(votacoes, dict):
        records = [r for r in (votacoes.get("records") or []) if isinstance(r, dict)]
        for raw_id in votacoes.get("incomplete_materia_ids") or []:
            mid, ok = _parse_pos_int(raw_id)
            if ok and mid is not None:
                incomplete.add(mid)
        for err in votacoes.get("errors") or []:
            if isinstance(err, dict):
                mid, ok = _parse_pos_int(err.get("materia_id"))
                if ok and mid is not None:
                    incomplete.add(mid)
    elif isinstance(votacoes, list):
        records = [r for r in votacoes if isinstance(r, dict)]

    if incomplete_materia_ids is not None:
        for raw_id in incomplete_materia_ids:
            mid, ok = _parse_pos_int(raw_id)
            if ok and mid is not None:
                incomplete.add(mid)

    return records, incomplete


def _is_round_eligible(required_rounds: int | None, turno: str | None) -> bool:
    if required_rounds == 1:
        return turno != "2_turno"
    if required_rounds == 2:
        return turno in ("1_turno", "2_turno")
    return True


def _evaluate_materia_votes(
    regra: str,
    membros_val: int,
    matter_votes: list[dict[str, Any]],
    required_rounds: int | None = None,
) -> tuple[
    dict[str, Any], dict[str, Any] | None, str, bool | None, list[dict[str, Any]]
]:
    """Evaluate all passage rounds for a matter without summing across rounds.

    Returns `(evaluation, selected_vote, resultado_sapl, aprovado_sapl, turnos)`.
    """
    limiar = limiar_quorum(regra, membros_val)
    if not matter_votes:
        return evaluate_vote(regra, membros_val, None), None, "", None, []

    round_items: list[
        tuple[
            dict[str, Any], str | None, dict[str, Any], str, bool | None, dict[str, Any]
        ]
    ] = []
    for rec in matter_votes:
        turno = _extract_round(rec)
        ev = evaluate_vote(regra, membros_val, rec)
        res_sapl, aprov_sapl = _extract_sapl_outcome(rec)
        vid, vid_ok = _parse_pos_int(rec.get("id"))
        turno_entry = {
            "turno": turno,
            "votacao_id": vid if vid_ok else None,
            "sim": ev["sim"],
            "nao": ev["nao"],
            "abstencoes": ev["abstencoes"],
            "votos_validos": ev["votos_validos"],
            "total_registrado": ev["total_registrado"],
            "resultado_sapl": res_sapl,
            "aprovado_sapl": aprov_sapl,
            "status": ev["status"],
            "motivo": ev["motivo"],
        }
        round_items.append((rec, turno, ev, res_sapl, aprov_sapl, turno_entry))

    turnos = [item[5] for item in round_items]

    if len(round_items) == 1:
        rec, turno, ev, res_sapl, aprov_sapl, _ = round_items[0]
        if required_rounds == 1:
            if not _is_round_eligible(required_rounds, turno):
                return (
                    _vote_result(
                        "desconhecido",
                        "turnos_nao_identificados",
                        regra=regra,
                        membros=membros_val,
                        limiar=limiar,
                    ),
                    None,
                    "",
                    None,
                    turnos,
                )
            return ev, rec, res_sapl, aprov_sapl, turnos
        if required_rounds == 2:
            if turno is None:
                return (
                    _vote_result(
                        "desconhecido",
                        "turnos_nao_identificados",
                        regra=regra,
                        membros=membros_val,
                        limiar=limiar,
                    ),
                    None,
                    "",
                    None,
                    turnos,
                )
            if turno == "turno_unico":
                return (
                    _vote_result(
                        "desconhecido",
                        "turno_ausente",
                        regra=regra,
                        membros=membros_val,
                        limiar=limiar,
                    ),
                    None,
                    "",
                    None,
                    turnos,
                )
        if turno in ("1_turno", "2_turno"):
            if ev["status"] == "dadosInvalidos" or (
                ev["status"] == "insuficiente" and aprov_sapl is True
            ):
                return ev, rec, res_sapl, aprov_sapl, turnos
            return (
                _vote_result(
                    "desconhecido",
                    "turno_ausente",
                    regra=regra,
                    membros=membros_val,
                    limiar=limiar,
                ),
                None,
                "",
                None,
                turnos,
            )
        return ev, rec, res_sapl, aprov_sapl, turnos

    round_labels = [item[1] for item in round_items]
    if (
        required_rounds == 1
        or any(
            lbl is None or not _is_round_eligible(required_rounds, lbl)
            for lbl in round_labels
        )
        or "turno_unico" in round_labels
        or len(set(round_labels)) != len(round_labels)
    ):
        return (
            _vote_result(
                "desconhecido",
                "turnos_nao_identificados",
                regra=regra,
                membros=membros_val,
                limiar=limiar,
            ),
            None,
            "",
            None,
            turnos,
        )

    for rec, _, ev, res_sapl, aprov_sapl, _ in round_items:
        if ev["status"] == "dadosInvalidos":
            return ev, rec, res_sapl, aprov_sapl, turnos
    for rec, _, ev, res_sapl, aprov_sapl, _ in round_items:
        if ev["status"] == "insuficiente" and aprov_sapl is True:
            return ev, rec, res_sapl, aprov_sapl, turnos
    for rec, _, ev, res_sapl, aprov_sapl, _ in round_items:
        if ev["status"] == "desconhecido":
            return ev, rec, res_sapl, aprov_sapl, turnos
    for rec, _, ev, res_sapl, aprov_sapl, _ in round_items:
        if ev["status"] == "insuficiente":
            return ev, rec, res_sapl, aprov_sapl, turnos

    rec, _, ev, res_sapl, aprov_sapl, _ = round_items[-1]
    return ev, rec, res_sapl, aprov_sapl, turnos


def eligible_approved_shortfall_rounds(entry: dict[str, Any]) -> list[dict[str, Any]]:
    """Return independently evaluated passage rounds eligible for a confirmed shortfall finding."""
    if entry.get("motivo") in ("coleta_incompleta", "turnos_nao_identificados"):
        return []
    required_rounds = entry.get("turnos_exigidos")
    turnos = entry.get("turnos") or []
    out: list[dict[str, Any]] = []
    for rnd in turnos:
        if rnd["status"] != "insuficiente" or rnd["aprovado_sapl"] is not True:
            continue
        if not _is_round_eligible(required_rounds, rnd.get("turno")):
            continue
        out.append(rnd)
    if not out and entry["status"] == "insuficiente" and entry["aprovado_sapl"] is True:
        return [entry]
    return out


def evaluate_corpus_quorum(
    catalog: list[NormaMeta],
    quorum_config: QuorumConfig | dict[str, Any] | None = None,
    votacoes: list[dict[str, Any]] | dict[str, Any] | None = None,
    incomplete_materia_ids: Iterable[int] | None = None,
) -> dict[str, Any]:
    """Evaluate quorum compliance for every norm in `catalog` and return a structured report."""
    cfg = coerce_quorum_config(quorum_config)
    vote_records, incomplete_ids = _extract_votacoes_input(
        votacoes, incomplete_materia_ids
    )
    votes_by_materia = _index_votacoes_by_materia(vote_records)

    counts = {
        "total_avaliadas": 0,
        "atingiu": 0,
        "insuficiente": 0,
        "insuficiente_aprovado": 0,
        "desconhecido": 0,
        "dadosInvalidos": 0,
    }
    registros: list[dict[str, Any]] = []

    for meta in catalog:
        label = _norm_label(meta)
        regra = resolve_rule_for_norm(meta, cfg)
        raw_membros = resolve_membership_for_norm(meta, cfg)
        materia_id, materia_ok = resolve_materia_for_norm(meta, cfg)
        required_rounds, rounds_ok = resolve_required_rounds_for_norm(
            meta, cfg, regra=regra
        )

        membros_val, membros_ok = _parse_pos_int(raw_membros)
        selected_vote: dict[str, Any] | None = None
        matter_votes: list[dict[str, Any]] = []
        turnos: list[dict[str, Any]] = []
        resultado_sapl = ""
        aprovado_sapl: bool | None = None

        if not membros_ok:
            ev = evaluate_vote(regra, raw_membros, None)
        elif regra is None:
            ev = evaluate_vote(None, raw_membros, None)
        elif regra not in VALID_RULES:
            ev = evaluate_vote(regra, raw_membros, None)
        elif membros_val is None:
            ev = evaluate_vote(regra, None, None)
        elif not rounds_ok:
            ev = _vote_result(
                "dadosInvalidos",
                "turnos_invalido",
                regra=regra,
                membros=membros_val,
                limiar=limiar_quorum(regra, membros_val),
            )
        elif not materia_ok:
            ev = _vote_result(
                "dadosInvalidos",
                "materia_invalida",
                regra=regra,
                membros=membros_val,
                limiar=limiar_quorum(regra, membros_val),
            )
        elif materia_id is None:
            ev = _vote_result(
                "desconhecido",
                "materia_nao_vinculada",
                regra=regra,
                membros=membros_val,
                limiar=limiar_quorum(regra, membros_val),
            )
        elif materia_id in incomplete_ids:
            matter_votes = votes_by_materia.get(materia_id, [])
            ev = _vote_result(
                "desconhecido",
                "coleta_incompleta",
                regra=regra,
                membros=membros_val,
                limiar=limiar_quorum(regra, membros_val),
            )
        else:
            matter_votes = votes_by_materia.get(materia_id, [])
            ev, selected_vote, resultado_sapl, aprovado_sapl, turnos = (
                _evaluate_materia_votes(
                    regra, membros_val, matter_votes, required_rounds=required_rounds
                )
            )

        votacao_id = None
        if selected_vote is not None:
            vid, vid_ok = _parse_pos_int(selected_vote.get("id"))
            votacao_id = vid if vid_ok else None

        status = ev["status"]
        entry = {
            "urn": meta.urn,
            "norma": label,
            "url_norma": meta.url_norma,
            "materia_id": materia_id,
            "regra": ev["regra"],
            "membros": ev["membros"],
            "limiar": ev["limiar"],
            "turnos_exigidos": required_rounds,
            "votacao_id": votacao_id,
            "sim": ev["sim"],
            "nao": ev["nao"],
            "abstencoes": ev["abstencoes"],
            "votos_validos": ev["votos_validos"],
            "total_registrado": ev["total_registrado"],
            "resultado_sapl": resultado_sapl,
            "aprovado_sapl": aprovado_sapl,
            "status": status,
            "motivo": ev["motivo"],
            "registros_na_materia": len(matter_votes),
            "turnos": turnos,
        }
        counts["total_avaliadas"] += 1
        counts[status] = counts.get(status, 0) + 1
        if eligible_approved_shortfall_rounds(entry):
            counts["insuficiente_aprovado"] += 1

        registros.append(entry)

    return {
        "resumo": counts,
        "registros": registros,
    }


def write_quorum_report(report: dict[str, Any], out_dir: Path) -> Path:
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / "quorum.json"
    path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    return path
