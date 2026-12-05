# Two findings of 4 Dec 2026: an unrecorded 2025 budget move, and the OIC's audit of a chemicals tender

Not deployed. Both come from SIAPA's own transparency files, read on 4 Dec 2026; copies and the cell-by-cell
ledger are in the private research tree (`research/transparency/verification-2026-12-04-siapa-gasto/`,
`claims.csv`). Each was turned into a transparency request to SIAPA the same day. Neither says anything about
the turbid water: no causation, here or on any page built from this.

## 1. $5.2 M left chapter 7000 between two published budget documents dated 4 July 2025

Sources: SIAPA's three published 2025 budget modifications, linked from
https://www.siapa.gob.mx/transparencia/presupuesto-de-egresos-anual-2025 (fetched 4 Dec 2026 18:51; the page
lists modifications 1–3 only):

- modification 1, `modificacion-presupuestal_1_2025-25-mar-25-pt.csv`;
- modification 2, `modificacion-presupuestal_2_2025-04-jul-25-pt.csv`;
- modification 3, `modificacion_presupuestal3_2025_26_agt_25_pt.xlsx` (and its `.csv`).

What they say:

| Chapter | Authorised 20 Dec 2024 | After mod. 1 (25 Mar 2025) | After mod. 2 («04 Julio 2025») | Mod. 3's starting column (dated 4 Jul 2025, cell C4 = 45842) |
|---|---|---|---|---|
| 3000 Servicios generales | $1,732,376,660 | $1,807,376,660 | $1,821,077,264 | $1,822,420,566.75 |
| 6000 Inversión pública | $106,321,000 | $458,321,000 | $458,321,000 | $462,179,030.12 |
| 7000 Inversiones financieras y otras provisiones | $318,179,000 | $636,753,418 | $636,753,418 | $631,552,085.13 |

Modification 3 is dated 26 Aug 2025 (its result column, cell E4 = 45895). Both 45842 and 45895 are Excel
serial dates, converted by code.

Between modification 2's result and modification 3's starting column, both dated 4 July, chapter 7000 lost
$5,201,332.87. Chapter 6000 gained $3,858,030.12 and chapter 3000 gained $1,343,302.75. The three sum to zero.
No published modification records that move.

What this shows: a budget change that none of the three published documents records. What it doesn't show:
that the move was unauthorised. The approving act may exist and simply not be published, which is why the
request asks for it.

Two more readings from the same files:

- **The March money didn't come out of chapter 7000.** Modification 1 raised 6000 by $352,000,000 and 7000 by
  $318,574,418 on the same day (mod. 1 csv, rows «6000» and «7000»).
- **Partida 632 is not obra pública proper.** Modification 3's table by partida, headed «ORIGINAL», puts
  $436,321,000 of chapter 6000's $462,179,030.12 in partida 632, «Ejecución de proyectos productivos no
  incluidos en conceptos y conceptos anteriores de este capítulo» (sic). So 94 % of the 2025 chapter-6000 money in that table
  sits in a catch-all productive-projects line, not in 6100/6200 works. What it paid for is not in any
  published document read here. This agrees with `estado-analitico.md` (line 42): «most of 2025's 6000 was concept 6300»
  on devengado.

## 2. The OIC's audit of chemicals tender SIAPA-SP-10065767-2024

Source: SIAPA's list of 2025 audits, «Auditorías internas o externas 2025»,
https://www.siapa.gob.mx/sites/default/files/auditorias_y_verificaciones_a_diciembre_2025.xlsx (linked from the
portal page of that title, fetched 4 Dec 2026). All the text below is in its row 21: auditor «Órgano Interno de
Control», opened with oficio OIC/0132/2025 (25 Aug 2025), closed with OIC/170/25 (30 Oct 2025), on the 2024
file of the public tender SIAPA-SP-10065767-2024 for chemicals.

These are the OIC's findings as SIAPA's own list reports them; say «según el Órgano Interno de Control» on any
card:

- **Lab results below the minimum, recorded as compliant.** For one bidder, «Los resultados de concentración
  de aluminio (5.930% y 5.820%) no cumplen con el mínimo requerido de 6.1%», and yet «se asentó indebidamente
  que “sí cumple”».
- **Late delivery, no penalty located.** A supplier's last delivery of «Polímero Coagulante Base Policloruro»
  came on 28 Nov 2024, after the 15 Nov deadline, and «No se localizó documentación que acreditara ampliación
  de plazo ni aplicación de sanciones».
- **Paid in full anyway.** «se verificó en SAP que se efectuaron los pagos por el 100% del monto contratado
  ($4,848,800.00 IVA incluido)».

What this doesn't show: that an out-of-specification product was delivered or reached the water (the
aluminium finding is about a bid's lab analysis), or anything about the turbid water. The companies are named
in the list; leave them out of any public copy unless Ricardo decides otherwise.
