"""Repository-wide invariants for Lean proof trustworthiness, stdlib-only rules, umbrellas, and UI/docs."""

from __future__ import annotations

import json
import re
import tomllib
import unittest
from pathlib import Path

from scripts.gen_lean import _EVIDENCE_FAMILY, _RULE_ONLY_FAMILY

REPO_ROOT = Path(__file__).resolve().parent.parent
BRLAW_DIR = REPO_ROOT / "BrLaw"
SITE_DIR = REPO_ROOT / "scripts" / "site"

_FORBIDDEN_LEAN_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("sorry", re.compile(r"\bsorry\b")),
    ("axiom", re.compile(r"\baxiom\b")),
    ("admit", re.compile(r"\badmit\b")),
    ("native_decide", re.compile(r"\bnative_decide\b")),
    ("@[implemented_by]", re.compile(r"@\[[^\]]*\bimplemented_by\b")),
    ("@[extern]", re.compile(r"@\[[^\]]*\bextern\b")),
)

_BANNED_ARROW_GLYPHS = "↗→←↖↘↙⇒⇐➜➔➝➞➡"
_BANNED_ARROW_RE = re.compile(f"[{re.escape(_BANNED_ARROW_GLYPHS)}]")
_DECL_MODIFIERS = (
    r"(?:(?:private|protected|noncomputable|partial|unsafe|local|scoped)\s+)*"
)
_THEOREM_START_RE = re.compile(
    rf"^{_DECL_MODIFIERS}theorem\s+([A-Za-z_][A-Za-z0-9_']*)\b"
)
_TOPLEVEL_DECL_RE = re.compile(
    rf"^{_DECL_MODIFIERS}"
    r"(?:theorem|lemma|def|abbrev|structure|inductive|class|instance|axiom|example|namespace|end|section|import|open|variable|set_option)\b"
)
_IMPORT_RE = re.compile(r"^\s*import\s+([A-Za-z0-9_.]+)\b", re.MULTILINE)
_FENCED_CODE_RE = re.compile(r"```.*?```", re.DOTALL)
_INLINE_BRLAW_CODE_RE = re.compile(r"`BrLaw[./][^`]*`")
_MD_LINK_RE = re.compile(r"\[([^\]]+)\]\(([^)]+)\)")


def _strip_lean_comments_and_strings(source: str) -> str:
    """Replace Lean comments, string literals, and char literals with spaces while keeping newlines.

    Code expressions inside interpolated strings (e.g. `s!"{...}"`) remain visible.
    """
    out: list[str] = []
    i = 0
    n = len(source)
    block_depth = 0
    in_line_comment = False
    in_string = False
    in_interp_string = False
    interp_brace_stack: list[int] = []

    while i < n:
        ch = source[i]
        nxt = source[i + 1] if i + 1 < n else ""

        if in_line_comment:
            if ch == "\n":
                in_line_comment = False
                out.append("\n")
            else:
                out.append(" ")
            i += 1
            continue

        if block_depth > 0:
            if ch == "/" and nxt == "-":
                block_depth += 1
                out.append("  ")
                i += 2
            elif ch == "-" and nxt == "/":
                block_depth -= 1
                out.append("  ")
                i += 2
            elif ch == "\n":
                out.append("\n")
                i += 1
            else:
                out.append(" ")
                i += 1
            continue

        if in_string:
            if ch == "\\" and i + 1 < n:
                out.append("  " if nxt != "\n" else " \n")
                i += 2
            elif in_interp_string and ch == "{":
                in_string = False
                in_interp_string = False
                interp_brace_stack.append(1)
                out.append(" ")
                i += 1
            elif ch == '"':
                in_string = False
                in_interp_string = False
                out.append(" ")
                i += 1
            elif ch == "\n":
                out.append("\n")
                i += 1
            else:
                out.append(" ")
                i += 1
            continue

        if ch == "-" and nxt == "-":
            in_line_comment = True
            out.append("  ")
            i += 2
            continue

        if ch == "/" and nxt == "-":
            block_depth = 1
            out.append("  ")
            i += 2
            continue

        if ch == "!" and nxt == '"':
            in_string = True
            in_interp_string = True
            out.append("  ")
            i += 2
            continue

        if ch == '"':
            in_string = True
            in_interp_string = False
            out.append(" ")
            i += 1
            continue

        if interp_brace_stack:
            if ch == "{":
                interp_brace_stack[-1] += 1
                out.append(ch)
                i += 1
                continue
            if ch == "}":
                interp_brace_stack[-1] -= 1
                if interp_brace_stack[-1] == 0:
                    interp_brace_stack.pop()
                    in_string = True
                    in_interp_string = True
                    out.append(" ")
                else:
                    out.append(ch)
                i += 1
                continue

        if ch == "'":
            prev = source[i - 1] if i > 0 else ""
            if not (prev.isalnum() or prev in "_'"):
                if nxt == "\\" and i + 3 < n and source[i + 3] == "'":
                    out.append("    ")
                    i += 4
                    continue
                if nxt not in ("", "\n", "'") and i + 2 < n and source[i + 2] == "'":
                    out.append("   ")
                    i += 3
                    continue

        out.append(ch)
        i += 1

    return "".join(out)


def _find_forbidden_lean_tokens(source: str) -> list[tuple[int, str]]:
    stripped = _strip_lean_comments_and_strings(source)
    hits: list[tuple[int, str]] = []
    for label, pattern in _FORBIDDEN_LEAN_PATTERNS:
        for match in pattern.finditer(stripped):
            lineno = stripped.count("\n", 0, match.start()) + 1
            hits.append((lineno, label))
    hits.sort()
    return hits


def _split_theorem_proof(block: str) -> str:
    """Return the proof body after the first top-level `:=` (outside `()`, `{}`, `[]`)."""
    depth = 0
    i = 0
    n = len(block)
    while i < n:
        ch = block[i]
        if ch in "({[":
            depth += 1
        elif ch in ")}]" and depth > 0:
            depth -= 1
        elif depth == 0 and ch == ":" and i + 1 < n and block[i + 1] == "=":
            return block[i + 2 :].strip()
        i += 1
    return ""


def _extract_theorems(source: str) -> list[tuple[int, str, str]]:
    """Return (lineno, name, proof_body) for each top-level theorem in a Lean file."""
    stripped = _strip_lean_comments_and_strings(source)
    lines = stripped.splitlines()
    theorems: list[tuple[int, str, str]] = []
    i = 0
    while i < len(lines):
        m = _THEOREM_START_RE.match(lines[i])
        if not m:
            i += 1
            continue
        start_lineno = i + 1
        name = m.group(1)
        block_lines = [lines[i]]
        i += 1
        while i < len(lines) and not _TOPLEVEL_DECL_RE.match(lines[i]):
            block_lines.append(lines[i])
            i += 1
        block = "\n".join(block_lines)
        theorems.append((start_lineno, name, _split_theorem_proof(block)))
    return theorems


def _is_valid_achados_proof(proof_body: str) -> bool:
    """Check that a generated theorem in BrLaw/Achados proves by `decide +kernel`."""
    normalized = " ".join(proof_body.split())
    if normalized == "by decide +kernel":
        return True
    if (
        normalized.startswith("BrLaw.Evidencia.escanearParte_sem_quebra ")
        and "(by decide +kernel)" in normalized
    ):
        return True
    if (
        normalized.startswith("by have hScan := ")
        and "exact BrLaw.Evidencia." in normalized
        and normalized.endswith("(by decide +kernel)")
    ):
        return True
    return False


def _readme_has_brlaw_branding(text: str) -> list[str]:
    without_fences = _FENCED_CODE_RE.sub("", text)
    without_code_refs = _INLINE_BRLAW_CODE_RE.sub("", without_fences)
    return re.findall(r"\bBrLaw\b", without_code_refs, flags=re.IGNORECASE)


def _markdown_link_arrow_hits(text: str) -> list[str]:
    hits: list[str] = []
    for label, target in _MD_LINK_RE.findall(text):
        if _BANNED_ARROW_RE.search(label):
            hits.append(f"[{label}]({target})")
    return hits


class TestLeanTrustworthinessInvariants(unittest.TestCase):
    def test_no_forbidden_tokens_across_brlaw(self) -> None:
        lean_files = [REPO_ROOT / "BrLaw.lean", *sorted(BRLAW_DIR.rglob("*.lean"))]
        self.assertGreater(len(lean_files), 1)
        violations: list[str] = []
        for lean_file in lean_files:
            content = lean_file.read_text(encoding="utf-8")
            for lineno, token in _find_forbidden_lean_tokens(content):
                rel = lean_file.relative_to(REPO_ROOT)
                violations.append(f"{rel}:{lineno}: forbidden token {token}")
        self.assertEqual(violations, [], "\n".join(violations))

    def test_stripper_ignores_comments_and_strings_and_catches_code(self) -> None:
        safe_lean = """
        -- sorry axiom admit native_decide @[implemented_by foo] @[extern "bar"]
        /-!
        Nested /- sorry axiom -/ block comment with admit and native_decide
        @[extern "baz"] @[implemented_by qux]
        -/
        def docStr : String := "sorry axiom admit native_decide @[extern] @[implemented_by]"
        def escapedInterp : String := s!"literal \\{admit} and sorry"
        def nestedStrInterp : String := s!"val={let s := "sorry"; s}"
        def primeId' : Nat := 1
        def quoteChar : Char := '\\''
        """
        self.assertEqual(_find_forbidden_lean_tokens(safe_lean), [])

        for token, snippet in (
            ("sorry", "theorem t : True := by sorry"),
            ("axiom", "axiom fake : False"),
            ("admit", "theorem t : True := by admit"),
            ("admit", 'def msg : String := s!"{(show Nat from by admit)}"'),
            (
                "admit",
                'def msg2 : String := s!"prefix {(let _ := { a := "sorry" }; by admit)} suffix"',
            ),
            ("native_decide", "theorem t : 1 = 1 := by native_decide"),
            ("@[implemented_by]", "@[implemented_by fastImpl] def f : Nat := 0"),
            ("@[extern]", '@[extern "c_fn"] opaque g : Nat -> Nat'),
            ("@[extern]", '@[\n  extern "c_fn"\n] opaque h : Nat -> Nat'),
        ):
            hits = _find_forbidden_lean_tokens(snippet)
            self.assertEqual(
                [label for _, label in hits],
                [token],
                f"Expected to catch {token} in {snippet!r}",
            )

    def test_all_achados_theorems_prove_by_decide_kernel(self) -> None:
        shard_files = sorted((BRLAW_DIR / "Achados").glob("*.lean"))
        self.assertGreater(len(shard_files), 0)
        theorem_count = 0
        violations: list[str] = []
        for shard in shard_files:
            content = shard.read_text(encoding="utf-8")
            for lineno, name, proof in _extract_theorems(content):
                theorem_count += 1
                if not _is_valid_achados_proof(proof):
                    rel = shard.relative_to(REPO_ROOT)
                    violations.append(f"{rel}:{lineno}: theorem {name} proof={proof!r}")
        self.assertGreater(theorem_count, 0)
        self.assertEqual(violations, [], "\n".join(violations[:20]))

    def test_achados_proof_checker_rejects_non_kernel_proofs(self) -> None:
        valid_src = """
theorem ok_direct : 1 = 1 := by decide +kernel
theorem ok_struct : P { a := 1, b := false } := by decide +kernel
private theorem ok_part : True :=
  BrLaw.Evidencia.escanearParte_sem_quebra (by decide +kernel) rfl (by decide)
theorem ok_chunked : True := by
  have hScan := chain
  exact BrLaw.Evidencia.duplicadoExtraidoConfere_of_partes hScan (by decide +kernel)
"""
        extracted = _extract_theorems(valid_src)
        self.assertEqual(len(extracted), 4)
        for _, name, proof in extracted:
            self.assertTrue(_is_valid_achados_proof(proof), f"{name} should pass")

        for bad_proof in (
            "by decide",
            "by omega",
            "by simp",
            "by native_decide",
            "by sorry",
            "rfl",
            "",
        ):
            self.assertFalse(
                _is_valid_achados_proof(bad_proof),
                f"{bad_proof!r} must be rejected",
            )

        protected_shard = """
namespace BrLaw.Achados.Mcr
theorem conforming : 1 = 1 := by decide +kernel
protected theorem unchecked : True := by trivial
end BrLaw.Achados.Mcr
"""
        protected_extracted = _extract_theorems(protected_shard)
        self.assertEqual(
            [name for _, name, _ in protected_extracted], ["conforming", "unchecked"]
        )
        self.assertTrue(_is_valid_achados_proof(protected_extracted[0][2]))
        self.assertFalse(_is_valid_achados_proof(protected_extracted[1][2]))


class TestLeanStdlibAndUmbrellaInvariants(unittest.TestCase):
    def test_lake_manifest_has_no_external_packages(self) -> None:
        manifest = json.loads(
            (REPO_ROOT / "lake-manifest.json").read_text(encoding="utf-8")
        )
        self.assertEqual(manifest.get("packages"), [])

    def test_lakefile_has_no_external_requires(self) -> None:
        lakefile = tomllib.loads(
            (REPO_ROOT / "lakefile.toml").read_text(encoding="utf-8")
        )
        self.assertNotIn("require", lakefile)

    def _assert_umbrella_imports_all_children(
        self, umbrella_rel: str, subdir_rel: str, prefix: str
    ) -> None:
        umbrella_text = _strip_lean_comments_and_strings(
            (REPO_ROOT / umbrella_rel).read_text(encoding="utf-8")
        )
        imported = set(_IMPORT_RE.findall(umbrella_text))
        expected = {
            f"{prefix}.{child.stem}"
            for child in sorted((REPO_ROOT / subdir_rel).glob("*.lean"))
        }
        self.assertGreater(len(expected), 0)
        missing = sorted(expected - imported)
        self.assertEqual(
            missing,
            [],
            f"{umbrella_rel} is missing imports: {', '.join(missing)}",
        )

    def test_regras_umbrella_imports_all_families(self) -> None:
        self._assert_umbrella_imports_all_children(
            "BrLaw/Regras.lean", "BrLaw/Regras", "BrLaw.Regras"
        )

    def test_evidencia_umbrella_imports_all_families(self) -> None:
        self._assert_umbrella_imports_all_children(
            "BrLaw/Evidencia.lean", "BrLaw/Evidencia", "BrLaw.Evidencia"
        )

    def test_achados_umbrella_imports_all_shards(self) -> None:
        self._assert_umbrella_imports_all_children(
            "BrLaw/Achados.lean", "BrLaw/Achados", "BrLaw.Achados"
        )

    def test_gen_lean_family_mappings_exist(self) -> None:
        evidencia_families = {p.stem for p in (BRLAW_DIR / "Evidencia").glob("*.lean")}
        regras_families = {p.stem for p in (BRLAW_DIR / "Regras").glob("*.lean")}
        for cat, family in _EVIDENCE_FAMILY.items():
            self.assertIn(
                family,
                evidencia_families,
                f"_EVIDENCE_FAMILY[{cat!r}] references missing BrLaw/Evidencia/{family}.lean",
            )
        for cat, family in _RULE_ONLY_FAMILY.items():
            self.assertIn(
                family,
                regras_families,
                f"_RULE_ONLY_FAMILY[{cat!r}] references missing BrLaw/Regras/{family}.lean",
            )

    def test_gen_lean_preserves_legacy_decoder_reexports(self) -> None:
        import scripts.analyze as analyze_mod
        import scripts.gen_lean as gen_lean_mod

        for name in (
            "decode_citation_strict",
            "decode_catalog_date_field_strict",
            "decode_repeal_clause_strict",
            "decode_device_citation_strict",
            "decode_delegation_clause_strict",
            "decode_sm_multiplier_bps_strict",
            "verify_duplicado_recorte_strict",
            "verify_salto_recorte_strict",
            "violates_lrf_art21",
        ):
            self.assertTrue(
                hasattr(gen_lean_mod, name),
                f"scripts.gen_lean missing re-export {name}",
            )
            self.assertIs(getattr(gen_lean_mod, name), getattr(analyze_mod, name))


class TestDocsAndUiInvariants(unittest.TestCase):
    def test_readme_has_no_brlaw_product_branding(self) -> None:
        readme = (REPO_ROOT / "README.md").read_text(encoding="utf-8")
        self.assertEqual(_readme_has_brlaw_branding(readme), [])

    def test_site_templates_have_no_brlaw_branding(self) -> None:
        site_files = sorted(p for p in SITE_DIR.rglob("*") if p.is_file())
        self.assertGreater(len(site_files), 0)
        violations: list[str] = []
        for path in site_files:
            text = path.read_text(encoding="utf-8")
            if re.search(r"brlaw", text, flags=re.IGNORECASE):
                violations.append(str(path.relative_to(REPO_ROOT)))
        self.assertEqual(violations, [], f"Found BrLaw branding in: {violations}")

    def test_site_templates_and_readme_links_have_no_arrow_glyphs(self) -> None:
        site_files = sorted(p for p in SITE_DIR.rglob("*") if p.is_file())
        self.assertGreater(len(site_files), 0)
        violations: list[str] = []
        for path in site_files:
            text = path.read_text(encoding="utf-8")
            for lineno, line in enumerate(text.splitlines(), start=1):
                match = _BANNED_ARROW_RE.search(line)
                if match:
                    rel = path.relative_to(REPO_ROOT)
                    violations.append(
                        f"{rel}:{lineno}: banned arrow glyph {match.group(0)!r}"
                    )
        readme = (REPO_ROOT / "README.md").read_text(encoding="utf-8")
        for link in _markdown_link_arrow_hits(readme):
            violations.append(f"README.md: banned arrow glyph in link {link}")
        self.assertEqual(violations, [], "\n".join(violations))

    def test_branding_and_arrow_helpers_catch_violations(self) -> None:
        self.assertEqual(
            _readme_has_brlaw_branding("See `BrLaw/Quorum.lean` and `BrLaw.Regras`."),
            [],
        )
        self.assertEqual(_readme_has_brlaw_branding("# BrLaw Dashboard"), ["BrLaw"])
        self.assertEqual(_markdown_link_arrow_hits("[SAPL](https://example.com)"), [])
        self.assertEqual(
            _markdown_link_arrow_hits("[SAPL ↗](https://example.com)"),
            ["[SAPL ↗](https://example.com)"],
        )


if __name__ == "__main__":
    unittest.main()
