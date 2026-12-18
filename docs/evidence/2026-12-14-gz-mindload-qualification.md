# gz-mindload publisher qualification — December 14, 2026

The standard GZ Lite hygiene group selects `gz-mindload` 0.1.1 from PyPI.
The package is MIT-licensed and its annotated release tag resolves to
`911889b7d4be8e098dc2c159bcf3968782656b71`. The repository identifies its
scorer as an extraction from gzkit at `a06a4f36a8e3fc538d8f20b61df91b9bf42d1ee7`.
The package supports CPython `>=3.14,<3.15` and brings Pydantic through its
own dependency declaration. The publisher's application dependency list stays
empty. Standalone 3.12 and embedded XPPython3 retain separate qualification.
[Issue #1](https://github.com/tvproductions/gzlite/issues/1) ·
[Tagged package](https://github.com/tvproductions/gz-mindload/tree/911889b7d4be8e098dc2c159bcf3968782656b71) ·
[PyPI](https://pypi.org/project/gz-mindload/0.1.1/)

## Qualification and measured baseline

Both runs used uv 0.13.15 and managed CPython 3.14.11 on macOS ARM64. The
scorer was loaded from the locked distribution. The receipts retain the
installed engine source and fixture digests. The corpus also records each input
file's hash and each measured name, line and score. The source scope is
`src`, `tests`, and `tools` at publisher revision `d5102859b115e911fec745c5e7037f43648ad104`.
Use the [consumer commands](../engineering/cognitive-integration.md#run-the-publishers-on-demand-checks)
to reproduce the runs.

- **Engine qualification passed.** All 42 independent cases passed, including
  keyword conditionals, functions under module loops and match, nested
  definitions, invalid source, and the 15/16 boundary.
  [Qualification JSON](2026-12-14-gz-mindload-fixtures.json)
- **The publisher corpus failed ceiling 15.** The independent inventory
  matched the scorer's 1,362 function identities, with zero measurement
  errors. The maximum was 34 and 55 functions exceeded the ceiling. Of those,
  41 were in `src`, four in `tests`, and ten in `tools`.
  [Corpus JSON](2026-12-14-gz-mindload-corpus.json)

The historical gzkit extraction assessment reported 102 functions at a
maximum of 13 in the October starter snapshot. Its holdouts exposed missing
module-loop and match identities. The locked engine passes those controls.
Source growth and different revisions make the aggregate scores unsuitable
for a before/after trend. Complexipy's historical scores also use a different
unit population. Use the new exact per-function report for future comparisons.
[Historical comparison](2026-10-24-gzkit-cognitive-extraction.md#executed-feasibility-and-qualification-checks) ·
[Counting contract](../engineering/cognitive-integration.md#prepared-consumer-contract)

The explicit analyzer regression suite passed all 43 tests. The issue's
standard lock resolved 80 registry packages across all groups and the
verification extra. The hashed export's OSV audit reported zero known
advisories and zero skips.

The maintainer owns this initial measured backlog of violations. At release
preflight and after affected refactors, compare the same scope with this
baseline. Keep new or increased violations visible and reduce existing ones
through bounded work. The failed measurement retains conditional acceptance
at the existing ceiling. Adopters need their own installed provenance and
measurement. [Remediation scope](https://github.com/tvproductions/gzlite/blob/v0.27.0/ROADMAP.md#reduce-measured-cognitive-complexity)
