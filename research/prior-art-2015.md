# Prior art and lineage, 2015 to 2025

**Status: pre-G0.** The authors' own lineage for the anchored construction. Gaps are marked as gaps;
nothing here is guessed.

---

## 1. PhD thesis (IMPA / LAMCA)

Where the method was proposed, for portfolio liquidation.

- Title: *Numerical methods and models for portfolio liquidation, risk quantification and project
  evaluation*. PhD thesis, Instituto Nacional de Matemática Pura e Aplicada (IMPA), Rio de Janeiro.
- Date: December 2014.
- Source of both: reference [4] of Macías & Zubelli (2025), read 2026-12-29. The thesis itself has
  not been retrieved.
- Repository permalink: **TODO — PENDING.**

## 2. Macías & Zubelli (2015), *Pricing and Hedging with Minimum Local Expected Shortfall and Variance*

- Draft of 23 April 2015. Unpublished.
- Being released as a disclosed preprint: branch `preprint-2015-disclosure` in the `pricing_options`
  repository.
- SSRN link: **TODO — add once it exists.**
- Contains the three models referred to in `working-notes.md` §15 as VM, ESM and VESM. Its ESM
  minimises CVaR proper over the threshold v (Rockafellar–Uryasev); Pochart & Bouchaud fix the
  threshold Δ₀ instead (`working-notes.md` §16.1). Its known defect B1 (no out-of-sample evaluation)
  is discussed in `working-notes.md` §16.5.

## 3. Macías & Zubelli (2025), *Static Liquidation and Risk Management*

- In *Transactions of ADIA Lab*. DOI 10.1142/9789819813049_0002. **Citable now.**
- Only page 1 has been read in the design sessions; the objective and the λ selection rule are
  recorded in `working-notes.md` §5 as described verbally by the author, to be confirmed against
  the full chapter (pp. 53–86; `working-notes.md` §13 item 4).

---

## Chronology

The anchored construction — minimise a tail criterion subject to an L1 anchor to the
minimum-variance solution — dates from 2015 (the draft above, building on the thesis). The
non-quadratic global hedging literature (Godin; Carbonneau; Augustyniak, Godin & Simard; deep
hedging by Buehler et al.) developed largely after that and independently. **Priority is not
claimed:** priority runs from publication, and the 2015 draft was not published. The lineage is
nevertheless the authors' own, and it is documented here so that the self-citation and the
conflict it creates (`charter/00-charter.md`, declared conflicts) are on the record from the start.
