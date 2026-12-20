# Short collision searches against CHAMP hash

Task 1, experimental Profile A | Herman Havva
## 1. Objective and threat model

We implement CHAMP and reproduce Freeman Slaughter's commuting-palindrome attack [2]. The attacker knows two public generators and the field prime. The goal is to produce distinct equal-length messages whose complete digests match. Our original searches use reduced primes. They do not establish a practical search at the submitted parameters.

## 2. Hash model

The specification [1, Sections 5-6] starts with the identity matrix. For each message bit, it multiplies on the right by A (zero) or B (one), with arithmetic modulo the prime p:

```text
    [ -2   1 ]         [ -5   2 ]
A = [  4  -3 ]     B = [ -6   2 ]

M(message) = product of its A and B matrices, in bit order
```

Both matrices have determinant 2. To form the digest, CHAMP inverts each nonzero entry modulo p, leaves zero unchanged, and writes the entries column by column: top left, bottom left, top right, bottom right. The submitted primes are 2^{128} - 15,449 and 2^{256} - 36,113, producing 64- and 128-byte digests. For our smaller test primes, each entry takes ceil(bit length of p / 8) bytes. This encoding is for the experiment; it is not a submitted CHAMP parameter set.

The implementation supports explicit little-endian reference-style and big-endian specification-style field encoding. Default experiments use little-endian. Swapping field byte order preserves a collision, but individual output bytes differ. No C-reference differential check was performed; reference-style encoding should not be read as independently established C implementation conformance.

## 3. Implementation and correctness

Python 3.13 integers keep field arithmetic exact. Bit messages retain leading zeros and explicit lengths; unused trailing bits must be zero. Separate modules handle hashing, search, independent replay, campaign files and commands.

The original campaign ran with 38 deterministic tests. The current suite has 54, covering matrix identities, reversal, palindrome evaluation, small-prime cases, malformed inputs, budgets and campaign resume. The published fixture at p = 54,214,950,071 reproduces its two distinct 144-bit messages, product matrix and inverted entries. Algebraic checks also use both submitted primes; collision searches do not.

<!-- pagebreak -->

## 4. Why the attack works

Let X = M(w) be the matrix obtained from a bit string w. Transpose, written X^{T}, swaps its rows and columns. The paper [2, Sections 3-4] gives a symmetric matrix S:

```text
    [  22  -14 ]
S = [ -14    9 ]
```

The determinant of S is 2, so S has an inverse modulo every odd prime used here. Define rho(X) = S^{-1} X^{T} S. This map fixes A and B but reverses multiplication order: rho(XY) = rho(Y)rho(X). Therefore rho(M(w)) = M(reverse(w)). If w is a palindrome, reversing it changes nothing, so rho(X) = X. Multiplying this equation by S gives SX = X^{T}S. This condition says the matrix of every palindrome belongs to a restricted family; it does not say X is symmetric.

Suppose X has first row (a, b) and second row (c, d). The equation SX = X^{T}S becomes 14(a - d) + 22b - 9c = 0 modulo p. Thus the three values (a - d, 2b, 2c), which describe the traceless part of X, have only two independent coordinates. We label each nonzero triple by its direction, dividing by its first nonzero value modulo p. A zero triple gets a separate scalar label. Matrices with the same label commute: each is a scalar multiple of the identity plus a multiple of the same traceless matrix. There are at most p + 1 directions in two dimensions, plus the scalar label: p + 2 labels in all.

We draw distinct, random half-words of m = ceil(log_{2}(2(p + 2))) bits and turn each into a palindrome P = u reverse(u). We keep one palindrome per label. When a second palindrome Q has that label, M(P) and M(Q) commute. Hence the different messages PQ and QP have the same matrix product and full digest. Their first palindrome-sized blocks differ, so the messages really are distinct.

The paper's bound [2, Proposition 3] gives an expected O(sqrt(p)) distinct samples with this half-word length. Our direct search multiplies 2m generator matrices per sample, giving expected O(sqrt(p) log(p)) field operations and O(sqrt(p)) stored records. We tested the faster half-product calculation but used the direct calculation in the experiment.

Every candidate collision is replayed using a separate straightforward product loop and Fermat field inversion. Replay compares both original products and complete serialized digests. Labels are explanatory metadata, never proof accepted by the verifier.

![Unique palindrome samples until the first verified collision. Blue: six original primes, 100 trials each. Orange: two larger primes, 10 trials each. Points are medians; bars span the middle 50%.](../results/report-analysis/samples.png)

<!-- pagebreak -->

## 5. Experimental method and results

A pilot used ten seeds at each of six primes; all 60 searches found a collision. The largest-prime median time was 0.159 seconds. We then fixed the same six primes and 100 new seeds (1000-1099) per prime for final collection. Each search stopped at 100,000 unique samples or five seconds, with limits checked between draws. Runtime includes independent verification but excludes certificate/file writes and plotting.

Each of the 600 bounded searches found one verified collision before reaching either limit; none ended in an exhausted or error state. This completion count is a check on the chosen limits, not a success rate for arbitrary messages or full-size CHAMP. The table lists the six original primes with their approximate base-2 sizes. In both figures, blue points summarize 100 trials per original prime; orange points summarize ten trials per larger pilot prime. All points show medians and middle-50% bars. The algorithm has no secret keys; seeds only control sampling.

| Prime p (approx. power of 2) | Median samples | Median time (ms) | Samples / sqrt(p) |
| --- | --- | --- | --- |
| 101 (~2^{6.66}) | 13.5 | 0.180 | 1.343 |
| 1,009 (~2^{9.98}) | 39.0 | 0.651 | 1.228 |
| 10,007 (~2^{13.29}) | 113.5 | 1.984 | 1.135 |
| 100,003 (~2^{16.61}) | 389.0 | 7.422 | 1.230 |
| 1,000,003 (~2^{19.93}) | 1,095.5 | 23.518 | 1.095 |
| 10,000,019 (~2^{23.25}) | 3,754.5 | 94.884 | 1.187 |


![Time to first verified collision, including replay. Blue: six original primes, 100 trials each. Orange: two larger primes, 10 trials each. Points are medians; bars span the middle 50%.](../results/report-analysis/runtime.png)

Collection used committed code at 9df9cc3dd9b7751e92c257b47b447beb85c55a04, Python 3.13.7, macOS 15.8.3 arm64, and 12 logical CPUs; the search itself is sequential. The manifest records dependencies, configuration/content hashes, command and clean code/tree state. Raw JSONL and 600 certificates are retained. Seeds reproduce messages and counters; wall-clock times vary.

Median samples divided by sqrt(p) range from 1.095 to 1.343. That pattern agrees with square-root growth over these six small primes. It does not measure the running time at submitted sizes. The dashed sqrt(p) line is a scale reference, not a fit to the data.

We also ran a separate 10-seed pilot at p = 1,000,000,007 (~2^{29.90}) and p = 2,147,483,647 (~2^{31.00}), allowing 500,000 samples or 30 seconds per search. Its orange points appear in both figures. All 20 searches found verified collisions. Median sample counts were 46,344 and 37,101.5; median times were 1.464 and 1.737 seconds. The lower sample median at the larger prime is plausible variation with only ten runs, not evidence that larger primes are easier. These pilot runs are not pooled with the 100-seed results.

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
uv run python report/plot_report.py
```

The last command redraws the report's two-series figures from both archived JSONL files.

Use a fresh output for new timing measurements. On resume, the runner rejects changed source or configuration and duplicate trials. It records budget and error outcomes and keeps partial output. Run one writer per campaign. Prime validation uses deterministic 64-bit Miller-Rabin, accepts the two submitted primes explicitly and rejects arbitrary larger parameters.

We did not run a random-message baseline or search at the submitted primes. We also did not measure process memory or compare outputs with the upstream C code. A birthday estimate based only on digest length would be a poor baseline: equal-length messages have the same determinant, so their matrices cannot fill the entire matrix space. Changing A and B alone would not remove this general two-generator, 2-by-2 construction. Adding the message length or hashing the digest afterward also leaves these equal-length collisions intact. We did not test a mitigation.

## 7. AI use and personal verification

Codex authored the implementation, tests, experimental tooling and this report draft; the session does not expose its underlying model/version. Assistance stages were (1) exact hashing and fixture checks, (2) search and separate replay, and (3) experiments/provenance. Tests and replay described here were performed by the assistant, not asserted as student checks.

Actual corrections included a missing json import in the file-generation script, which initially prevented pilot configuration creation, and a resume design problem found during inspection: revision-only matching would reject documentation changes, while dirty-status strings could miss content changes. The revised runner hashes relevant file contents and retains collection revision. Details are in docs/ai-log.md.

The provisional artifact-authorship estimate is 100% AI for project code/text, excluding attributed reference PDFs and published fixture values. This is not an estimate of student understanding or total course effort. Before submission, the student must check the reversal identity and paper fixture personally, explain the class argument, update this declaration honestly, and record the required 3-5-minute narration. The present report remains a review draft until that work is incorporated.

## References

[1] CHAMP: Cayley HAshing with Matrix Products, Algorithm Specifications. Archived specification at ngcc-dev/ngcc-harness revision dc66c6cb3c06e75bdea0048e21fa4e13c63f00af, hash-04/hash-04-spec.pdf. Source details and SHA-256: docs/references/README.md.

[2] Freeman Slaughter. CHAMPing at the Bit: Short Square-Root Collisions for Two-Generator Cayley Hashes. Cryptology ePrint Archive 2026/2713. https://eprint.iacr.org/2026/2713. Retrieved via Open Cryptology mirror; local bytes are pinned, canonical/mirror equality not independently verified.
