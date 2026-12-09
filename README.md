# Saudi ECC-2, PDPL and SAMA CSF mapped against ISO/IEC 27001 and the GDPR

Dataset, codebook and scripts for:

> Lee, S.; Ramachandran, S. *Beyond the Gap List: Provision-Level Mapping of Saudi Arabia's ECC-2, PDPL, and SAMA CSF against ISO/IEC 27001 and the GDPR.* Submitted to *Journal of Cybersecurity and Privacy* (MDPI), 2026.

The dataset maps 93 provision-level units of three Saudi instruments against an international baseline:

| Instrument | Units | Baseline |
|---|---|---|
| NCA Essential Cybersecurity Controls (ECC-2:2024) | 28 subdomains | ISO/IEC 27001:2022 |
| Personal Data Protection Law (PDPL), with its Implementing Regulation and Transfer Regulation v2.0 | 33 article groups | GDPR |
| SAMA Cyber Security Framework (CSF) v1.0 | 32 subdomains | ISO/IEC 27001:2022 |

Texts were last checked on 2 December 2026.

## Repository layout

```
data/
  units.csv                     93 units with counterpart, gap type and basis of the rating
  units_with_applicability.csv  units.csv plus applicability, cluster, driver and linkage tags
  driver_summary.csv            stricter obligations by driver (manuscript Table 4)
  profile_counts.csv            applicable units and distinct actions by profile (manuscript Table 9)
  provenance/
    units_pre_remap_20261202.csv  ratings before the 2 December 2026 re-check
    remapping_log_20261202.csv    every change made in that re-check, with the reason
  verification/
    pilot_ratings_first_author.csv   pilot independent ratings of the 30-unit sample (codes below)
    pilot_ratings_second_author.csv  pilot independent ratings of the 30-unit sample
    review_first_author.csv          first author's verification of the 30 proposed ratings
    review_second_author.csv         second author's verification of the 30 proposed ratings
    adjudication.csv                 units on which a reviewer disagreed, and the decision (majority rule)
    codebook_check_93.csv            check of all 93 ratings against the written codebook
docs/
  codebook.md                   decision rules R1-R7 used for every rating
scripts/
  applicability.py    addressee, condition, cluster and regulator-facing tags; profile counts
  drivers_linkage.py  stricter-obligation drivers, linkage tags, sensitivity counts
  compute_kappa.py    agreement statistics for the pilot ratings
  extract_units.py    extraction of the units from the first manuscript draft (provenance)
  srcx.py             extraction of primary-text passages (needs the texts, not distributed)
```

## Codebook

### Gap type (`severity`)

Each unit is classified by the decision rules in `docs/codebook.md` (manuscript Sections 3.3 and 3.4).

| Value | Meaning |
|---|---|
| New obligation | The baseline has no functionally equivalent obligation (for example a nationality requirement, a mandated national standard, a duty owed to a Saudi regulator, criminal liability, or a sovereignty condition). |
| Stricter obligation | The baseline has the same kind of obligation, but the Saudi text differs in scope, threshold, obligated actor, timing or a prescribed parameter. |
| Evidence difference | The obligation is materially equivalent; only the evidence or reporting mechanism differs. |
| Equivalent | Equivalent in substance and mechanism, or narrower than the baseline. |

Where a unit has components of different types, it takes the most demanding one (New > Stricter > Evidence difference > Equivalent).

### Columns of `units_with_applicability.csv`

| Column | Content |
|---|---|
| `unit_id` | Stable identifier (U001 to U093). |
| `instrument` | ECC-2, PDPL or SAMA CSF. |
| `unit` | Unit label as cited in the instrument. |
| `code` | Short code used by the scripts (e.g. `2-12`, `Art29(2)(a)`, `3.3.14`). |
| `counterpart` | Paired ISO/IEC 27001:2022 clause or Annex A control, or GDPR article. ISO references give identifiers only. |
| `severity` | Gap type (see above). |
| `delta` | Basis of the rating: what the Saudi text requires beyond the counterpart. |
| `source_table` | Table of the first draft from which the unit was extracted. |
| `addressee` | Whom the text binds: entity in ECC-2 scope; SAMA Member Organization; Controller, or Controller and Processor. |
| `condition` | Trigger beyond the addressee: transfer outside the Kingdom, credit data, health data, use of cloud or hosting, or the CSF non-bank exclusions. |
| `cluster` | ECC-2 and CSF units that pursue the same control objective share a cluster name (20 clusters, 41 units). Other units carry their own code. |
| `regulator_facing` | `yes` for the ten units that create a duty owed to a specific authority (reporting, approval, registration, no-objection). These are never merged. |
| `stricter_driver` | For stricter obligations only: `prescribed parameter` (the Saudi text fixes a value, mechanism, frequency or content that the baseline leaves to risk-based choice) or `scope or actor` (it changes who is bound, the legal basis, the external standard, or whom the duty reaches). Where both apply, `scope or actor`. |
| `driver_note` | Explanation for the one unit (CSF 3.1.3) that contains both kinds of element. |
| `linkage` | Cross-instrument links carried by the unit: contractual flow-down, incorporation by reference, delegation, coexisting authorities, cumulative reporting. |

### Counting rule for profiles

For an organization profile, a unit is *direct* when the profile matches its addressee and condition, *flow-down* when it reaches the profile only through the contract of a customer bound by that text (ECC-2 4-1, 4-2; CSF 3.4.1, 3.4.3), and *undetermined* when the texts do not settle whether the profile is an addressee. Distinct actions are the distinct clusters among applicable new or stricter units; regulator-facing and unclustered units count as one action each. Profile definitions are in `scripts/applicability.py`.

## Reproducing the derived files

Python 3.10 or later.

```
pip install openpyxl scikit-learn
mkdir out
python scripts/applicability.py data/units.csv out/
python scripts/drivers_linkage.py
```

The two commands regenerate `units_with_applicability.csv`, `profile_counts.csv` and `driver_summary.csv` from `units.csv` in `out/`; the results are identical to the files in `data/`.

## What is not included

- The regulatory texts. They are publicly available from the issuing authorities and are cited in the manuscript; they are not redistributed here.
- ISO/IEC 27001:2022. Only clause and control identifiers are used.

## Verification and rating history

This section records how the ratings were produced and checked. The manuscript reports the method and the verification result; the steps below are kept here for reproducibility.

1. **Primary-text tracing.** Every unit was traced to the primary texts, not to secondary guidance; secondary guidance was materially wrong in at least one case (the ECC-2 hosting provision). The three PDPL texts (the Law, the Implementing Regulation and Transfer Regulation v2.0) were checked article by article against the units.
2. **ISO/IEC 27001 references.** All 188 clause and control references in the dataset were checked against the published standard (Edition 3, 2022) and against the NIST informative reference mapping ISO/IEC 27001:2022 to the Cybersecurity Framework 2.0 (https://csrc.nist.gov/projects/olir/informative-reference-catalog).
3. **Re-check (2 December 2026).** A re-check of every unit against the primary texts, made before any independent rating had been seen, changed twelve ratings (ECC-2 1-9, 2-3, 2-12, 3-1, 4-1 and 4-2; PDPL Arts. 12-13, 15-16, 25-26, 28 and 38(2); CSF 3.2.3) and corrected the counterpart or comparison text of 19 further units. See `data/provenance/`.
4. **Pilot.** The two authors independently rated the 30-unit sample (ten per instrument, drawn at random) without the codebook. The pilot ratings in `data/verification/` use the codes A (evidence difference or equivalent), B (stricter obligation; driver P = prescribed parameter, S = scope or actor) and C (new obligation). The pilot showed that the classification turns on interpretation of the legal texts, and the written codebook (`docs/codebook.md`) was developed from it.
5. **Codebook check.** All 93 ratings were checked against the codebook, which changed six ratings (ECC-2 2-3; PDPL Arts. 21 and 23; CSF 3.1.4, 3.1.5 and 3.3.16). The first author confirmed each change made in steps 3 and 5. See `data/verification/codebook_check_93.csv`.
6. **Sample review.** Both authors independently reviewed the proposed ratings of the 30 sampled units. A rating was changed only where both disagreed with it (2 units: PDPL Art. 11 and ECC-2 1-1). The remaining 63 units were not reviewed by both authors.
7. **Cluster review.** The second author reviewed the 20 cluster pairs and judged that 14 of the 19 pairs he answered share a control objective; merging only those pairs gives the bank profile 52 distinct actions instead of 49.

Why an AI tool was used: applying one set of rules to all 93 units of five primary texts, and tracing the links among them, grows with the number of text pairs to examine (ten for five texts, against three for three texts). The tool made this feasible for two researchers; the reliability of the result rests on the human verification above.

## Status and limitations

The ratings are reasoned readings of the published texts under the stated rules; a reader who disagrees can re-rate a unit and rerun the scripts. The linkage, addressee and condition tags are the first author's readings. The tags are not legal advice and do not determine any organization's legal status.

## Licence

Data (`data/`): Creative Commons Attribution 4.0 International (CC BY 4.0), see `data/LICENSE.md`.
Code (`scripts/`): MIT, see `LICENSE`.

## Citation

See `CITATION.cff`. Archived on Zenodo: https://doi.org/10.5281/zenodo.24773056 (the DOI resolves once the archive is published).

## Contact

Dr. Seokhee Lee, Department of Cybersecurity and Digital Forensics, Naif Arab University for Security Sciences (NAUSS), Riyadh, Saudi Arabia. slee@nauss.edu.sa
