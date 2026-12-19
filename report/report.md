# Short collision searches against CHAMP

Task 1, experimental Profile A | Herman Havva



## 1. Objective and threat model

We implement CHAMP and reproduce Freeman Slaughter's commuting-palindrome attack [2]. The attacker knows two public generators and the field prime. The goal is to produce distinct equal-length messages whose complete digests match. No secret, oracle, or signatures are involved. Our original searches use reduced primes; they do not establish a practical search at the submitted parameters.

## 2. Hash model

The submitted specification [1, Sections 5-6] starts from the identity and right-multiplies by A for each zero bit and B for each one bit, over the field F_p:

```text
A = [[-2, 1], [4, -3]]    B = [[-5, 2], [-6, 2]]
M(b1 ... bn) = G(b1) ... G(bn) mod p
```

Each generator has determinant 2. Finalization replaces nonzero entries by field inverses, preserves zero, and serializes entries in column order (11,21,12,22). Submitted primes are 2^128-15449 and 2^256-36113; their full digests contain 64 and 128 bytes. Our reduced-prime encoding fixes each entry's width to ceil(bit_length(p)/8) bytes. It is educational, not an official variant.

The implementation supports explicit little-endian reference-style and big-endian specification-style field encoding. Default experiments use little-endian. Swapping field byte order preserves a collision, but individual output bytes differ. No C-reference differential check was performed; reference-style encoding should not be read as independently established C implementation conformance.

## 3. Implementation and correctness

Python 3.13 integers avoid floating-point field errors. Immutable bit messages retain leading zeros and explicit lengths; storage must have zero unused trailing bits. Modules separate hashing, search, independent replay, campaign I/O and command handling. Plain functions and immutable records provide small interfaces without speculative abstractions.

The 38 deterministic tests cover determinant and concatenation identities, reversal, direct/optimized palindrome equivalence, scalar classes, p=3 and p=13, malformed messages/certificates, budgets and campaign resume. The published fixture at p=54,214,950,071 reproduces its two distinct 144-bit messages, product matrix and inverted entries. Algebraic checks also use both submitted primes; collision searches do not.

<!-- pagebreak -->

## 4. Why the attack works

The symmetric reversal form S=[[22,-14],[-14,9]] has determinant 2, so it is invertible at every odd prime. The map rho(X)=S^-1 X^T S reverses products and fixes both generators. Consequently a palindrome P=u reverse(u) has a matrix X satisfying SX=X^T S [2, Sections 3-4].

For X=[[a,b],[c,d]], use the traceless triple (a-d,2b,2c) modulo p, normalized by its first nonzero coordinate. Give a scalar matrix the all-zero label. Equal nonzero labels mean proportional traceless parts, so their matrices commute; two scalar matrices commute too. Palindrome products lie in a subspace whose traceless part has dimension two, giving at most p+2 projective/scalar labels.

Sample distinct uniform m-bit half-words with m=ceil(log2(2(p+2))). Store one palindrome per label. A repeated label supplies different equal-length palindromes P,Q with M(P)M(Q)=M(Q)M(P). Thus PQ and QP are distinct equal-length messages with equal products and complete digests. Equal-length distinct P and Q cannot have PQ=QP: their first palindrome-sized blocks differ.

The selected half-word length supports the distribution-independent expected O(sqrt(p)) sample bound [2, Proposition 3]. The direct implementation uses 2m generator products per candidate: O(sqrt(p) log(p)) field operations in expectation, with O(sqrt(p)) stored records. The duplicate set adds storage of the same expected order. We defer optimized half-product evaluation; its equality to the direct route is tested.

Every candidate collision is replayed using a separate straightforward product loop and Fermat field inversion. Replay compares both original products and complete serialized digests. Labels are explanatory metadata, never proof accepted by the verifier.

![Unique samples: median and interquartile range, all trial outcomes reported.](../results/final-analysis/samples.png)

<!-- pagebreak -->

## 5. Experimental method and results

A pilot used ten seeds at each of six primes; all 60 trials succeeded. The largest-prime median time was 0.159 seconds, comfortably within the five-second trial budget. We then froze the same six primes and 100 new seeds (1000-1099) per prime, before final collection. Budgets were 100,000 unique samples and five seconds, checked between draws. Runtime includes independent verification but excludes certificate/file writes and plotting.

All 600 final trials succeeded: no exhausted or error outcomes. Each certificate was independently replayed when created. The table gives exact primes with approximate base-2 sizes; both plots use those base-2 sizes on the horizontal axis and show interquartile ranges. The summary file also retains success-only quantiles and exhausted/error counts so censored trials would remain visible. The 100-trial design is our choice; this unkeyed collision experiment has no random keys.

| Prime p (approx. power of 2) | Median samples | Median time (ms) | Samples / sqrt(p) |
| --- | --- | --- | --- |
| 101 (~2^6.66) | 13.5 | 0.180 | 1.343 |
| 1,009 (~2^9.98) | 39.0 | 0.651 | 1.228 |
| 10,007 (~2^13.29) | 113.5 | 1.984 | 1.135 |
| 100,003 (~2^16.61) | 389.0 | 7.422 | 1.230 |
| 1,000,003 (~2^19.93) | 1,095.5 | 23.518 | 1.095 |
| 10,000,019 (~2^23.25) | 3,754.5 | 94.884 | 1.187 |


![Runtime: median and interquartile range, annotations show successes / trials.](../results/final-analysis/runtime.png)

Collection used committed code at 9df9cc3dd9b7751e92c257b47b447beb85c55a04, Python 3.13.7, macOS 15.8.3 arm64, and 12 logical CPUs; the search itself is sequential. The manifest records dependencies, configuration/content hashes, command and clean code/tree state. Raw JSONL and 600 certificates are retained. Seeds reproduce messages and counters; wall-clock times vary.

Observed median samples/sqrt(p) range from 1.095 to 1.343 across these primes. This is consistent with square-root sample growth over the tested range; it does not prove the asymptotic result, an exact distribution or a full-size running time. The plotted sqrt(p) line is a reference scale, not a fitted prediction or a proven constant.

<!-- pagebreak -->

## 6. Reproduction and limits

From a Git checkout, use the locked Python environment:

```sh
uv sync --locked
uv run pytest
uv run python -m champ_experiment demo
uv run python -m champ_experiment verify results/certificates/example.json
uv run python -m champ_experiment benchmark --config experiments/final.json --output results/reproduction.jsonl
uv run python -m champ_experiment plot --input results/reproduction.jsonl
```

Use a fresh output for new timing measurements. The runner rejects changed source/configuration or duplicate trials when resuming, records budget/error outcomes, and preserves partial output. Only one process may write a campaign. This is a reproducible research tool, not a hardened parser for hostile inputs. Prime validation supports deterministic 64-bit Miller-Rabin and explicitly accepts the two submitted primes; arbitrary larger parameters are rejected.

The experiment omits a random-message baseline, full-size search, process-memory profiling and C differential testing. Equal-length determinants constrain the image, so a nominal full-digest birthday comparison would be misleading. Generator swaps do not address the general two-generator 2x2 attack. Appending length or hashing an already-colliding digest preserves these collisions. No mitigation bonus is claimed; a bounded failed search would not prove security.

## 7. AI use and personal verification

Codex authored the implementation, tests, experimental tooling and this report draft; the session does not expose its underlying model/version. Assistance stages were (1) exact hashing and fixture checks, (2) search and separate replay, and (3) experiments/provenance. Tests and replay described here were performed by the assistant, not asserted as student checks.

Actual corrections included a missing json import in the file-generation script, which initially prevented pilot configuration creation, and a resume design problem found during inspection: revision-only matching would reject documentation changes, while dirty-status strings could miss content changes. The revised runner hashes relevant file contents and retains collection revision. Details are in docs/ai-log.md.

The provisional artifact-authorship estimate is 100% AI for project code/text, excluding attributed reference PDFs and published fixture values. This is not an estimate of student understanding or total course effort. Before submission, the student must check the reversal identity and paper fixture personally, explain the class argument, update this declaration honestly, and record the required 3-5-minute narration. The present report remains a review draft until that work is incorporated.

## References

[1] CHAMP: Cayley HAshing with Matrix Products, Algorithm Specifications. Archived specification at ngcc-dev/ngcc-harness revision dc66c6cb3c06e75bdea0048e21fa4e13c63f00af, hash-04/hash-04-spec.pdf. Source details and SHA-256: docs/references/README.md.

[2] Freeman Slaughter. CHAMPing at the Bit: Short Square-Root Collisions for Two-Generator Cayley Hashes. Cryptology ePrint Archive 2026/2713. https://eprint.iacr.org/2026/2713. Retrieved via Open Cryptology mirror; local bytes are pinned, canonical/mirror equality not independently verified.
