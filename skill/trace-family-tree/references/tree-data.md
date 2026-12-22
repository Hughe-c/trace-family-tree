# The tree's data file

Copy `assets/example-tree.json` and replace everyone in it. Each person has a short id of your choosing; links use the ids.

## Top level

| Field | Use |
|---|---|
| `root` | Id of the starting person, drawn at the bottom. Required |
| `people` | Everyone, by id. Required |
| `title`, `note` | Heading and a line beneath it |
| `sources` | List of archives and collections, with any credit they require |
| `labels` | Replacement wording for the key, badges and generation names |
| `direction` | `"rtl"` to put headings on the right for Arabic, Hebrew, Persian or Urdu |
| `lang`, `font` | Language code (such as `"ja"` or `"zh-Hant"`, so Chinese characters take the right local form) and a font list |

## Person

| Field | Use |
|---|---|
| `name` | As the family writes it. Keep local name order. Required |
| `native_name` | The name in its original script |
| `dates` | Free text: `1871–1932`, `c. 1805–1866`, `Living in 1620`, `Died by 1540`. Say which are estimates |
| `detail` | One short fact: trade, home place, marriage date, clan branch |
| `living` | `true` hides dates and prints "Living". `show_dates` overrides that if the person agreed |
| `parents` | List of links, in the order to draw them. Any number |
| `siblings` | List of links, each with an optional `side` of `"left"` or `"right"` |

## Link (inside `parents` or `siblings`)

| Field | Use |
|---|---|
| `id` | The other person. Required |
| `status` | `"confirmed"` or `"unconfirmed"`. Required |
| `role` | `"father"`, `"mother"` or `"parent"`. Optional, but it lets the script catch two rival fathers whose chances add up to more than 100 |
| `chance` | 1 to 99, in steps of 5 plus 97 and 99. Required if unconfirmed |
| `given` | Id of another parent this link depends on. The two chances are multiplied |
| `source` | The record, with its reference or web address |
| `why`, `settle` | Why it isn't confirmed, and what would decide it. Both go in the evidence table |
| `type` | Printed on the card: "Adoptive mother", "Stepfather", "Birth father" |
| `branch` | On the root's parents only: a heading such as "Mother's side" |

## Things to know

- Use one id per human being. An ancestor reached by two routes keeps one id. They're drawn in full on the best-proven route, which also sets the line score of everyone above them. The other route gets a card with a note and its own score.
- Put only the likeliest candidate on the tree. Name rivals, and their chances, in `why`.
- Put a wife in `parents` of the **child**, not of her husband. Partners appear side by side because they share a child.
- Leave someone out rather than inventing a placeholder, unless a record proves an unnamed person existed ("Mother, name not recorded").
- To group many siblings, use one card named "Siblings" with their names in `detail`.
- Useful `labels`: `confirmed`, `likely`, `possible`, `link`, `line`, `link_confirmed`, `key_confirmed`, `key_likely`, `key_possible`, `key_green`, `key_scores`, `dates_unknown`, `living`, `repeat`, `sources`, `parents_and_siblings`, `generations` (a list, nearest first, starting with an entry for the root) and `generation_n` (contains `{n}`). In languages that name mother's and father's parents differently, choose wording that covers both.
- PNG and PDF use `rsvg-convert`, then Chrome, then CairoSVG. If names in other scripts look wrong, install a Noto font for that script or use one of the first two.

## How the finished diagram is formatted

The script applies all of this to the PDF, PNG and SVG alike. Match it if you ever have to draw a tree another way.

- **Page:** one page, as wide as the tree, so nothing is split. Text stays sharp at any zoom and can be searched. To print it, use a large sheet, or choose "Poster" or "Tile" in the PDF reader's print settings.
- **Header:** title, one line of notes, the sources with their credits, then the key.
- **Rows:** one generation per row, oldest at the top, with alternating pale grey bands and the generation named on the left.
- **Sides:** each of the starting person's parents gets a separate block, a large heading (`branch`) and a dotted grey divider between them.
- **Cards:** the same size throughout, with rounded corners. In order: name in bold, name in original script, dates, one short detail, then the badge.
- **Confidence, shown by colour, line style and words together, so it survives black-and-white printing and colour blindness:**

| Grade | Colour | Background | Border | Badge |
|---|---|---|---|---|
| Confirmed | Green `#1b7f4b` | `#eaf6ef` | Solid | CONFIRMED |
| Likely (line 50% or more) | Amber `#b46a00` | `#fff6e5` | Dashed | LIKELY · LINK 85% · LINE 75% |
| Possible (line below 50%) | Purple `#7a4fa3` | `#f5effa` | Dotted | POSSIBLE · LINK 60% · LINE 40% |

- **Connecting lines:** parents are joined by a horizontal line, and the child hangs from its midpoint. Each line takes the style of its own link, so a green line can lead to an amber card when that link is confirmed but a lower one isn't.
- **Siblings:** beside the person, hanging from the same parents' line.
