"""Generate Lean 4 theorem candidates (for checking with `decide +kernel`) from resultados/achados.json."""

from __future__ import annotations

import json
from pathlib import Path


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
    return s.replace("\\", "\\\\").replace('"', '\\"')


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
        "import BrLaw.Quorum",
        "",
        "/-!",
        f"# BrLaw.Achados.{mod}",
        "",
        "Arquivo gerado automaticamente por `scripts/gen_lean.py`.",
        "Cada achado gera uma proposição sobre os valores codificados para checagem com `decide +kernel`.",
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
        comment = " ".join(
            f"{item['id']} | {item['norma_origem']} | {item['detalhe']}".split()
        )
        lines.append(f"-- {comment}")

        if cat == "data_impossivel":
            lines.append(
                f"theorem {thm} : BrLaw.Texto.dataValida "
                f"{payload['dia']} {payload['mes']} {payload['ano']} = false := by decide +kernel"
            )
            count += 1
        elif cat == "prazo_vencido_na_publicacao":
            lines.append(
                f"theorem {thm} : BrLaw.Texto.prazoVencidoNaPublicacao "
                f"{payload['prazo']} {payload['publicacao']} = true := by decide +kernel"
            )
            count += 1
        elif cat == "palavra_repetida":
            ws = ", ".join(f'"{_escape_lean_str(w)}"' for w in payload["palavras"])
            lines.append(
                f"theorem {thm} : BrLaw.Texto.palavrasRepetidas [{ws}] = [0] := by decide +kernel"
            )
            count += 1
        elif cat == "numeracao_duplicada":
            xs = ", ".join(str(x) for x in payload["artigos_ordem"])
            dup0 = payload["duplicados"][0]
            lines.append(
                f"theorem {thm} : (BrLaw.duplicados [{xs}]).contains {dup0} = true := by decide +kernel"
            )
            count += 1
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
            lines.append(
                f"theorem {thm} : BrLaw.avaliar {thm}_alvo "
                f"⟨1, {rem['artigo']}, {rem['paragrafo']}, {rem['inciso']}⟩ = .{esp} := by decide +kernel"
            )
            count += 1
        elif cat == "hierarquia_normativa":
            lines.append(
                f"theorem {thm} : BrLaw.Regras.podeAlterar .{payload['origem']} .{payload['alvo']} = false := by decide +kernel"
            )
            count += 1
        elif cat == "paragrafo_unico_com_numerado":
            ps = ", ".join(str(x) for x in payload["paragrafos"])
            lines.append(
                f"theorem {thm} : BrLaw.Regras.conflitoParagrafoUnico [{ps}] = true := by decide +kernel"
            )
            count += 1
        elif cat == "revogacao_duplicada":
            lines.append(
                f"theorem {thm} : BrLaw.Regras.revogacaoDuplicada "
                f"{payload['primeira']} {payload['segunda']} = true := by decide +kernel"
            )
            count += 1
        elif cat == "remissao_futura":
            lines.append(
                f"theorem {thm} : BrLaw.Regras.remissaoFutura "
                f"{payload['data_origem']} {payload['data_alvo']} = true := by decide +kernel"
            )
            count += 1
        elif cat == "credito_adicional_soma_incorreta":
            ps = ", ".join(str(x) for x in payload["parcelas"])
            lines.append(
                f"theorem {thm} : BrLaw.Regras.somaConfere "
                f"{payload['declarado']} [{ps}] = false := by decide +kernel"
            )
            count += 1
        elif cat == "publicacao_anterior_sancao":
            lines.append(
                f"theorem {thm} : BrLaw.Regras.publicacaoAnteriorSancao "
                f"{payload['data_sancao']} {payload['data_publicacao']} = true := by decide +kernel"
            )
            count += 1
        elif cat == "clausula_revogacao_generica":
            lines.append(
                f"theorem {thm} : BrLaw.Regras.clausulaRevogacaoGenericaProibida "
                f"{payload['data_norma']} = true := by decide +kernel"
            )
            count += 1
        elif cat == "formatacao_artigo_lc95":
            pref = "true" if payload["usa_prefixo_art"] else "false"
            ordi = "true" if payload["usa_ordinal"] else "false"
            lines.append(
                f"theorem {thm} : BrLaw.Regras.formatacaoArtigoLC95Valida "
                f"{payload['numero']} {pref} {ordi} = false := by decide +kernel"
            )
            count += 1
        elif cat == "paragrafo_unico_numerado":
            ativos = ", ".join(str(x) for x in payload["ativos"])
            revs = ", ".join(str(x) for x in payload["revogados"])
            lines.append(
                f"theorem {thm} : BrLaw.Regras.paragrafoNumeradoIsolado "
                f"[{ativos}] [{revs}] = true := by decide +kernel"
            )
            count += 1
        elif cat in ("paragrafo_duplicado", "inciso_duplicado", "alinea_duplicada"):
            xs = ", ".join(str(x) for x in payload["sequencia"])
            dup0 = payload["duplicados"][0]
            lines.append(
                f"theorem {thm} : (BrLaw.duplicados [{xs}]).contains {dup0} = true := by decide +kernel"
            )
            count += 1
        elif cat in (
            "salto_numeracao_artigo",
            "salto_numeracao_paragrafo",
            "salto_numeracao_inciso",
            "salto_numeracao_alinea",
        ):
            xs = ", ".join(str(x) for x in payload["sequencia"])
            ant = payload["anterior"]
            post = payload["posterior"]
            lines.append(
                f"theorem {thm} : (BrLaw.saltos [{xs}]).contains ({ant}, {post}) = true := by decide +kernel"
            )
            count += 1
        elif cat == "numeral_extenso_divergente":
            lines.append(
                f"theorem {thm} : ({payload['numerico']} : Nat) ≠ "
                f"{payload['por_extenso']} := by decide +kernel"
            )
            count += 1
        elif cat == "quorum_insuficiente":
            lines.append(
                f"theorem {thm} : BrLaw.Quorum.avaliar .{payload['regra']} "
                f"(some {payload['membros']}) "
                f"(some ⟨{payload['sim']}, {payload['nao']}, {payload['abstencoes']}⟩) "
                f"= .insuficiente := by decide +kernel"
            )
            count += 1
        elif cat == "multa_faixa_invertida":
            lines.append(
                f"theorem {thm} : BrLaw.Regras.faixaOrdenada "
                f"{payload['min_value']} {payload['max_value']} = false := by decide +kernel"
            )
            count += 1
        elif cat == "multa_faixas_incompativeis":
            lines.append(
                f"theorem {thm} : BrLaw.Regras.faixasCompativeis "
                f"{payload['lo1']} {payload['hi1']} {payload['lo2']} {payload['hi2']} = false := by decide +kernel"
            )
            count += 1
        else:
            raise ValueError(f"Categoria desconhecida para geração Lean: {cat!r} (achado {item.get('id', '?')})")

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
    out_dir = repo_root / "BrLaw" / "Achados"
    out_dir.mkdir(parents=True, exist_ok=True)

    for old in out_dir.glob(f"{module_name}*.lean"):
        old.unlink()

    modules: list[str] = []
    seen_theorems: set[str] = set()
    total = 0

    if len(achados) <= shard_size:
        content, n = _render_module(module_name, achados, seen_theorems=seen_theorems)
        (out_dir / f"{module_name}.lean").write_text(content, encoding="utf-8")
        modules.append(module_name)
        total += n
    else:
        for idx in range(0, len(achados), shard_size):
            shard_mod = f"{module_name}{(idx // shard_size) + 1:03d}"
            content, n = _render_module(
                shard_mod,
                achados[idx : idx + shard_size],
                seen_theorems=seen_theorems,
            )
            (out_dir / f"{shard_mod}.lean").write_text(content, encoding="utf-8")
            modules.append(shard_mod)
            total += n

    if total != len(achados):
        raise ValueError(f"Contagem de teoremas gerados ({total}) difere dos achados ({len(achados)})")

    faixas_path = achados_path.parent / "faixas_multa.json"
    if faixas_path.exists():
        fine_audit = json.loads(faixas_path.read_text(encoding="utf-8"))
        witness_mod = f"{module_name}Faixas"
        witness_content, witness_n = _render_fine_witnesses(witness_mod, fine_audit)
        if witness_n > 0:
            (out_dir / f"{witness_mod}.lean").write_text(witness_content, encoding="utf-8")
            modules.append(witness_mod)

    root_lines = [
        "import BrLaw.Model",
        "import BrLaw.Texto",
        "import BrLaw.Historico",
        "import BrLaw.Regras",
        "import BrLaw.Quorum",
    ]
    for mod in modules:
        root_lines.append(f"import BrLaw.Achados.{mod}")
    root_lines.append("")

    root_file = repo_root / "BrLaw" / "Achados.lean"
    root_file.write_text("\n".join(root_lines), encoding="utf-8")
    return total
