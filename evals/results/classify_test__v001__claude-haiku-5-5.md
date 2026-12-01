# Stage 1 eval: test set, prompt v001, claude-haiku-5-5

Generated 2026-12-01T01:47:03+00:00 from 60 hand-labeled organizations. The labels are strict on primary purpose (D-017). NTEE codes are mapped with `ntee_taxonomy_map.csv` (D-018); `unmapped` means a group L code that names no kind of housing, scored wrong. Claude rows without an ok status count as `(no label)`.

## Accuracy

| Classifier | Correct | Accuracy |
|---|---|---|
| claude | 51 | 85.0% |
| ntee | 40 | 66.7% |
| random | 8 | 13.3% |

## Accuracy by sample group

| Group | n | claude | ntee | random |
|---|---|---|---|---|
| ntee_L | 24 | 83.3% | 41.7% | 8.3% |
| ntee_adjacent | 18 | 77.8% | 72.2% | 16.7% |
| random | 18 | 94.4% | 94.4% | 16.7% |

## claude: per-label precision and recall

| Label | Support | Predicted | Precision | Recall | F1 |
|---|---|---|---|---|---|
| emergency_shelter | 1 | 2 | 0.50 | 1.00 | 0.67 |
| affordable_housing_development | 12 | 9 | 1.00 | 0.75 | 0.86 |
| homeownership | 1 | 2 | 0.50 | 1.00 | 0.67 |
| rental_assistance | 1 | 0 | – | 0.00 | 0.00 |
| supportive_housing | 7 | 8 | 0.50 | 0.57 | 0.53 |
| not_housing | 38 | 39 | 0.92 | 0.95 | 0.94 |

## claude: confusion matrix (rows: hand label)

| hand \ predicted | emergency_shelter | affordable_housing_development | homeownership | rental_assistance | supportive_housing | not_housing |
|---|---|---|---|---|---|---|
| emergency_shelter | 1 | 0 | 0 | 0 | 0 | 0 |
| affordable_housing_development | 0 | 9 | 0 | 0 | 3 | 0 |
| homeownership | 0 | 0 | 1 | 0 | 0 | 0 |
| rental_assistance | 0 | 0 | 0 | 0 | 0 | 1 |
| supportive_housing | 1 | 0 | 0 | 0 | 4 | 2 |
| not_housing | 0 | 0 | 1 | 0 | 1 | 36 |

## ntee: per-label precision and recall

| Label | Support | Predicted | Precision | Recall | F1 |
|---|---|---|---|---|---|
| emergency_shelter | 1 | 8 | 0.00 | 0.00 | 0.00 |
| affordable_housing_development | 12 | 12 | 0.83 | 0.83 | 0.83 |
| homeownership | 1 | 4 | 0.00 | 0.00 | 0.00 |
| rental_assistance | 1 | 0 | – | 0.00 | 0.00 |
| supportive_housing | 7 | 2 | 0.50 | 0.14 | 0.22 |
| not_housing | 38 | 32 | 0.91 | 0.76 | 0.83 |

## ntee: confusion matrix (rows: hand label)

| hand \ predicted | emergency_shelter | affordable_housing_development | homeownership | rental_assistance | supportive_housing | not_housing | unmapped |
|---|---|---|---|---|---|---|---|
| emergency_shelter | 0 | 0 | 1 | 0 | 0 | 0 | 0 |
| affordable_housing_development | 0 | 10 | 0 | 0 | 0 | 1 | 1 |
| homeownership | 0 | 1 | 0 | 0 | 0 | 0 | 0 |
| rental_assistance | 0 | 0 | 0 | 0 | 0 | 1 | 0 |
| supportive_housing | 4 | 1 | 0 | 0 | 1 | 1 | 0 |
| not_housing | 4 | 0 | 3 | 0 | 1 | 29 | 1 |

## random: per-label precision and recall

| Label | Support | Predicted | Precision | Recall | F1 |
|---|---|---|---|---|---|
| emergency_shelter | 1 | 11 | 0.00 | 0.00 | 0.00 |
| affordable_housing_development | 12 | 5 | 0.00 | 0.00 | 0.00 |
| homeownership | 1 | 10 | 0.00 | 0.00 | 0.00 |
| rental_assistance | 1 | 11 | 0.00 | 0.00 | 0.00 |
| supportive_housing | 7 | 10 | 0.10 | 0.14 | 0.12 |
| not_housing | 38 | 13 | 0.54 | 0.18 | 0.27 |

## random: confusion matrix (rows: hand label)

| hand \ predicted | emergency_shelter | affordable_housing_development | homeownership | rental_assistance | supportive_housing | not_housing |
|---|---|---|---|---|---|---|
| emergency_shelter | 0 | 0 | 0 | 0 | 0 | 1 |
| affordable_housing_development | 6 | 0 | 2 | 2 | 0 | 2 |
| homeownership | 0 | 0 | 0 | 0 | 0 | 1 |
| rental_assistance | 0 | 0 | 1 | 0 | 0 | 0 |
| supportive_housing | 1 | 2 | 0 | 1 | 1 | 2 |
| not_housing | 4 | 3 | 7 | 8 | 9 | 7 |
