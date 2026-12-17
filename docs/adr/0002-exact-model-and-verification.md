# ADR 0002: Use exact Python arithmetic with separate certificate verification

Status: Accepted (2026-12-18); implementation authorized.

## Context

Bit lengths, leading zeros, scalar matrices, and digest serialization are correctness-sensitive. The submitted C code and specification listing use different byte orders for field entries.

## Decision

Implement the model in Python using integers and explicit modular reduction. Represent messages with their bit lengths, including partial bytes. Use explicit encoding modes: specification big-endian and reference-compatible little-endian, with column-major entry order and fixed-width field elements. Require the caller/configuration to name the mode for exported certificates.

Compute the entire palindrome directly rather than using the reversal-form optimization in the search. Retain direct/optimized equality as an invariant test. This trades a constant-factor cost for readability. Use the normalized full traceless triple for class labels, including scalar matrices.

Keep search and verification as separate modules. The verifier recomputes each original generator product with a simple implementation and compares complete encoded digests, without using class labels as proof of collision. Shared constants and certificate schema are acceptable; shared search logic is not a verification oracle.

## Alternatives

- Floating-point NumPy arithmetic: inappropriate for exact finite-field calculations.
- A C-only implementation: introduces build complexity before the mathematics is validated.
- Comparing class labels alone: establishes a search condition, not correct message construction and serialization.

## Consequences

The core needs no external mathematics runtime. Mandatory checks replay the paper's 144-bit toy collision and its published product/inverses. Differential checks against pinned reference code at submitted primes are desirable within the half-day budget; claim reference compatibility only to the extent actually checked. Tests cover the determinant and reversal identities, partial bytes, zero entries in finalization, scalar labels, distinctness, and full digest equality. These checks increase confidence without proving the implementation bug-free.
