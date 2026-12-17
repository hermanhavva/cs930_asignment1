# CHAMP primary references

Retrieved 2026-12-17. These are reference documents, not project-authored work. Source files are preserved with their retrieval checksums.

## 1. Submitted algorithm specification

- Local file: [champ-specification.pdf](champ-specification.pdf), 10 pages.
- Title: **CHAMP: Cayley HAshing with Matrix Products — Algorithm Specifications**.
- Discovery: [ngcc.dev CHAMP report](https://ngcc.dev/reports/hash-04.html), specification link.
- Download: <https://raw.githubusercontent.com/ngcc-dev/ngcc-harness/dc66c6cb3c06e75bdea0048e21fa4e13c63f00af/hash-04/hash-04-spec.pdf>.
- Immutable upstream revision: `dc66c6cb3c06e75bdea0048e21fa4e13c63f00af`.
- Size: 383,922 bytes.
- SHA-256: `c1201fe48fe45033c9a97e39ff83928e683ac1d69703ec31987752f6f7dfaa69`.

Read Sections 3.2–3.4 for digest encoding; Section 5 for the algorithm; Section 5.1 for generators and primes; Section 6 for the Julia reference listing; and Section 7.1 for the designers' security statements. The algorithm and parameters are on physical PDF pages 3–4; the listing continues on page 5.

This is the candidate's submitted specification, archived by the independent harness. Do not describe the harness maintainer as the algorithm's author. The report also links the original official CHAMP submission archive if package-level provenance is needed. No redistribution license for the submitted specification has been established here; preserve attribution and check terms before republishing copied content.

## 2. Original paper for our selected attack

- Local file: [champing-at-the-bit-2026-2713.pdf](champing-at-the-bit-2026-2713.pdf), 16 pages.
- Author: **Freeman Slaughter**, University of South Florida.
- Title: **CHAMPing at the Bit: Short Square-Root Collisions for Two-Generator Cayley Hashes**.
- Canonical identifier: Cryptology ePrint Archive, **2026/2713**.
- Canonical page: <https://eprint.iacr.org/2026/2713>.
- Downloaded mirror: <https://opencryptology.org/2026/2713.pdf>.
- Mirror metadata: <https://opencryptology.org/2026/2713>; lists submission 2026-11-01, upload version 2026-11-11, and CC BY license.
- Size: 502,333 bytes.
- SHA-256: `6800aff73d4021469156bb4581ba3a7fe24bfd9f4df559630b76796261628b89`.

The canonical IACR PDF request returned HTTP 403 during retrieval. The local file was obtained from the Open Cryptology mirror and checked to be a parseable PDF with the expected title and author. Its hash pins the retrieved bytes; equality to an independently downloaded IACR copy has not been established.

### Reading order

1. Section 2: definitions and CHAMP parameters.
2. Section 3: common reversal form, explaining why palindromes have special structure.
3. Section 4.1: why matching classes yield distinct colliding messages.
4. Section 4.2: class evaluation and dictionary search.
5. Section 4.3, Proposition 3: distribution-independent square-root bound and distinct uniform sampling.
6. Section 5: explicit 144-bit collision at a 36-bit toy prime and verification code (physical pages 9–10).

The paper distinguishes the shorter heuristic search from the one-bit-longer half-word variant with a distribution-independent bound. Our plan selects the latter. A normalized full traceless triple, as proposed in our plan, is a general class representation; the paper also gives a more compact two-coordinate representation when the relevant form entry is nonzero.

### Citation

```bibtex
@misc{cryptoeprint:2026/2713,
  author = {Freeman Slaughter},
  title = {{CHAMP}ing at the Bit: Short Square-Root Collisions for Two-Generator Cayley Hashes},
  howpublished = {Cryptology {ePrint} Archive, Paper 2026/2713},
  year = {2026},
  url = {https://eprint.iacr.org/2026/2713}
}
```

## Related sources, distinct purposes

- [Finding hash-04-7](https://ngcc.dev/reports/hash-04.html#hash-04-7): tracker summary of the selected attack, with reproduction instructions.
- [CHAMP: Cayley HAshing with Matrix Products, ePrint 2026/2515](https://eprint.iacr.org/2026/2515): later algorithm paper by Demin, Ovchinnikov and Shpilrain; separate from the submitted specification archived above.
- [Structural Analysis of Seven Hash Functions Submitted to the NGCC, ePrint 2026/2152](https://eprint.iacr.org/2026/2152): earlier analysis cited by the assignment. It is not the source of Slaughter's later commuting-palindrome attack.

Do not conflate this reduced-parameter palindrome experiment with Sunan Wang's separate published full-parameter CHAMP-512 collision attack (`hash-04-6`).
