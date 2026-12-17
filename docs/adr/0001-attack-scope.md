# ADR 0001: Reproduce the commuting-palindrome attack at reduced parameters

Status: Accepted (2026-12-18); implementation authorized.

## Context

Task 1 Profile A requires a working nontrivial attack and verified experiments. CHAMP has several distinct published attacks; combining them would obscure what our experiments establish.

## Decision

Use finding `hash-04-7` as the main attack. Preserve the submitted main generator pair and vary the prime for affordable experiments. Use the published half-word length and sample distinct half-words uniformly without replacement. Treat p=101 as a teaching fixture. Reject parameter choices that invalidate the required invertibility conditions.

## Alternatives

- Eijen padding collisions: easier, but a different implementation defect and less room for algebraic scaling experiments.
- CHAMP full-parameter generalized-birthday attack: stronger practical result, but substantially broader implementation scope.
- Merely replaying published collision files: useful verification, insufficient as our main search experiment.

Changing the generator pair alone is not a mitigation: the paper extends the square-root attack to every pair of invertible 2x2 generators over an odd prime field. Bonus work is conditional on core completion.

## Consequences

We can explain and implement the full search locally. Reduced-prime evidence must remain explicitly separate from claims about submitted parameters. Published full-size collision replay is optional and separately attributed.

## Revisit when

Reading the original paper or pilot results reveals a feasibility issue or an unmet assignment requirement.
