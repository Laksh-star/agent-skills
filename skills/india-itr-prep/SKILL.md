---
name: india-itr-prep
description: Prepare Indian income tax returns (ITR-3 or ITR-4) for individuals whose main income is professional fees with TDS, usually under presumptive taxation (section 44ADA). Use when the agent must reconcile Form 26AS, AIS/TIS, bank statements and the payer's ledger, compare with last year's filed return, compute tax and refund, and produce an accountant-style computation of income for each person before filing on the e-filing portal.
---

# India ITR prep (44ADA professionals)

Get one or more individuals ready to file: review the documents, reconcile them, compute tax and refund, and produce a computation of income per person. Filing happens on the income-tax portal with the user signed in.

> **Not tax advice.** The agent is not a Chartered Accountant. State this once when giving figures, and tell the user to have a CA verify the computation before filing, especially for anything unusual. Rates, limits and dates change every year: look them up for the year in hand.

## 0. Deadline first

Search the web for the current assessment year's dates before anything else: the original due date (ITR-1/2 vs ITR-3/4 without audit), the belated-return date under section 139(4) (normally 31 December of the assessment year) and the revised-return window. Do not rely on memory. Tell the user how many days are left and set a working cut-off about a week earlier, because the portal slows near the deadline.

## 1. Collect documents (one sub-folder per PAN)

| Document | Source | Why |
| --- | --- | --- |
| Form 26AS (Annual Tax Statement) | TRACES, via the e-filing portal | TDS/TCS credit; this governs the claim |
| AIS and TIS (PDF and JSON) | e-filing portal, AIS | Interest, dividends, refunds, other reported transactions |
| Bank statements for the financial year | User's bank | Match the payer's payments |
| Payer's ledger for the payee | The payer (client) | Fees booked vs paid; closing payable |
| Last year's filed return (JSON or full PDF) and its section 143(1) intimation | e-filing portal, View Filed Returns | Form, regime, 44ADA rate and code, refund received |
| 31 March bank balance and cash in hand | Bank statement summary; user | 44ADA financial particulars |

AIS, TIS and intimation PDFs are password-protected: PAN in lowercase followed by date of birth as DDMMYYYY (the DOB is in last year's return JSON). With poppler: `pdftotext -layout -upw <password> file.pdf -`.

Statements users export are often filtered by amount range or transaction type. Read the filter line at the top and say what it would hide.

## 2. Read Form 26AS

- For each deductor or collector, list TAN, section, amount, tax deducted, status of booking (F final, U unmatched, P provisional, Z mismatch, O overbooked), date of booking and remarks.
- Sum multi-row sections yourself and compare with the stated totals.
- Check the rate against the section code. 194JA is the 2% code (technical services); 194JB is the 10% code (professional fees). TDS at 10% under 194JA is a payer's coding slip. The credit still matches on TAN and amount, so it does not block the claim.
- A booking date months after the quarter end means the payer filed its TDS statement late. That is usually why AIS does not show the entry yet.
- TCS such as 206CL (motor vehicle purchase) is claimable credit and easy to miss. LRS entries with nil TCS are information only.

## 3. Reconcile 26AS with the bank

- Net received = gross × (1 − TDS rate). Work out the monthly gross and how many months 26AS covers.
- Match each bank credit by date, amount and the payer's name in the narration, and count payments in the year.
- Fees booked but unpaid at 31 March are a receivable (sundry debtors) and still count as income of the year when 26AS shows them.
- When two payees of the same payer are paid on the same dates but 26AS shows different month counts, read the ledger before calling it an error.

## 4. Read the payer's ledger

- Credits are fees booked (usually net of TDS), debits are payments, and the closing credit balance is the amount still payable.
- An opening debit balance cleared by a journal on 1 April means a fee was paid in the previous year but booked in this one. Check last year's return: if that fee was not in last year's income, include it now. Never count it twice.
- Months after the last booked entry are not in this year's 26AS. If the engagement ran longer, they belong to the next year when booked; take them up with the payer separately.

## 5. Read AIS and TIS

- Take savings and deposit interest, dividends and other reported income. Ignore entries marked Inactive (duplicates); TIS shows the de-duplicated figure.
- Interest on an income-tax refund is taxable in the year it is received: the refund received (AIS refund section) minus the refund determined in last year's intimation.
- AIS often lags 26AS by weeks, especially after a late-filed TDS statement. Do not wait for it. 26AS governs the TDS credit, and AIS itself says to rely on TRACES. Add a missing TDS line manually in the return.

## 6. Compare with last year's return

From the JSON, note: form (ITR-3 or ITR-4), tax regime and any Form 10-IEA opt-out, 44ADA nature-of-profession code and name, percentage of receipts declared, the head of income used in the TDS schedule, refund bank account, address, father's name, method of accounting, and anything carried forward. Keep the same code and form unless there is a reason to change. Flag typos (for example a misspelt business name) for correction, and leave deliberate choices to the user.

## 7. Compute

Use [references/tax-rules-ay2026-27.md](references/tax-rules-ay2026-27.md) as the worked reference and re-check every rate and limit for the year being filed.

1. 44ADA income: at least 50% of gross receipts, with receipts by bank and in cash shown separately. A lower percentage than last year is allowed.
2. Income from other sources: interest by bank, interest on refund.
3. Gross total income; Chapter VI-A deductions are nil under the new regime (except 80CCD(2)).
4. Total income rounded to the nearest 10 rupees (section 288A).
5. Tax under the regime that applies, rebate under 87A, cess.
6. Interest under 234A/B/C, fee under 234F for a late return.
7. Taxes paid (TDS + TCS + advance or self-assessment tax) and the refund or balance payable. The 234F fee is netted against TDS; no separate payment is needed when TDS covers it.

A belated return stays in the new regime (the default). Opting out needs Form 10-IEA before the original due date.

## 8. Choose the form

Check ITR-4 eligibility against the list in the reference file. If any condition is uncertain and the person filed ITR-3 last year, use ITR-3: it covers every case, while an ineligible ITR-4 draws a defective-return notice.

## 9. Deliverable: one computation of income per person

Write it as a document the user keeps (doc, Word or PDF), in the layout in [references/computation-template.md](references/computation-template.md). Mask bank account numbers to the last four digits and leave out Aadhaar numbers. Include the not-a-CA disclaimer at the end.

## 10. Correspondence with the payer

When something needs the payer (unpaid fees, unbooked months, a TDS correction), draft the email in full, ready to send. When revising a draft, return the full revised version, not a list of edits. Do not hold the filing for the reply unless the return truly depends on it.

## 11. Integrity and filing

- Income is reported by the person who earned it. If the facts suggest one person's fees were paid to another to split income, say plainly that this is not accurate reporting and do not prepare a return on that basis; offer the accurate route.
- Report figures as the documents show them and explain gaps; do not smooth them over.
- On the portal the user signs in, reviews the final preview, submits and e-verifies. The agent never enters passwords or OTPs. Before the user submits, check the portal's computed totals against the computation document.
- Next year: amounts received against this year's receivable are already this year's income and must not be counted again.
