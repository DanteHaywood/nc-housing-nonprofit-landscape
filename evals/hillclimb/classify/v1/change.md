# Round 1 (v002): subsidized apartments for special populations are development, not supportive housing

**Behavior.** The model labels subsidized rental apartments for elderly or disabled tenants `supportive_housing` because the tenants are a special population, inferring services the filing doesn't describe. Three dev organizations (a Section 811 apartment complex, a 35-unit reduced-rent elderly property, a 9-unit special-needs complex) are wrong in all 9 of their runs this way. Hand label: `affordable_housing_development`.

**Change.** Two added sentences, both general:
- In `affordable_housing_development`: apartments with reduced or subsidized rent reserved for low-income elderly or disabled tenants are development, even when the filing adds a general statement that services are offered.
- In `supportive_housing`: a special tenant population alone doesn't make housing supportive; without care, supervision, case management, or a treatment or recovery program as part of the housing, use `affordable_housing_development`.

**Ceiling.** At most 3 orgs, or 9 runs (+7.5 points).

**Regression risk.** One dev org hand-labeled `supportive_housing` describes "housing for people suffering from mental illness" with no services named, and could flip.

**Not fixable by the prompt (hand-label questions for the owner).** The analyzer flagged that these hand labels may not follow the labeling guide:
- A 9-unit special-needs complex labeled development, while a near-identical mental-illness housing org is labeled supportive.
- A rapid-rehousing program labeled supportive, which the guide files under rental assistance.
- A free-lodging program for inmates' families labeled supportive.
- A crisis fund paying rent among many other needs labeled rental assistance.
