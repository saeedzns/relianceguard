# Statistical review (self-review, adversarial role)

## Checked and acceptable
- **Two-way pigeonhole bootstrap** is appropriate for crossed reader × case dependence. Using one
  common weight matrix for all contrasts keeps paired comparisons coherent.
- **Holm** over three confirmatory hypotheses is correct. Verdicts use Holm-adjusted p-values and a
  SESOI that was fixed before the test block was loaded.
- **The direction-aware verdict** distinguishes "significant, opposite" from "as hypothesised".
- **Executed check:** the post-hoc script recomputed H1 from the per-read file and got
  −0.007922 [−0.015253, −0.001860], identical to `results.json`.

## Concerns
1. **Policy-fitting uncertainty is excluded.** The CIs condition on fitted models. Bootstrap refits
   were planned and not done. *Severity: medium.* Holm p = 0.026 for H1 might not survive full
   uncertainty propagation. *Status: disclosed; not fixed (would require re-touching test data
   under a new protocol).*
2. **Percentile bootstrap p-values.** p = 2·min(P*(Δ ≤ 0), P*(Δ ≥ 0)) is a bootstrap
   approximation, not an exact test. It is coarse near 0 (resolution 1/4000). *Status: disclosed;
   p = 0 is reported as p < 0.00025.*
3. **The pigeonhole bootstrap is known to be conservative** for crossed designs (Owen 2007).
   Combined with concern 1, the net bias of the CIs has unknown sign. *Status: noted.*
4. **SESOI is data-derived** (10% of the dev oracle gain). It was fixed pre-freeze, but its
   magnitude is a judgement, not a clinical threshold. *Status: disclosed.*
5. **H3 was added after the pilot.** This is legitimate because it was pre-freeze, but it was
   motivated by dev results. Its verdict would be biased toward confirmation if the dev and test
   blocks shared readers or cases. They do not (crossed hold-out). *Status: acceptable.*
6. **Many secondary and exploratory CIs.** Roughly 60 intervals are reported. Some "significant"
   exploratory results are expected by chance (for example, P5 − P0 at b = 0.5 and 0.75). *Status:
   labelled exploratory; no multiplicity correction claimed.*
7. **S3 positive-read subset.** It conditions on the reference label, so it answers a different
   question (missed-finding harm). It is not a subgroup of deployable decisions. *Status: described
   correctly in results.md.*
8. **E2 Holm within family.** This is a cosmetic choice and is labelled as such.

## Recommendation
Acceptable for an exploratory benchmark. The report must state that the CIs exclude
model-refitting variability and that p-values are bootstrap approximations.
