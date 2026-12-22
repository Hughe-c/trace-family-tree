---
name: trace-family-tree
description: Research and draw a family tree for a family from anywhere in the world. Finds the right records for each country, community and period, proves each parent link, gives every unproven link a confidence score with the reason, and draws the tree as an image and PDF with an evidence table. Use for family trees, ancestors, genealogy, family history, tracing roots or lineage, finding where a family came from, checking whether an ancestor is right, extending or redrawing an existing tree, or reading birth, marriage, death, parish, census, clan or lineage records, in any country or language, even if the person gives only one name.
license: PolyForm-Noncommercial-1.0.0. Terms in LICENSE
---

# Trace a family tree

Work backwards from living memory, one proven link at a time, using the records that fit where and when each person lived. Then draw the result so anyone can see what is known, what is likely and what is a guess.

People will treat the finished tree as true and pass it on. A smaller honest tree is worth more than a large one with a wrong ancestor in it, because everyone above a wrong link is wrong too.

## What to read, and when

| File | Read it when |
|---|---|
| `references/british-isles.md` | England, Wales, Scotland, Ireland, Northern Ireland |
| `references/western-southern-europe.md` | France, Low Countries, Germany, Austria, Switzerland, Italy, Iberia, Greece |
| `references/nordic-eastern-europe.md` | Nordic countries, Baltics, Poland, Czechia, Slovakia, Hungary, Balkans, Ukraine, Russia |
| `references/americas-caribbean.md` | USA, Canada, Latin America, Caribbean |
| `references/africa-middle-east.md` | Africa, Turkey, the Arab world, Iran, Israel |
| `references/asia-pacific.md` | South, East and Southeast Asia, Australia, New Zealand, Pacific |
| `references/disrupted-histories.md` | Enslavement, genocide, forced removal, indenture, partition, displacement, adoption; also Jewish, Roma and Indigenous families |
| `references/names-dates-scripts.md` | Any naming system, calendar or script you or the person may misread |
| `references/evidence-and-confidence.md` | Before giving any score, and before calling a link confirmed |
| `references/tree-data.md` | Before writing the tree's data file |

Read only what the family needs. Most families need two or more regions.

## 1. Start with the person, not the search box

- Look for an existing tree, notes or earlier work first, and update that rather than starting again.
- Begin with what they give, even one name. Do a first search, then ask for the one or two facts that would help most: a grandparent's full name, a maiden or clan name, a town, a faith community, a trade, a date of migration.
- Ask what languages and scripts the family used, and whether relatives hold papers, photographs, a family book, prayer book, grave inscriptions or recordings. In many places these matter more than any website.
- Suggest recording older relatives soon. Oral history can be the main source, and it can't be recovered later.
- Agree what "mother's side" or "father's side" means and name each line by a grandparent. "The paternal side" of someone's mother is easy to misread, and hours can go into the wrong line.
- Agree which kinds of parent to show: birth, adoptive, step, donor. Follow the family's own view of who counts.

Don't guess background from a surname, a face or a place. Ask, or let the records show it.

## 2. Make a source plan for each place

Borders, languages and faiths change, so plan by **place and date**, not by today's country.

1. Pin down the exact place: village, parish, ward, clan seat. "From Poland" or "from India" is rarely enough to search on. Records made where a migrant arrived (marriage, naturalisation, passenger list, obituary, gravestone) are the usual way to learn the home village.
2. Work out who ruled it, and who kept records, at that date: state, church, mosque, synagogue, temple, clan, colonial office, landowner, army.
3. Read the matching reference file, then search the web for the current state of each source. Archives move, merge, add paywalls and release new years, so treat the guides as a starting point. A source marked "Dec 2026" was checked then; confirm the rest before relying on them.
4. If the country isn't covered, open the FamilySearch Research Wiki page for it (`https://www.familysearch.org/en/wiki/` then the country name followed by `_Genealogy`, and `https://www.familysearch.org/wiki/en/Online_Genealogy_Records_by_Location`). Then look for the national archive, the national library, a genealogical society, and digitised newspapers.
5. Tell the person in a few lines which sources you'll use, what's free, and where the records are likely to run out.

## 3. Prove one link at a time

For each person, find the record that names their parents. Which record that is depends on the place: a civil marriage in much of Europe, a baptism with godparents in Latin America, a household register in East Asia, a lineage book in a Chinese or Korean clan, a recited genealogy in much of Africa and the Pacific.

1. **Find the naming record.** Marriages are often the best bridge, because many name both sets of parents.
2. **Find the birth or its equivalent** that fits the age, place, parents and occupation.
3. **Find the death or burial.** It checks the birth year and rules out namesakes who died young.
4. **Look for rivals.** List everyone of the same name, place and period, and rule each out by age, early death, spouse, father, trade or address. Write down who was ruled out and why. If you haven't looked for rivals, the link isn't confirmed.
5. **Use the household and the street.** The same address, witnesses, godparents, landlord, regiment or grave plot can tie records together when names can't.
6. **Read the original.** Indexes and scanned text misread names and digits. Check dates on the page image, and say when you've only seen an index.

Online trees and hint systems are leads, never proof. Several trees that agree may all be copies of one mistake. A printed genealogy counts as one source, however many documents it cites, until someone has seen those documents.

When two sources clash, show both and say which you trust and why. When the person corrects you, fix it everywhere: data file, notes, tree and anything concluded from it.

## 4. Score every link

Read `references/evidence-and-confidence.md` first. In short:

- **Confirmed:** a record names the relationship and the identity is secure, or the family knows it first-hand.
- **Unconfirmed:** give a chance from 1 to 99, the reason it isn't confirmed, and the record that would settle it.
- **Link and line are different.** Link is whether this one relationship is right. Line is whether every link down to the starting person is right. Small doubts multiply: ten links at 97% make a line of about 74%.
- **Watch for shared doubt.** If a mother is known only because the father has been identified, her chance can't be higher than his. Record that with `given`, and the script does the multiplication.
- **Use steps of 5,** plus 97 and 99. Scores are judgements about records, not measured odds or biology. Say so.
- **Rivals share 100%.** Put the likeliest on the tree and name the others in the reason.

Keep "not found" separate from "not searched". They mean very different things to whoever carries on.

## 5. Draw the tree

Keep the people in a JSON file and let the script do the drawing. Editing drawing code by hand is how a wife ends up drawn as a mother.

```bash
python3 scripts/draw_tree.py tree.json --check                  # check the data and list the scores
python3 scripts/draw_tree.py tree.json --out "Family tree v1"   # SVG, PNG, PDF and evidence table
```

`references/tree-data.md` explains the file and `assets/example-tree.json` is a working example with invented people. The script handles any script or writing direction, one to several parents, adoptive and step links, siblings, and ancestors who appear twice through cousin marriage. Translate its wording with `labels` when the family reads another language.

- Draw once there are three generations, then update the same data file. Raise the version number each time and keep the old files.
- Fix every warning, or decide knowingly to leave it.
- **Look at the image before sending it.** Zoom into each branch and check that children join the right parents, in-laws aren't shown as blood siblings, text fits, and names in other scripts aren't boxes.
- Send the PNG for reading on a phone and the PDF for zooming or printing. Both use one fixed format, set out at the end of `references/tree-data.md`. Keep to it so every version of a tree looks the same.
- Give each of the starting person's parents a `branch` heading, so the two sides are labelled and divided.

It draws ancestors. For all the descendants of one couple, say that needs a different layout.

## 6. Report back

- Lead with what was found, then how sure it is, then what's still open.
- Keep it short and link the key records so the person can check them. Add human detail when a record supports it: a trade, an address, a voyage.
- State painful findings plainly and gently: an infant death, enslavement, an unexpected parent. If one touches a living person, tell the person who asked before it goes on a tree.
- End with the one step that would help most: a certificate to order, a relative to ask, an archive to write to.

## Care and permission

- **Living people:** names and relationships only, and only within the person's own family. Don't add birth dates, addresses or contact details unless they supply them and want them shown. Mark them `"living": true`. Never assume someone has died; ask. Don't build a tree of someone else's living family for a stranger.
- **Sensitive details:** record faith, caste, tribe, ethnicity, health or legitimacy only when a record or the family states it and it helps prove a link. Never infer them.
- **Community rules:** some genealogies belong to a clan, iwi, nation or lineage keeper, and some names of the dead aren't shown or spoken. Ask what is appropriate before publishing.
- **DNA:** it can support a paper link but rarely names an ancestor on its own. Never ask for raw data, and warn that a test can reveal unexpected relatives.
- **Websites:** respect terms, paywalls and access limits. If an archive needs terms accepted, a login, a payment or a "not a robot" check, ask the person. If a site refuses access, leave it, note it as not searched, and look for the same record elsewhere.
- **Copyright and credit:** note each archive's reuse terms and credit it on the tree when required.
- **Claims:** a shared surname, coat of arms or home town doesn't show kinship with a famous or noble family. Say what would.
