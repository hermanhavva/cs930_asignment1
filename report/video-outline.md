# Recording outline (3-5 minutes)

Status: prepared script outline; no video or student narration has been recorded.
Use your own explanation after personally checking the mathematics and fixture.

## 0:00-0:45 - Hash and threat model

Show A and B and the bit-to-matrix product. Explain that the generators and
prime are public and that distinct full messages must have equal full digests.
Say that searches use reduced primes; submitted parameters are not searched.

## 0:45-1:45 - Palindromes and commutation

Draw `u | reverse(u)`. Explain the reversal form S, normalized traceless class,
and why matching classes imply commuting matrices. Show `P|Q` versus `Q|P`:
first blocks differ, lengths match, matrix products match.

## 1:45-2:45 - Live demo and verification

From the repository root:

```sh
uv run python -m champ_experiment demo --output /tmp/champ-demo.json
uv run python -m champ_experiment verify /tmp/champ-demo.json
uv run pytest -q
```

Point out p=101, 32-bit distinct messages, complete digest `6263373c`, 14
unique samples at seed 0, and independent replay. Open the certificate and
explain its explicit bit lengths. Explain that the verifier ignores labels.

## 2:45-3:30 - Experimental results

Show `results/final-analysis/samples.png` and `runtime.png`: six primes,
100 preregistered new seeds each, 600/600 successes. At the largest prime,
median samples are 3754.5 and median time about 0.095 seconds on this machine.
Explain median/IQR and that sqrt(p) is a reference, not an exact prediction.

## 3:30-4:30 - Verification, AI and limits

Explain your own reversal and fixture checks after completing them. State
which work Codex authored, the actual corrections in the AI log, and your
honest contribution estimate. Mention no full-size search or C differential
check and no mitigation claim. Link the exact submitted commit or archive.

## Before recording

- Complete the three personal checks in `docs/ai-log.md`.
- Revise the report declaration to match your actual contribution.
- Rehearse the commands and keep output legible.
- Record 3-5 minutes with your narration; save the actual video for submission.
