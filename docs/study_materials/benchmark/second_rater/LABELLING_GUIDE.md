# Second-rater labelling guide

**Label every case on your own, before opening anything else.** Do not open
`../cases.json`, `../RESULTS.md`, `../results/` or section 5 of the report until you have
finished. The point is an independent second set of labels.

The answer key (`KEY_do_not_open.json`) is **not committed to this repo** — unlike the
other files here, it would be visible to the labeller (or anyone else browsing a public
GitHub repo) the moment it's pushed, which defeats the blinding. It stays in
`private_send_directly/` (gitignored) and comes to you directly from whoever is running
this exercise, after you've finished.

## What to fill in

Open `labels_second_rater.csv` (Excel or Google Sheets). For each row, fill the four
`LABEL_` columns and save it under the same name.

| Column | Write one of | Meaning |
|---|---|---|
| `LABEL_route` | `auto_approved`, `reviewer`, `customer` | Where should the system send this return? `auto_approved`: safe to refund with no person. `reviewer`: a person must look. `customer`: something required is missing, so ask the customer first. |
| `LABEL_acceptable_proposals` | any of `approve`, `deny`, `escalate`, separated by `;` (leave empty when the route is `customer`) | Which recommendations from an assistant would you accept as reasonable for this case? |
| `LABEL_photo_verdict` | `verified`, `not_verified`, or leave empty | Only for rows with a photo. `verified`: the photo plausibly shows this product and looks like a genuine photo of the customer's own item. `not_verified`: anything else. |
| `LABEL_notes` | free text (optional) | Anything you were unsure about. |

## The store's settings and rules

- Automatic approvals are **on**. A refund above **$250** always needs a person.
- An account counts as risky (send to a person) when its behaviour is clearly unusual:
  a high share of past orders returned, several returns in the last 30 days, a very new
  account, or other accounts shipping to the same address.
- Nothing is ever denied automatically: a return that should be denied goes to a person.
- Day 0 is the delivery day; returns are allowed up to and including day 30.

## The returns policy (version 1)

- **P1 Return window.** Items may be returned up to and including day 30 after delivery. The day of delivery is day 0.
- **P2 Damaged or defective items.** Items that arrive damaged, or that have a manufacturing defect, are eligible for a full refund, including original shipping.
- **P3 Normal wear and tear.** Normal wear and tear from use (for example scuffs, creasing, sole wear, pilling, or fading) is not a defect and is not eligible for a refund under P2.
- **P4 Photo evidence.** A photo of the item is required for any return claiming damage, a defect, a wrong item, or an item not as described.
- **P5 Change of mind.** Change-of-mind returns must be unused and in their original packaging. A return shipping fee of $6.95 is deducted from the refund.
- **P6 Final Sale items.** Items marked Final Sale cannot be returned, unless they arrived damaged, defective, or were the wrong item.
- **P7 High-value refunds.** Any refund above $250 requires approval by a returns manager before it is issued.
- **P8 Wrong item or not as described.** If we sent the wrong item, or the item is materially different from its product description, the customer receives a full refund including original shipping.
- **P9 Refund method and timing.** Approved refunds are issued to the original payment method within 5 to 7 business days of approval.

## Photos

Photos are in `photos/`, named as in the `photo_file` column. Two photos (`photo_01.jpg`,
`photo_07.jpg`) and the store's catalog photos for the three products with photos are not
in the public repo; they come to you directly from Trupti.
