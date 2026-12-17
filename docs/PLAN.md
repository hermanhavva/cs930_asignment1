# CHAMP collision experiment plan

Updated: 2026-12-18. Agreed direction: Task 1, experimental Profile A; CHAMP only; complete implementation by the assistant; English materials; approximately half a day. Implementation and local milestone commits were authorized on 2026-12-18. Work follows the stages below; no pushing or publication is authorized.

## Implementation status

Core implementation completed in the planned sequence on 2026-12-18. The 38
correctness/integrity tests pass; all 600 final trials produced independently
verified collisions. Raw data, certificates, figures, a four-page report draft
and video outline are present. Report/AI declarations still require personal
student review; actual narrated video is pending. No C differential check,
full-size search, optional mitigation bonus or publication has been performed.
The five local milestone commits and a verification follow-up preserve actual development history. A clean checkout reproduced all 600 certificates and deterministic counters.

## 1. Intended outcome

Implement CHAMP and the commuting-palindrome collision attack from Freeman Slaughter's *CHAMPing at the Bit*, reproduce collisions at reduced prime sizes, and explain the results with reproducible evidence.

The core submission consists of code and automated tests, a 3–4-page PDF report, an AI-use and verification record, and a 3–5-minute narrated video. Provide code as an archive or a fixed public repository commit. Keep editable report source for reproducibility. The assistant prepares implementation, analysis, report materials, and a video outline; the student records the narration and must understand the submitted work.

Prioritize the core submission. Investigate the optional mitigation bonus only after the core checks and materials are complete and time remains.

## 2. Threat model and success definition

This is an unkeyed hash collision search. The attacker knows the prime and both public generator matrices. No secret key, remote oracle, signatures, or privileged access is needed.

For one declared parameter set, return distinct equal-length messages M1 and M2 such that their complete encoded digests match. Leading zero bits and exact bit lengths are part of each message. A repeated input, repeated class label alone, or equality of truncated digests is not sufficient evidence.

Keep these evidence levels distinct:

- Our search generates collisions at reduced primes.
- We replay the paper's published 144-bit collision at its 36-bit toy prime.
- Algebraic identities are checked at the submitted CHAMP primes as well.
- We do not run this search at the submitted primes or claim a practical full-size break from reduced-parameter timings.

## 3. Primary references

Verified local copies and retrieval details are in [references/README.md](references/README.md):

- [Submitted CHAMP specification](references/champ-specification.pdf): Sections 5–6 define the algorithm, parameters, and reference listing.
- [Slaughter, ePrint 2026/2713](references/champing-at-the-bit-2026-2713.pdf): Sections 3–4 explain the attack; Section 5 supplies a concrete verification fixture.
- [Tracker finding hash-04-7](https://ngcc.dev/reports/hash-04.html#hash-04-7): connects the paper to the candidate and upstream reproducer.

The specification is pinned to a harness revision. The attack PDF was obtained from the Open Cryptology mirror because IACR returned HTTP 403; its recorded checksum identifies the retrieved bytes. Attribute third-party code or fixtures explicitly.

## 4. Algorithm and attack

Use CHAMP's implemented generator pair:

```text
A = [[-2, 1], [4, -3]]
B = [[-5, 2], [-6, 2]]
```

Start from the identity matrix. For each bit, multiply on the right by A for 0 or B for 1, reducing entries modulo p. Finalization takes the field inverse of each nonzero entry, preserves zero, and serializes entries in order (11, 21, 12, 22).

For each odd prime p:

1. Set m = ceil(log2(2(p+2))) using exact integer arithmetic.
2. Sample distinct m-bit half-words uniformly without replacement, preserving leading zeros.
3. Form P = u || reverse(u) and compute its full matrix product X directly.
4. For X = [[a,b],[c,d]], form (a-d, 2b, 2c) modulo p. Normalize by the first nonzero entry; assign a separate class to the all-zero triple (scalar matrices).
5. Store one candidate per class. On a repeated class, obtain palindromes P and Q whose matrices commute.
6. Construct M1 = P || Q and M2 = Q || P. Independently verify distinctness, equal lengths, equal original matrix products, and equal complete digests.
7. Return a replayable certificate and search counters, or an explicit exhausted-budget outcome.

The main pair has the invertible reversal form S = [[22,-14],[-14,9]], with determinant 2. Its palindrome products have at most p+2 projective/scalar classes. The selected sampling construction supports the paper's distribution-independent expected O(sqrt(p)) sample bound. The bound is not an exact prediction for every prime or seed.

### Deliberate implementation simplification

Compute the entire palindrome using 2m generator multiplications. Defer the paper's faster construction from a half-word product X using X S^-1 X^T S. Verify equality of these constructions as an algebraic test without using the optimized route in the search initially.

This changes an implementation constant, not the attack. Preserve the actual generators, class construction, exact field arithmetic, and full digest verification. Smaller primes are an experimental parameter choice, not a different attack.

## 5. Implementation structure and interfaces

Use Python 3.13, arbitrary-precision integers, and standard-library randomness. Use `uv` for environment/dependency locking, `pytest` for tests, and `matplotlib` for figures. No GPU, SageMath, floating-point matrix arithmetic, C search backend, or parallel search is needed for the core.

```text
src/champ_experiment/
  champ.py          # bit-message validation, matrices and digest encoding
  attack.py         # class labels, seeded bounded search, certificates
  verify.py         # separate straightforward certificate replay
  experiments.py    # trial runner, raw records, summaries and plots
  __main__.py       # command-line entry point
 tests/             # mathematical, encoding and search verification
 experiments/       # pilot and frozen final configurations
 results/           # selected raw records, summaries, certificates and plots
 docs/adr/          # four decision records
 docs/ai-log.md     # actual assistance and verification evidence
 report/            # editable report, PDF and video outline
```

Messages use bytes plus explicit bit length, MSB-first within each byte; unused trailing storage bits do not become message bits. Serialized certificates use hexadecimal bytes and an explicit bit count.

Keep interfaces small: compute a matrix/digest, search for a collision, replay a certificate, and run a declared trial set. Search returns data; orchestration writes files. Use plain functions and small immutable records rather than a backend/plugin framework.

Default to reference-compatible little-endian field encoding; support an explicit specification big-endian mode. Fix field width from the modulus bit length, round it up to bytes, and retain leading zero bytes. Both full-size profiles have their specified 16/32-byte field widths. Reduced-prime digests are educational encodings, not official CHAMP variants. Encoding choice must appear in every exported certificate.

Implemented commands:

```sh
uv sync --locked
uv run pytest
uv run python -m champ_experiment demo
uv run python -m champ_experiment verify results/certificates/example.json
uv run python -m champ_experiment benchmark --config experiments/final.json
uv run python -m champ_experiment plot --input results/final.jsonl
```

## 6. Validation gates

Before benchmarking:

- Validate prime and bit-message inputs; reject p=2 and malformed lengths.
- Test empty and partial-byte messages, leading zeros, identity behavior, modular arithmetic, and zero-entry finalization.
- Check det(M(w)) = 2^len(w) mod p and the concatenation identity M(uv) = M(u)M(v).
- Check the reversal identity and direct/optimized palindrome equality at toy and submitted primes.
- Exercise scalar classes, projective normalization, and matching-class commutation.
- Verify the local p=101 teaching collision and replay the paper's fixture at p=54,214,950,071, using its distinct 144-bit messages and published product.
- Independently replay newly generated collision certificates. The verifier must not accept a class label as proof.
- Reject identical-message and malformed certificates; verify rejection of a specifically checked changed-bit fixture. A one-bit mutation is a useful chosen negative control, not a universal guarantee of unequal hashes.
- Verify reference/specification encoding relation. Differential checks against pinned C libraries are desirable if setup fits the budget; report explicitly whether they were performed. Replaying the paper's concrete product and field inverses is mandatory.

Correctness tests must be deterministic and fast. Do not assert wall-clock performance in unit tests.

## 7. Experiment design

First run a short pilot with increasing prime bit sizes. Select approximately 4–6 odd primes and a final upper size that completes comfortably within the available time. Use exact primality checks appropriate for the small range; record actual prime values, not only bit sizes.

Freeze final configurations and seed lists before final collection. Run 100 separate seeded trials per selected prime. This is our design choice: the assignment's 100-random-key rule concerns key recovery and forgery, whereas this attack has no keys.

Use one local pseudorandom generator per trial. Rejection-sampling half-words with a seen set provides uniform distinct sampling; count rejected duplicates separately. Apply declared unique-sample and elapsed-time budgets. Keep complete, exhausted, and error outcomes. Record configuration changes after the pilot rather than hiding them.

### Primary records

Each trial includes prime, half-word length, seed, encoding, status, unique class evaluations, duplicate draws, peak stored class records, elapsed time, budgets, and successful certificate location. A campaign manifest records command, configuration, Python/dependency versions, OS/hardware summary, code revision, and working-tree state. No uncommitted code changes during final collection.

Store raw records as JSONL. Preserve partial output and campaign identity across interruptions; do not append a repeated trial silently. Certificates include both messages/lengths, digest, prime, encoding, and class label for inspection.

### Analysis and figures

Produce two figures from raw records:

1. Unique samples to collision versus prime size, with median and quantile spread and a clearly labeled sqrt(p) reference scale.
2. Runtime versus prime size, with trial counts and spread.

Also summarize success, exhausted-budget counts, samples/sqrt(p), and stored records. Present failed/censored trials alongside summaries; do not report success-only averages as the whole campaign. The published bound is an upper bound, not an exact uniformity model. Record any discrepancies honestly.

Defer detailed field-operation instrumentation, process-memory profiling, ordinary random-message collision search, and full-size collision downloads. A random-message CHAMP baseline would itself have a determinant restriction; a nominal full-digest birthday estimate would be misleading.

## 8. Working schedule and Git history

Approximate working budget, not a promised runtime:

| Stage | Budget | Exit condition | Planned local commit |
| --- | --- | --- | --- |
| Final scope, setup and model | 45 min | Plan/ADRs aligned; environment reproducible; hash model passes checks | `docs: finalize experiment scope and ADRs`, then `feat: implement and verify CHAMP hashing` |
| Search and independent replay | 60 min | Demo and paper fixture verify; certificates and negative tests pass | `feat: implement palindrome collision search` |
| Pilot, final runs and figures | 60 min | Frozen configuration, raw records, summaries and figures reproducible | `feat: add reproducible experiments and analysis` |
| Submission materials | 75 min | English report source/PDF, AI record, demo and video outline ready | `docs: add report and reproduction instructions` |

Create commits only after execution is authorized and each milestone's checks pass. Keep implementation with its meaningful tests. Record genuine fixes in normal follow-up commits if needed; five commits is a roadmap, not an artificial limit. Do not fabricate past dates or intermediate failures. No pushing is included. A fixed public submission link requires a later push, or use the allowed archive route instead.

## 9. Report, AI record and video

Keep the report within 3–4 pages: scheme/threat model; attack intuition and construction; experimental methodology/results; limitations and AI verification. Include sources and the required AI-use declaration, model/version information where available, concrete delegated work, personal verification, and an explained percentage estimate of AI contribution. Never invent model metadata or student verification.

Log at least two concrete AI assistance stages and actual mistakes/corrections. If basic code passes immediately, identify two nontrivial invariants or edge cases for the student to check personally. Assistant checks must remain labeled as assistant checks until the student performs their review.

Prepare a 3–5-minute recording outline: roughly one minute on CHAMP, two on the attack/demo, and the remainder on results and AI lessons. The student must make the actual narrated recording; an outline is not the video deliverable.

## 10. Optional bonus and deferred work

Time-box bonus feasibility after the core submission. Changing only A/B cannot defeat this general two-generator 2x2 attack. Increasing p raises search cost but does not remove its structural cause. Appending message length leaves equal-length collisions intact; hashing an already-colliding digest also preserves them.

Any candidate mitigation must alter the relevant construction, preserve explicitly stated functionality, and undergo fresh attack and correctness checks. A failed bounded search is not proof of collision resistance. If a defensible change does not fit the remaining time, submit the complete core result without claiming bonus success.

ADRs: [scope](adr/0001-attack-scope.md), [exact model and verification](adr/0002-exact-model-and-verification.md), [experiments](adr/0003-reproducible-experiments.md), [provenance and delivery](adr/0004-provenance-and-delivery.md).
