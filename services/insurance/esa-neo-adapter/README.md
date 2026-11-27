# ESA NEO Adapter

Adapter for the ESA NEOCC Risk List (`esa_risk_list`). Fetches the pipe-delimited text file and exposes it as normalised JSON at `GET /risk-list`.

## Upstream source
- **URL:** `https://neo.ssa.esa.int/PSDB-portlet/download?file=esa_risk_list`
- **Format:** Plain text, pipe-delimited (`|`), updated daily.

## Sample upstream response (table)

| Object (Num/des. Name) | Diameter (m) | Est. (`*=Y`) | VI Max Date/Time | IP max | PS max | TS | Vel (km/s) | Years | IP cum | PS cum |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2023VD3 | 14 | `*` | 2034-11-08 17:08 | 2.35E-3 | -2.67 | 0 | 21.01 | 2034-2039 | 2.35E-3 | -2.67 |
| 2008JL3 | 30 | `*` | 2027-05-01 09:05 | 1.49E-4 | -2.73 | 0 | 14.01 | 2027-2122 | 1.61E-4 | -2.73 |
| 1979XB | 500 | `*` | 2056-12-12 21:38 | 2.34E-7 | -2.82 | 0 | 27.54 | 2056-2113 | 7.34E-7 | -2.70 |
| 2000SG344 | 40 | `*` | 2071-09-16 00:54 | 8.95E-4 | -3.18 | 0 | 11.27 | 2069-2122 | 2.82E-3 | -2.77 |

## Sample upstram response (raw)
```text
Last Update: 2026-03-05 17:37 UTC
           Object             |    Diameter    |             VI Max                                   |          VIs                  |
Num/des.           Name       |   m  |   *=Y   |      Date/Time   |  IP max  | PS max |TS  | Vel km/s | Years     | IP cum   | PS cum |
AAAAAAAAAAAA AAAAAAAAAAAAAAAA | NNNN |    A    | YYYY-MM-DD HH:MM | EEEEEEEE | NNN.NN | NN |  NNN.NN  | YYYY-YYYY | EEEEEEEE | NNN.NN |
2023VD3                       |   14 |    *    | 2034-11-08 17:08 |  2.35E-3 |  -2.67 |  0 |   21.01  | 2034-2039 |  2.35E-3 |  -2.67 |
2008JL3                       |   30 |    *    | 2027-05-01 09:05 |  1.49E-4 |  -2.73 |  0 |   14.01  | 2027-2122 |  1.61E-4 |  -2.73 |
1979XB                        |  500 |    *    | 2056-12-12 21:38 |  2.34E-7 |  -2.82 |  0 |   27.54  | 2056-2113 |  7.34E-7 |  -2.70 |
2000SG344                     |   40 |    *    | 2071-09-16 00:54 |  8.95E-4 |  -3.18 |  0 |   11.27  | 2069-2122 |  2.82E-3 |  -2.77 |
```



