# Codebook: gap typing of Saudi regulatory units against ISO/IEC 27001 and the GDPR

Version 1.0, 3 December 2026. This codebook states the decision rules applied to every unit in `data/units.csv`. The ratings were produced by applying these rules with the assistance of a generative AI tool and were verified by the two authors as described in the manuscript (Section 3.4).

## 1. Unit and question

A unit is a Saudi provision, or group of provisions, that imposes an obligation on a regulated entity (ECC-2 subdomain; PDPL article group, with the Implementing Regulation and Transfer Regulation provisions that detail it; SAMA CSF subdomain). Each unit is paired with its nearest ISO/IEC 27001:2022 clause(s) or Annex A control(s), or GDPR article(s).

Question: *Assume an organization already fully complies with the paired counterpart, as written. What must it additionally do to comply with the Saudi unit?*

## 2. Categories

| Code | Gap type | Meaning |
|---|---|---|
| C | New obligation | The counterpart contains no functionally equivalent obligation. |
| B | Stricter obligation | The counterpart contains the same kind of obligation, but compliance with it does not guarantee compliance with the Saudi unit. |
| A | Evidence difference | Substance identical; only the form or channel of demonstrating compliance differs. |
| A | Equivalent | Substance and mechanism equivalent, or the Saudi unit is narrower. |

## 3. Decision rules

**R1. Functional equivalence is read narrowly.** A counterpart is equivalent only if it requires the same act with the same result. Shared subject matter is not enough. Where the counterpart states a general framework duty (for example, "define rules", "manage risks") and the Saudi unit requires a specific act, the counterpart is not equivalent for that act.

**R2. Always new (C).** The following are rated C whenever present in a unit, irrespective of related subject matter in the counterpart:

- a duty owed to a named authority: reporting, notification, approval, no-objection, or registration;
- a mandated national standard, national scheme, or named national document, or a control set issued by another regulator (where that control set is itself one of the instruments mapped in this study, the incorporation is recorded as a linkage and the unit is rated by its remaining content);
- a nationality or residency requirement for persons;
- a requirement that data, services, or facilities be located in Saudi Arabia;
- criminal liability;
- a restriction conditioned on state interests (security, reputation, or foreign relations of the Kingdom).

A counterpart on contact with authorities (ISO/IEC 27001 A.5.5) or on identifying legal requirements (A.5.31) does not make any of these equivalent. Where the GDPR imposes the same kind of duty towards its own supervisory authority (for example, breach notification under Art. 33), the unit is compared under R3 rather than rated C.

**R3. Stricter (B) versus A.** A unit is B if an organization that satisfies the counterpart as written could still fail the Saudi unit. It is A only if every reasonable implementation of the counterpart necessarily satisfies the Saudi unit. Where the Saudi unit lists minimum required elements ("shall include, as a minimum"), the unit is B if any listed element is not required by the counterpart's text. Detail that merely spells out what the counterpart already requires is A. For ISO/IEC 27001, an element is treated as required if any clause or Annex A control of the standard requires it, since certification covers the standard as a whole.

**R4. Evidence difference is narrow.** A is recorded as an evidence difference only where the substantive requirement is identical and the Saudi unit differs only in the form, template, or channel through which compliance is demonstrated.

**R5. Sanctions.** A sanction or liability provision with no counterpart is C. Where the counterpart provides a sanction but the Saudi provision differs in addressee, amount, procedure, or nature, the unit is B. Criminal liability falls under R2.

**R6. Driver of a stricter obligation.** Each B unit is marked:

- **P (prescribed parameter)** where the difference can be closed by changing a value, frequency, mechanism, or required content of an existing control (for example, a minimum retention period, a named email-authentication mechanism, a test frequency);
- **S (scope or actor)** where closing it requires changing who is bound, whom the duty must reach, which legal basis is available, or which regulator's controls apply where those controls are themselves mapped in this study.

Where both apply, S is recorded.

**R7. Mixed units.** A unit is rated by its most demanding component (C > B > A). The components that drive the rating are named in the `delta` field.

## 4. Recording

For each unit the dataset records the gap type, the driver (for B), the counterpart, and the `delta` field naming the provision(s) and the rule that determine the rating. Verification decisions, disagreements, and resulting changes are recorded in `data/verification/`.
