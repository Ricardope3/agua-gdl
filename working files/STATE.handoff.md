# Agua GDL: state

As of 26 Nov 2026, `main` at `289111fb`; Research `main`: `da28db2`.

## Now

- **Code and conventions:** `~/agua-gdl/AGENTS.md`, `.claude/rules/`, runbooks in `docs/`.
- **Site:** [aguagdl.com](https://aguagdl.com); aguagdl.com.mx and www 301 there.
- **API and bot:** Fly `agua-gdl-api` at `api.aguagdl.com` (DNS-only). Telegram @AvisoAguaGDLbot. WhatsApp banned by Meta on 15 Oct: code off without `WA_*`; don't route around it with new Meta accounts. Neon Postgres Free.
- **Data:** `api/data/rotation.json` (checked 3 Nov, `end` 2027-03-31 assumed); the rest: `.claude/rules/`.
- **Notes repo:** this file; `log/`; `topics/`; `artifacts.md`; `transparencia/`, `projects/`, `reports/`, `research/`.

## Open

1. **API deploy:** reminder fix awaits Fly; animation CI blocked. Resume `fix-animation-copy-guards`; log 26 Nov.
2. **PNT:** `research/transparency/AGENT-CONTEXT.md`; status from section D; to-do: `artifacts.md`. R2–R8, R11–R16, R18–R32 filed; R17 dropped; garante terms missed: R1, R4, R9–R12. CEA 285: no appeal (R27 evidence). **Ricardo: R22 vs UT/2360; R10 «Detalle de Mi Queja»; «Seguimiento» 1187, 4984, 285; «Notificaciones» R4, R11, R12. Org A stale (/login); PALTI 415 (log 23 Nov).** WORKING-RULES, check_records.py uncommitted (log 25–26 Nov). F15, F49–F66 bar F52 (F65 stale text) due 1–2 Dec; F67–F70 due 3 Dec. F71, F73–F75 filed 24 Nov (F75 answer 7 Dec); F76–F88 bar F79 logged 24 Nov, no acuses (due 7 Dec; federal 23 Dec). **F36 answered, notified 19 Nov 18:44 (negativa por inexistencia, no Comité): appeal by 10 Dec, decide with CONAGUA 276526/F21A (2 Dec).** export Fri 27. OPD Salud 187 rescored, uncommitted; appeal? 8 Dec. §48 checks await plazos.json cea-305/306 pins. **Termoeléctrica:** due 2–3, 18 Dec; lawyer q70 21 Dec; F79 on T4, 25 Nov. **F90–F95** ready.
3. **IMEPLAN licence** for `sigmetro` layers (`log/2026-10.md`); no `siapa_kml/` on the site until then. /capas: menu entry or links?
4. **/promesas** still opens «nos oponemos…» (25 Oct: reframe?). Landing auto-scroll: unresolved (`vetos.md`).
5. **Votómetro** postponed: worktree `votometro`, rows unchecked, late replies to `votometro/fuente.json`.
6. **`promesas.py --check`:** «Incumplida»'s two sources are counted by `medio` and include the promise's own document; no right of reply.
7. **Monitoring:** no `HEARTBEAT_URL` on Fly, no uptime check.
8. **DNS (dig, 2 Nov):** aguagdl.com DMARC `p=none`, SPF `~all`, no CAA; aguagdl.com.mx: no SPF, DMARC or MX.
9. **Accounts:** 2FA everywhere; no second maintainer; no Neon backups; /privacidad shows Ricardo's home address; no lawyer review.
10. **Repo:** Dependabot #1, #2 open; CSP keeps `'unsafe-inline'`; Docker images by tag; Claude trailers on four old commits.
11. **Report form:** no Turnstile.
12. **Content:** /contamina's non-Nestlé RETC figures still need SEMARNAT checks; REUDAC «Sí» unchecked (PDF: Ricardo's OK); /contamina-nestle live, 4 RETC rows «en revisión»; INE licence unverified; leads: log 25, 27 Oct, 3, 24 Nov. DG-135 old deploy: log 24 Nov.
13. **Comms:** efficacy per ask, plain language, share cards.
14. **Red del agua:** republish artifact and poster (22 Oct fix); not on the site.
15. **Ricardo, to do:** the [Agua GDL board](https://claude.ai/artifact/NGttXXmBMmbtqX5MLYJ8QS) (db «tickets») and the [cisternas board](https://claude.ai/artifact/Rn3HytzTCBeH6rwDXrYhWn) (db «avance»).
16. **Next:** «¿Me toca descuento?» before 15 Dec.
17. **Data calls:** LOS PINOS has no outline; two-day blocks vs REPORTAR; leftovers: log 21, 25 Oct.
18. **Sweeps:** last 24 Nov (`f2ed6e25`, live); calls in `research/social-evidence/2026-11-24-barrido/README.md`. Unread leads: log 23 Nov (afternoon). /noticias lede still «4 de noviembre».
19. **SEO:** `reports/seo-audit-2026-11-07/ACTION-PLAN.md` items 1, 2, 9, 11, 12. Ricardo: Search Console, Bing; llms.txt «sin verificar».
20. **Security audit (8 Nov):** fixes on branch `security-fixes` (unmerged, unpushed) with /privacidad and /reportes copy: Ricardo reads, pushes, deploys. `~/security-audit-skill/agua-gdl/run-1/`; clean-up: log.
21. **Jaramillo, defensadelagua.org** (log 9 Nov): /datos and four more ideas; email the author: Ricardo.
22. **Projects** (`projects/proyectos-futuros.md`): sampling `muestreo-agua.md`, go, tier (§9); reports vs calendar `research/reportes-vs-calendario/`, 6 data calls: Ricardo.
23. **Carousels:** 23 on `carrusel-instagram`, 24 on `carrusel-nestle` (`050c28e5`), unpushed; 24 unreviewed (log 25 Nov). Ricardo posts.
24. **No cuadra:** F89 due 7 Dec; blur README uncommitted, film unreviewed: log. Pick a /nocuadra-pN: log 25 Nov.

## Upcoming

- **Legal terms:** `python3 scripts/plazos.py` (overdue blocks commits). Appeals on 12–18 Nov answers 2–8 Dec. **15 Dec:** bill discount ends. **13 Dec – 21 Jan:** local precampaigns; vote 6 Jun 2027.
- **January 2027:** requests on the 11 Oct investigations.
- **31 Mar 2027:** rotation `end`; if SIAPA extends, update it, regenerate calendars, deploy before. **30 Apr 2027:** the purge deletes every subscriber.
- **14 Oct 2027:** aguagdl.com renews (confirm auto-renew). Neon hours: check monthly.

## Rules (beyond AGENTS.md)

- Start: read this, `git log`, `scripts/check.sh`; ask Ricardo what he did since.
- Commit to `~/agua-gdl` as `soporte@aguagdl.com`, no Co-Authored-By trailer; work in `~/agua-gdl/.claude/worktrees/`; push only on Ricardo's «push»; he deploys Fly. Stage and commit in one command when others are committing.
- This repo: same identity and no trailer; edit STATE.md in place (≤ 6 KB, no dated sections; `.githooks` enforce all four); session notes go to `log/YYYY-MM.md`; commit and push after editing.
- Terse; label single-source numbers.
- Check research against the articles before relaying it; quote the rotation page (Gobierno de Jalisco) verbatim («por máximo un día», «No serán cortes totales»).
- Settled by Ricardo, don't re-raise: /noticias `#dobleplaza` wording; no colonia elevation for visitors.
- More: `topics/lessons.md`, `topics/working-with-ricardo.md`.
