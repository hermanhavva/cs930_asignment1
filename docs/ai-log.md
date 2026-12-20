# AI assistance and verification record

## Attribution

Assistant: Codex; underlying model/version is not exposed in the session.
Date: 2026-12-18. Student verification and narration remain pending. No student
checks, errors, elapsed study time or model details are invented here.

## Stage 1: exact model and fixtures

The assistant implemented Python field arithmetic, canonical bit messages,
column-major entry inversion/encoding, dependency locking and deterministic
tests. Assistant checks: 26 initial tests passed, including the paper's concrete
144-bit fixture, published product and inverted entries, determinant/reversal
identities at submitted primes, zero entries and partial bytes. Style checks
found long lines and were corrected before committing.

## Stage 2: attack and independent replay

The assistant implemented projective labels, uniform distinct half-word
sampling, budgets and a separate verifier. Tests expanded to 35, including
p=3/p=13, scalar classes, deterministic seeded output and a chosen changed-bit
negative case. The demo at p=101/seed=0 took 14 unique samples and produced
32-bit messages with digest `6263373c`; independent replay passed.

## Stage 3: experiments and provenance

The assistant implemented raw JSONL, campaign manifests, resume checks,
quantile summaries and plots. The first file-generation script omitted an
`import json`; tests passed but the pilot config was missing, so collection
failed. This was corrected before collecting the actual 60-trial pilot.
Inspection also found that revision-only resume would reject a later docs-only
commit while a dirty-state string could miss content edits. Resume now hashes
source/tests/configuration/lock contents and retains the original revision.
Both are actual assistant corrections, not student-discovered mistakes.

## Stage 4: final collection and materials

The committed runner collected 600 final trials at six primes, 100 frozen new
seeds each. All completed and independently replayed. The assistant prepared
summary/IQR figures, reproduction commands, a four-page report draft and a
recording outline. A backslash-escaping typo in the report-builder generation
caused a SyntaxError on the first build; it was corrected before producing the
PDF. All four rendered PDF pages were visually inspected for clipping and
layout. Personal review and actual video remain pending.

## Clean-checkout verification

A fresh local clone of commit `4862ba4` installed with `uv sync --locked`,
passed all 38 tests and Ruff checks, and reran the frozen 600-trial campaign.
All message pairs, complete digests, statuses, unique-sample/duplicate counts
and stored-record counts exactly matched the original campaign. Timings were
not compared for equality. These remain assistant-performed checks. Git had
treated the generated PDF as text during whitespace review; PDF/PNG artifacts
are now explicitly binary in `.gitattributes`.

## Student verification still required

1. Derive the reversal identity using S and independently check one nontrivial
   palindrome at p=101 (leading zeros must remain message bits).
2. Replay the paper fixture, checking the two distinct messages, product,
   entry inverses, column order and both endian encodings yourself.
3. Explain why equal class labels imply commuting matrices and why swapping
   distinct equal-length palindromes changes the message.

The assistant authored the implementation and tests. A provisional estimate is
100% AI-authored code/text in this repository at this stage, excluding cited
third-party references and externally sourced fixture values. This estimates
artifact authorship, not the student's understanding or total course effort.
The student must review and replace/supplement this with an honest final
contribution estimate and personally performed verification before submission.

## Follow-up test review

At the student's request, the suite expanded from 38 to 54 tests, covering
exhaustive small fields, independent replay, CLI failures, interruption/error
records, changed-code rejection, duplicate sampling and mid-search timeout.
All additions are assistant-authored. No upstream C differential check was
performed. Code comments contain technical explanations and source attribution,
without AI labels. Required authorship declarations remain in this log/report.
Changes are committed on `feature/champ-validation`; prior main history is
preserved. Original campaign records remain unchanged.
