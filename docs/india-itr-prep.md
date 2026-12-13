<div align="center">

<p>
  <a href="../README.md"><strong>← Back to Agent Skills</strong></a> &nbsp;·&nbsp;
  <a href="../skills/india-itr-prep/SKILL.md"><strong>View SKILL.md</strong></a>
</p>

# `india-itr-prep`

*Turns a folder of Form 26AS, AIS/TIS, bank statements, a payer's ledger and last year's return into a reconciled, accountant-style computation of income for each person, ready to file.*

</div>

---

> [!WARNING]
> **Not tax advice. Not a Chartered Accountant.** This skill helps an agent organise documents, reconcile figures and draft a computation. It does not replace a qualified professional. Tax law, slabs, rebates, fees and due dates change every year, and the worked figures here are for AY 2026-27 only. **Have a CA verify the computation before you file**, and treat anything the agent says about eligibility, forms or deadlines as something to confirm on the income-tax portal. You remain responsible for what you file and verify.

## Origin

Built while preparing two belated AY 2026-27 returns for one household: two professionals paid by the same client, with 10% TDS that the client reported months late. The late TDS statement meant AIS did not show the credit that Form 26AS did, the client's ledger booked a prior-year fee in the current year, and one person's 26AS showed a month more than expected. Working through those, and comparing against the previous year's filed returns, produced this checklist.

## What It Does

- Collects the right documents per PAN and opens the password-protected AIS, TIS and intimation PDFs.
- Reconciles 26AS against bank credits and the payer's ledger: months booked, paid and payable; prior-year overlaps; section-code slips (194JA vs 194JB).
- Pulls other income from AIS/TIS (interest, refund interest), drops duplicates, and handles AIS lagging 26AS.
- Compares with last year's return (form, regime, 44ADA code and rate, head of income) and computes tax, rebate, late fee and refund.
- Produces one computation-of-income document per person and drafts any email the payer needs, in full.

## What Was Tested

A real AY 2026-27 case for two individuals (one ITR-4, one ITR-3, both 44ADA under the new regime): Form 26AS, AIS and TIS (PDF and JSON), the payer's ledgers, filtered bank statements, 31 March balance summaries, and the prior year's filed return JSON and section 143(1) intimation. Both computations reconciled to the rupee against 26AS, the ledgers and the bank credits. Portal filing and e-verification are left to the users.

## Known Limits

- India only; resident individuals whose income is mainly professional fees with TDS, plus interest. Not built for capital gains beyond small 112A gains, salary-led returns, house property, foreign assets or income, audit cases, or old-regime deduction planning.
- Year-specific figures live in `references/tax-rules-ay2026-27.md` and go stale. The skill tells the agent to look up the current year's dates and rates; check them yourself too.
- Needs a PDF text tool that can open protected files (for example `pdftotext` from poppler) and web search for current dates.
- The agent never enters portal passwords or OTPs; the user signs in, submits and e-verifies.
- Will not prepare a return that reports one person's earned income as another's.

## Status

- **Last verified:** 2026-12-13
- **Verified against:** AY 2026-27 documents for two individuals (ITR-3 and ITR-4, section 44ADA, new regime)
- **Hosts:** agent-agnostic

## Use This Skill

```bash
npx skills add Laksh-star/agent-skills
```
