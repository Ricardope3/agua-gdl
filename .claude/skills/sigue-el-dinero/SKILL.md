---
name: sigue-el-dinero
description: Follow public money in Jalisco's water bodies (SIAPA, CEA, SIOP, PROEPA) — who got a contract, how it was awarded, at what price, what was paid and what came of it — and write it as a finding that holds. Use it when Ricardo says «sigue el dinero», «¿quién ganó ese contrato?», «¿a quién le pagan?» or «son amigos de…», names a company, or brings a tender, a direct award, a payment list or a public work with its price.
---

# Sigue el dinero

Arguments: a company, a contract number, a work, or a body and a year.

This repo is public, so only the steps live here. Cases, company tables and findings go in the private research repo, in the round's folder.

1. **Look at what exists.** `~/agua-gdl/research/temas/dinero.md` lists the tables already on disk (payments, registers, bidders, invitations, contracts, the SAT's lists), the tool that reads each one, and where each body publishes its papers. Then search the company or the contract with `python3 ~/agua-gdl/research/tools/buscar.py`.
2. **List the papers the contract should have and mark the missing ones:** the area's request, the budget certificate, the committee's vote, the market study and its quotes, the call or the invitations, the clarification meeting, the opening act, the ruling, the award, the contract and its changes, the handover act, the payments. A missing paper is something to ask for, not yet a finding.
3. **Put the dates in one row,** with the days between them computed by code: request to invitation, invitation to award, award to signature, end of the contract to the last payment. Beside them, what the city was living and what the government announced on those same days.
4. **Put the amounts in one row,** all with IVA or all without it: the certified amount, the estimate, every offer, the contract, the payments. For a big work, every price officials have given, with its date and what it covers, beside the limit its own study sets.
5. **Look at the firm over several years and in every kind of competition,** invitations and other bodies included, before you write «only», «never» or «always». When a list misses one number, check whether it misses others too.
6. **Look for links between firms:** the same address, the same representative, contracts on the same day, two of them in one tender. Prove each link for the tender's date, not for today.
7. **Set the payments against the contract** and its item prices. A sum that matches is an inference: say how many combinations were tried.
8. **Ask who ends up paying.** A discount, a write-off or a subsidy moves the bill to another window: say which one, with the paper that says so, and how much it is per home. Announced, authorised and paid are three different things and each needs its own paper; a contract's amount is not what was paid. For what the state gave a body, look first in that body's own board minutes and audited accounts.
9. **Read the law** in its file, with its regulation: the article, the fracción and its exceptions. Most direct awards and one-bidder tenders are legal, and the finding says so.
10. **Write the innocent explanation beside each flag,** and the paper that would settle it. A figure that contradicts ours is written down, not dropped.
11. **Pin every figure and quote** in the round's `pines.tsv` before you open the next thread, and check them with `python3 ~/agua-gdl/research/tools/pines.py FOLDER`.

## What a finding may say

The document, the date, the amounts and the question. Companies as the document prints them; officials by office; never a private person (an owner, a representative, a worker), an address or a tax id. Never a crime, an intent or a friendship as fact: «comparten domicilio», not «son lo mismo»; «ganó sin competencia», not «se lo regalaron». To say that an official profited takes a record of it. An opinion is Ricardo's and is labelled as his (`.claude/rules/evidence.md`, «Patterns, not proof»).

Payment lists, registers and contracts name private people, so they stay out of git: `.claude/rules/research.md` says what goes in instead and the check to run. That check doesn't read images, PDFs or sheets: open each one that git would take.
