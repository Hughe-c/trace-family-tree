# trace-family-tree

A Claude skill for researching and drawing family trees from anywhere in the world. It finds the records that fit each place and period, proves one parent link at a time, and scores every link it can't prove.

![Example tree with invented people](docs/example-tree.png)

*Everyone in this example is invented.*

## What you get

- **A tree** as PNG, PDF and SVG, with confirmed, likely and possible ancestors marked by colour and line style.
- **Two scores for each unproven ancestor:** whether that one link is right, and whether the whole line down to you is right.
- **An evidence table** listing the source for each link, why it isn't confirmed, and which record would settle it.

## What it covers

Guides to records in the British Isles, the rest of Europe, the Americas and Caribbean, Africa and the Middle East, and Asia-Pacific. There are also guides to naming systems, calendars and scripts, and to families whose records were broken by enslavement, genocide, indenture, partition or adoption.

## Install

**Claude app:** download `trace-family-tree.skill` from Releases and add it as a skill, if your plan allows custom skills.

**Claude Code:** copy `skill/trace-family-tree` into `~/.claude/skills/`.

Then ask something like "Help me trace my grandmother's family from Kraków".

## Use the drawing script on its own

```bash
cd skill/trace-family-tree
python3 scripts/draw_tree.py assets/example-tree.json --out "Example tree"
```

It needs Python 3 and one of `rsvg-convert`, Chrome or CairoSVG for PNG and PDF. The data format is in `references/tree-data.md`.

To run the checks on the scoring, use `python3 -m unittest discover tests` from the top folder.

## Status and limits

This is an early version (0.1).

- The research method has been used in full on one family in western Europe. Other regions haven't been tested on a real family yet.
- Sources marked "Dec 2026" were checked that month. Sources marked with a dash come from general knowledge and need confirming.
- Scores are judgements about records, not measured odds, and they say nothing about biology. `references/evidence-and-confidence.md` explains how they work and what they leave out.
- It draws ancestors, not all the descendants of one couple.

Corrections and additions are welcome, especially from people who know the records of a region well.

## Privacy

Family trees contain other people's personal details. Don't commit your own tree data to a public fork, and don't put real relatives in issues or pull requests.

## Licence

Free for non-commercial use under the [PolyForm Noncommercial License 1.0.0](LICENSE). You can use it, change it and share it for personal family history, study, teaching, charity or public sector work. Keep the licence and the [notice](NOTICE) with any copy.

Commercial use isn't covered, including using it in a paid product or service. For that, ask for permission first by opening an issue.

This is source-available, not open source, because open source licences have to allow commercial use.

Written with Claude. This is an independent project, not affiliated with Anthropic or any archive or website it mentions.
