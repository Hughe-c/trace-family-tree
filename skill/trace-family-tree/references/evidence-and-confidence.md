# Evidence and confidence

## What each kind of evidence is worth

| Evidence | Typical weight |
|---|---|
| Record made at the time that names the parent (birth, marriage, court, household register) | Strong. Can confirm a link if the identity is secure |
| First-hand family knowledge (a grandchild naming a grandparent) | Strong for two or three generations. Check spellings, dates and birth order |
| Lineage book or recited genealogy kept by its proper keeper | Strong for recent generations. Weaker near a famous or legendary founder |
| Contemporary official or published account (service file, obituary, gazette) | Good, though details of parents are often supplied second-hand |
| Printed genealogy that cites documents you haven't seen | One source. Good leads, seldom proof |
| Census or list showing people in one household | Good for grouping. Many don't state relationships |
| Same name, age, trade and place, but nothing naming the relationship | Circumstantial. Depends on how thoroughly rivals were ruled out |
| Online tree, hint or index entry alone | Lead only |
| Shared surname | Nothing by itself |

Ask who supplied the information, when, and whether they had a reason to change it. Ages rise and fall in censuses, marriages hide a pregnancy, nobility claims stretch back, and minorities were recorded under the majority's religion or name.

## When a link can be called confirmed

Either:

1. a record or first-hand knowledge names the relationship, **and** the person in that record is securely the person on the tree; or
2. there is no naming record, but at least two independent sources point the same way, rivals were looked for and ruled out, nothing contradicts it, and the obvious records have been checked. Write the reasoning in `source`.

A high score isn't a substitute for these tests. A single book can be 97% likely to be right and still be unconfirmed, because nobody has checked it.

## How the two scores are worked out

- **Link** is your judgement: the chance that this person is the right parent of the card below, **taking the card below as right**. Judge each step on its own and don't lower it for doubts further down, or they'll be counted twice.
- **Line** is calculated: every link down to the starting person, multiplied. A confirmed link counts as 100%.
- A line of 50% or more is Likely. Below 50% is Possible.
- Calculated scores can fall between the steps of 5. That comes from the multiplication, not from extra precision.

## Setting a score

Use steps of 5, plus 97 and 99 for one small remaining gap. Nobody can judge 82 against 84.


| Chance | Meaning |
|---|---|
| 95, 97 or 99 | One small gap. Everything fits and rivals are excluded |
| 85 to 90 | Strong fit on several points; no record states it, or it comes from one good secondary source |
| 65 to 80 | More likely than not, with a real alternative or missing record |
| 40 to 60 | Could go either way; dates or places strain |
| Below 40 | A weak lead. Usually leave it off the tree and keep it in the notes |

Move the score for:

- **Up:** unusual names, repeated trade or address, witnesses who are relatives, naming patterns that fit local custom, ages that agree across records.
- **Down:** common names, many namesakes, impossible or tight ages, a gap longer than a generation, a parish with lost years, a jump in social status, a source with a motive.

Check every generation for sense: a mother aged roughly 15 to 48, a father alive nine months before the birth, and about 25 to 35 years between generations. A 60-year gap between a father's marriage and a son's probably means a missing generation.

## Doubt that is shared

Most second parents depend on the first. Suppose a baptism names "Karl and Anna", and Anna is taken to be Anna Weber because a Karl of that surname married her. If Karl is the wrong Karl, Anna Weber is wrong too. Give Anna the chance that she's right **if Karl is right**, and add `"given": "karl"`. With Karl at 85 and Anna at 95 given Karl, her link is 81.

The same applies to anything resting on one record. If two parents are both named only on one uncertain baptism, neither can be surer than that baptism.

## Rival candidates

Rivals share 100% between them, along with the chance that it was somebody else. If one man is 70, the others together can be 30 at most. Put the likeliest on the tree and name the rest in `why`.

## What the scores don't show

Tell the person whichever of these matter for their tree.

- **Confirmed isn't certain.** Records can be wrong or read wrongly. If every confirmed link were really 99% sure, seven in a row would be about 93%.
- **They're about documents and family knowledge, not biology.** An unrecorded birth father won't show up. Neither will an adoption nobody mentioned.
- **A missed generation looks worse than it is.** If a grandfather has been taken for a father, the line score drops, yet he may still be an ancestor one step further back. Say so in `why`.
- **Links that rest on one source rise and fall together.** If a lineage book is sound, most of its links are, so multiplying many of them can make the line look too weak. If it's unsound, the whole run goes. Say which links depend on it.
- **Two routes to one ancestor aren't combined.** Each card shows its own route. The chance that they're an ancestor by at least one route is at least as high as the better score.

## For every unconfirmed link, record

- **Why:** the specific gap. "Two men of this name in the parish", not "needs more research".
- **Settle:** the one record that would decide it, and where it's held.

## Worked example (invented)

Tomás Rivera's 1902 marriage names his father as José Rivera, a muleteer. Three men called José Rivera had sons called Tomás baptised in the right years.

- One son died in 1881, so he's out.
- One father was a merchant in another parish. That's unlikely but not impossible.
- The third was a muleteer, living in the same hamlet as Tomás's marriage witnesses.

Score 90. Why: the merchant's son isn't fully excluded. Settle: the marriage licence file, which should give Tomás's place of baptism.
