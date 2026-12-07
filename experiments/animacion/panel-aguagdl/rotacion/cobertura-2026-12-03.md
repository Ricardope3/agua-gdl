# Depth pass for the rotation scene (3 Dec 2026)

Script: `guion.html` v1 (https://claude.ai/artifact/3LWG7915feLPNkqArqwUav). Figures: `web/datos/cruces.json` at commit 4f469b84 (`pipelines/cruces.py`).

## 1. What a professional adds

- **Implied claims.** A muted viewer may take away (a) that the rotation causes the reports, (b) that colonias outside the zones have water, (c) that 97 % is of all of Zapopan's reports. Answers: no line says «causa» or «por»; the footer says fewer reports doesn't mean water and that the data doesn't say who supplies each colonia; the footer gives the base (5,608 of 9,828 reports joined to a colonia).
- **Coverage.** Not checked against `research/transparency/official-contradictions.md`: the scene makes no claim about an official statement.
- **Steelman.** SIAPA's zones are where its calendar schedules cuts, so more reports there is the expected result, not a contradiction. The scene shows where reports come from; it doesn't accuse SIAPA or Zapopan.
- **Right of reply.** None needed: no body is accused.
- **Lawyer's read.** No accusing words, no companies.

## 2. Rawest material

Reports from the two lists as delivered (`web/datos/zapopan-reportes.csv`, read by `siapabot_reportes.lee()`); census by manzana (INEGI `ageb_mza_urbana_14_cpv2020`, Marco Geoestadístico 2020); elevation from CEM 3.0 per polygon; zones from SIAPA's colonia map (`web/colonias_siapa.topo.json`).

## 3. Methods

`pipelines/cruces.py --check` (in `scripts/check.sh`) checks that joined + unjoined + bulk load = each list's total and that the rotation split adds up. The build's `build.py` must assert every on-screen figure from `cruces.json` (`PROMPT.md`).

## 4. Outside proof

- Auditor, second round on `/cruces` (3 Dec): every figure reproduced; the Zapopan gap holds within one elevation range (1,576–1,700 m: 10.8 inside, 0.16 outside per 1,000) and in each channel (24/7: 4,047 inside, 49 outside; «SIAPA»: 1,152 and 104).
- Not done: a `verificador` on the final text, and a muted watch by someone outside the project.

## v2 (3 Dec 2026, Ricardo's notes)

Ricardo cut r2–r4 and the footer and set the headline «La mayoría de los reportes vienen de colonias con gran altitud». Checked: the highest third of Zapopan's population (colonias at 1,627 m or more) gives 5,009 of 5,608 reports (89.3 %). New implied claim: that altitude causes the reports; at 1,600 m or more, inside the zones 11.5 per 1,000 (142 colonias), outside 0.19 (140). Flagged once on the page (a2), with a vague-wording card (a1) and a source line like b26m's (a3); his call.
