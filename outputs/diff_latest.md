# CAISO queue diff — 2026-12-07 → 2026-12-22

| | 2026-12-07 | 2026-12-22 | Δ |
|---|---:|---:|---:|
| Active projects | 344 | 343 | -1 |
| Active MW | 102,149 | 102,049 | -100 |
| Active storage MW | 83,803 | 84,096 | +293 |
| Cluster 15 active projects | 86 | 87 | +1 |
| Cluster 15 active MW | 28,449 | 28,699 | +250 |
| Withdrawn projects (cumulative) | 1,850 | 1,852 | +2 |

## Changes (7)

| change         |   n |
|:---------------|----:|
| WITHDRAWN      |   2 |
| DELIV_CHANGE   |   2 |
| NEW            |   1 |
| IA_STATUS      |   1 |
| STORAGE_CHANGE |   1 |

## By node (withdrawals, resizes, COD slips, new requests)

| poi                   | change         |   count |   sum |
|:----------------------|:---------------|--------:|------:|
| MOSS LANDING          | STORAGE_CHANGE |       1 |  1500 |
| GATES-MIDWAY          | NEW            |       1 |   250 |
| KRAMER SUBSTATION     | WITHDRAWN      |       1 |   200 |
| VINCENT - PEARBLOSSOM | WITHDRAWN      |       1 |   150 |

## Every change

| change         | project         | poi                   | county         |   mw | detail                                  |
|:---------------|:----------------|:----------------------|:---------------|-----:|:----------------------------------------|
| DELIV_CHANGE   | WESTON STORAGE  | KRAMER SUBSTATION     | SAN BERNARDINO |  200 | tpd_group: GROUP D -> —                 |
| DELIV_CHANGE   | JUNIPER STORAGE | VINCENT - PEARBLOSSOM | LOS ANGELES    |  150 | tpd_group: GROUP D -> —                 |
| IA_STATUS      | ARGES BESS      | VACA-DIXON            | SOLANO         |  100 | ia_status: — -> EXECUTED                |
| NEW            | Airchair 1      | GATES-MIDWAY          | KERN           |  250 | ACTIVE C16                              |
| STORAGE_CHANGE | HOLMAN          | MOSS LANDING          | MONTEREY       | 1500 | storage 757 -> 1,150 MW (net unchanged) |
| WITHDRAWN      | WESTON STORAGE  | KRAMER SUBSTATION     | SAN BERNARDINO |  200 | ACTIVE -> WITHDRAWN                     |
| WITHDRAWN      | JUNIPER STORAGE | VINCENT - PEARBLOSSOM | LOS ANGELES    |  150 | ACTIVE -> WITHDRAWN                     |

_Every line above is the difference between two CAISO rows. No reason is stated because CAISO states none._