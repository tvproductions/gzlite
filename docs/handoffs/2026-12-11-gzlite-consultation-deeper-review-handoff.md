# GZ Lite consultation and deeper review handoff — December 11, 2026

## Resume here

Review the independent consultation alongside the verified findings and proposed
tracks. Evaluate how to enforce the newly written 1.0.0 PRD requirement and
which engineering and governance disciplines both lanes must retain. For each
proposed simplification, identify the owning record, required action and evidence
of completion. Use the existing roadmap item for acceptance reporting.

The maintainer authorized this handoff and Git sync. Track 1 remains proposed.
ADR-0014 edition 1 is a draft and requires separate, explicit approval of the
exact decision text before dependent implementation.

[Independent consultation](../evidence/2026-12-11-gzlite-independent-consultation.md) ·
[Verified findings and proposed tracks](../evidence/2026-12-11-gzlite-consultation-verification-and-proposals.md) ·
[Existing roadmap item](../../ROADMAP.md#make-adoption-acceptance-independently-inspectable) ·
[Major-release policy](../versioning.md#plan-releases-from-their-governing-work)

At the save point, local and remote `main` were aligned at `97ef70d` before
this documentation change. Version 0.21.0 remains published. Look up hosted CI
using the commit that contains this handoff.

## Verbatim review strategy

Saved the prior review, Track 1 proposal, and ADR-0014 draft [verbatim at this checkpoint](https://github.com/tvproductions/gzlite/blob/30427c5581e51d98cb6811907b911dd8a189d034/docs/evidence/2026-12-11-gzlite-consultation-verification-and-proposals.md). I verified the file byte-for-byte against the conversation. It’s a local save. The handoff and Git sync are still pending.

I agree that **1.0.0 needs a hard PRD gate**. The written policy already requires a new PRD for every major, including `1.0.0`. The gap is enforcement: today `gzlite release check` can pass without one, and the roadmap already identifies PRD validation as unfinished. I’d use that existing roadmap item to require a version-specific PRD linked from the release scope, with product outcomes, boundaries, compatibility commitments, and measurable acceptance criteria. The release check can verify the reference and its fit to the candidate version. The maintainer’s review establishes whether the PRD is substantive. [Versioning policy at this checkpoint](https://github.com/tvproductions/gzlite/blob/97ef70d91bcf440c0a11b04c1a2687b3a2b109ff/docs/versioning.md#L277) · [Roadmap at this checkpoint](https://github.com/tvproductions/gzlite/blob/97ef70d91bcf440c0a11b04c1a2687b3a2b109ff/ROADMAP.md#L985)

For the GZ Kit boundary, I’d make **lite lighter in how it carries out the disciplines**. A project still needs an explicit outcome and acceptance criteria, sequenced work, approval for consequential design choices, a verifiable continuation, and evidence tied to the release candidate. A short Markdown record can meet each need when it identifies the authority, the next action, and what proves completion. Structured records earn their place where validation, recovery, or transfer requires them. The deeper review should test each proposed simplification against those outcomes, including whether a fresh session can recover the next authorized action and whether a release stops when required evidence is missing.

I’d preserve the consultation and the verbatim response as review evidence, then record each settled decision once in its owning document. The roadmap carries selected work, the PRD governs `1.0.0`, and ADR-0014 stays a proposal until its exact edition is approved. The eventual handoff can link those records and name the next authorized action. That preserves the reasoning without letting either analyst’s recommendation become policy by repetition.
