# Cognitive engine consumer boundary

The publisher uses `gz-mindload` 0.1.1 in its standard Python hygiene group.
The engine passed independent qualification on managed CPython 3.14.11.
The publisher corpus exceeded ceiling 15, so strict cognitive acceptance
remains conditional. [Integration evidence](../evidence/2026-12-14-gz-mindload-qualification.md)

## Starter-wide qualification deferral

Effective November 14, 2026, the maintainer explicitly directed: “Make cognitive
qualification a starter-wide documented deferral until the shared engine is
delivered. Keep the ceiling and eventual qualification requirement, and don’t
claim strict conformance.” This is an agent transcription of the maintainer's
instruction in the design-review continuation of the
[current handoff](../handoffs/2026-11-14-opinionated-cli-design-discussion.md).
It supersedes the earlier release-specific limitation for current starter policy.

For the starter and both adopter lanes, apply the deferral per runtime and
source scope. Preserve any measured failure, including the publisher result
above. Where shared-engine qualification and measurement remain unavailable,
record **DEFERRED / measurement UNKNOWN**, citing this policy and the
reviewed starter source. Missing delivery of the qualified engine alone MUST NOT
block adoption or release progression; report any resulting acceptance as
conditional and never claim strict cognitive or full strict conformance.
No separate adopter waiver is required for this shared dependency gap. Existing
adopters reconcile this change explicitly through their own authority; this
source edit does not migrate them or override a stricter product-specific gate.

Retain cognitive ceiling **15**, the eventual independent qualification and
corpus-measurement requirements, existing failed evidence and shrinking legacy
baselines. Do not report an unavailable measurement as zero, PASS or not
applicable. Do not substitute Complexipy or a private scorer, waive a known
violation, or defer any other required check through this policy. Explicit
analyzer invocations retain their fail-closed error behavior.

The starter maintainer owns the deferral. Revisit it at release preparation and
when a shared candidate is delivered. Delivery triggers selection and
qualification work; it does not itself establish conformance. End the deferral
for a consumer only after the completion evidence below exists for its actual
runtime, source scope and installed candidate.

The maintainer selected a separately maintained extraction from gzkit with a
**Python API plus CLI**. `gz-mindload` provides both and is independently
released on PyPI. GZ Lite owns its source scope, acceptance evidence and ceiling.
MCP and plugin integration remain deferred.
[Engine release](https://github.com/tvproductions/gz-mindload/releases/tag/v0.1.1)

## Historical source observation

The October 26 upstream inspection recorded the scorer at gzkit commit
`05f6e3db2fa7fd0ffb6795b86263e90a33d056e7` still has blob
`bfff5db7014f6000eb35a870f852f9a6c81da50a`, identical to the previously reviewed
source with incomplete loop/match discovery. A repository search did not locate
a separately released engine. This is an observation, not proof that no future
package will exist. Do not depend on the entire gzkit application to obtain it.

## Prepared consumer contract

The provisional fixture contract `gzkit-cognitive-v1` records the selected metric
already described in the [assessment](../evidence/2026-10-24-gzkit-cognitive-extraction.md).
It is a consumer fixture identity, not an upstream package or release name.
Reconcile the actual incoming API and immutable version before selecting it.

- A scoring function accepts source text and a filename, returning located
  records with `name`, `line` and `score`. It never executes application code.
- Scored units are functions with no enclosing function, including methods and
  definitions under any module/class statement container. Names retain class
  qualification; duplicate names at different lines remain separate units.
- Nested functions, lambdas and local classes fold into the enclosing unit.
  They are not separate denominator entries. This population differs from
  complexipy/Lizard and must not be silently compared as an identical metric.
- Established structural, hybrid, boolean-sequence, comprehension-filter,
  guard, default/decorator and recursion increments are retained in fixtures.
  This starter supplies no implementation of those scoring rules.
- Compiler-invalid Python must raise SyntaxError rather than report no functions.
  Locations/scores must be actual nonnegative integers (locations start at one),
  not bools, floats or string coercions. Missing/duplicated units fail discovery.

The 42 source fixtures include tuple and keyword conditionals, module loops,
loop-else, match, methods under class match, nested definitions/classes,
duplicates, async constructs, elif versus else-if, signatures, recursion,
comprehension guards, Python 3.14 template/generic syntax, valid function-free
modules, 15/16 boundaries and invalid source/context. Expected counts are stated
independently; no candidate engine generates its own expected scores. Small
adapted upstream metric examples retain MIT attribution in NOTICE.

The fixture suite is scoped to CPython 3.14. It establishes neither Python 3.12
nor embedded X-Plane compatibility. Those need applicable grammar fixtures and
actual runtime/host evidence before an upstream selection is adopted there.

## Run the publisher's on-demand checks

Run on the standard managed CPython pin. Both commands select the scorer from
the locked hygiene group and record its installed provenance.

```powershell
uv run --locked --group hygiene python -m tools.engineering.cognitive_qualification --engine gz_mindload:score_cognitive --output QUALIFICATION_JSON
uv run --locked --group hygiene python -m tools.engineering.cognitive_check --engine gz_mindload:score_cognitive --root . --paths src tests tools --output CORPUS_JSON
```

The CLI requires installed distribution/version metadata and records the actual
engine source hash. It rejects an unversioned fixture adapter. The source gate
repeats qualification before measurement and independently inventories function
identities with CPython AST traversal across all statement fields. It reads
original source with tokenize.open, reuses the existing confined/symlink-safe
scope selection, and preserves file hashes and source lines. It does not rewrite
syntax, use a fallback scorer, or import application modules.

The consumer owns ceiling 15: a measured 15 passes and 16 fails. Exit 0 means a
complete qualified measurement passes; 1 means ceiling violations (or failed
standalone engine qualification); 2 means missing engine/provenance, rejected
qualification in the corpus gate, source/discovery/scope/output errors. Partial
measurements cannot pass. Valid modules with no scored units have a null maximum;
missing/empty source scopes fail. No synthetic zeros or baseline waivers.

The consumer regressions use fixture-answer adapters to exercise comparison,
discovery and failure handling. Use the independent qualification command for
the installed scorer and retain the exact corpus result separately.

## Completion still required

Use the [publisher baseline](../evidence/2026-12-14-gz-mindload-qualification.md)
to review and reduce existing violations without raising the threshold. Retain
the actual failed result alongside any legacy baseline and compare identities
and scores on the same metric and source scope. End the acceptance deferral
for a consumer after its required checks pass.

Keep deeper analysis outside the four routine hooks and routine CI. Adopters
qualify their own installed version, runtime and corpus. The package's Python
3.14 support leaves the standalone 3.12 and embedded XPPython3 lanes deferred.
