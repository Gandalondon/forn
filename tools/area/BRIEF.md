# Forn writer brief (nightly area run, 2 Dec 2026)

Forn is an Android app: at 9pm it tells a Londoner up to five bits of hidden history about places they walked past that day, one card each. You are writing cards for one patch of one London borough. Read /home/claude/forn/RULES.md sections "The facts", "Writing rules" (rules 1 to 23) and "Data rules" first. They are the law. This brief adds Tony's most recent feedback.

## Your input
- Article index: `python3 -I SCRATCH/art.py PATCH list` prints every article in your patch (title, length, point).
- Read one: `python3 -I SCRATCH/art.py PATCH show "Title"` prints the article's plain text (Wikipedia, CC BY-SA).
- Skim titles, read the promising ones (districts, streets, churches, pubs, venues, parks, houses, statues, stations all can hide stories). District and street articles are often the richest.
- Already shipped in this borough (never retell these stories): SHIPPED

## What to write
- About TARGET cards. Quality first: fewer good cards beats padding. Spread them across the patch; several cards on one street corner is fine if the stories differ, but no two cards may tell the same story.
- Hidden history (core principle): what used to be there, what happened there that nothing on the street shows, the everyday life behind a landmark and its cause. Not the tour-guide headline. Aim for "well I never".
- A modern mix (rule 14): some 1960s to 1990s music, film and TV history among the older finds, from about 25+ years ago (where a band formed or first played, a famous scene filmed on a street).
- Whose stories (rule 22): look for women, migrants and working people as well as famous men.

## Tony's feedback so far (follow it closely)
Rejected cards were nearly all compression problems, not dull facts:
- Every card stands alone (rule 23). Only the night's top find gets the notification line, so the card is usually read WITHOUT it. The card must name its place AND its subject itself. Never "here", "it", "she", "the writer", "the pub", "the building" leaning on the line.
- Name the kind of thing (rule 7): "the Empress" means nothing; "the Empress, a Brixton cinema" lands. Always: the band, the film, the song, a Camden pub, a Nonconformist chapel. Two words cost nothing.
- One detail per card (rule 6). No stray second fact or aside ("Don't need the bit about trees"). No two stories squashed into one card.
- No jargon or old words a stranger wouldn't know (rule 9): sexton, livery, moneyer, railhead, Dissenters, vestry, advowson, manor court, almshouse is OK only if explained. Round numbers, digits.
- He accepts that some cards are a little dry; that's fine. Confusing is what gets rejected.

## Hard rules (the gate checks them by script; failing cards are dropped)
- fact (the card): at most 150 characters AND 35 words. One or two short sentences. Lead with the surprise.
- line (the notification): starts "Did you know, ", one sentence ending "?", at most 20 words and 120 characters. No "you"/"your" after the opening.
- Never: "you", "your", "described as", "allegedly", "reportedly", "famously", "iconic", "legendary", "'d", em dashes, exclamation marks, questions in the card, jokes, puns.
- Hedges ("may have", "possibly", "probably", "said to", "reputedly") only if the source itself hedges the same claim.
- Past tense by default (rule 20). "Still" only for things that can't vanish (a church, a bridge); never for pubs, shops, clubs, plaques. No "now", "today", "currently" about anything that could change.
- Own words (rule 16): never more than 9 words in a row copied from the article. Quoted famous quotes excepted.
- Every claim, every number and every proper name in card and line must appear in the source sentences you save (rule 2). The checker flags any capitalised word or number in card/line missing from the saved text, so keep names exactly as the source spells them, and use digits the way the source does (or save the sentence with the word form).
- Firsts, oldest, only, biggest (rule 19): need two independent sources. You only have Wikipedia, so write "one of the first" (only if the source supports that) or drop the superlative.
- History, not horror (rule 3): crime, scandal, executions, old murders are fine. OUT: recent tragedies with real victims (fatal crashes, disasters, terror attacks, anything post-1980 with deaths), ghosts, gore. Living private people never named in crime (rule 15).
- No restaurants, no "described as" quotes.
- Scores honest (rule 21): 9 or 10 only for genuine jaw-droppers, at most 1 in 5 of your cards. 7 is a good fact, 6 fine, 5 a bit flat.

## Output (two JSON files, write them with the Write tool)
1. `SCRATCH/out-PATCH-facts.json`: a JSON list of objects, exactly these keys:
   {"id": "kebab-case-unique-PREFIX-...", "kind": era name, "score": int, "place": "Specific spot, District" (cards show only the part after the last comma, so end with the district or street people know, e.g. "Roundhouse, Chalk Farm"), "points": [[lat, lng, radius]], "line": "Did you know, ...?", "fact": "...", "source": "Wikipedia: Exact Article Title", "year": int, "topic": one word from RULES.md list, "area": "AREA"}
   - Start every id with PREFIX.
   - points: use the article's point from the index (rounded to 5 decimals) when the article is about that exact spot. Radius 250 to 400 for a building or street spot, up to 600 for a park or district. If you had to use a district article's point for a story about a specific street inside it, add "rough": true and radius 500 to 600.
   - kind = era from the year: prehistory (<43), roman, saxon (410+), medieval (1066+), tudor (1485+), stuart (1603+), georgian (1714+), victorian (1837+), modern (1901+).
   - topic: one of war, transport, music, film, comedy, sport, royals, people, politics, law, science, invention, design, buildings, art, books, religion, names, traditions, everyday, work, shops, animals, nature, secrets, ancient, crime.
2. `SCRATCH/out-PATCH-sources.json`: a JSON object {id: [sentence, sentence, ...]}: for each card, the exact sentences copied VERBATIM from the article text (as art.py prints it) that support every claim, number and name in card and line. One to four sentences usually.

## Before you finish
Read each card on its own, covering the line, as a stranger in London would. Does it name the place, the subject and the kind of thing? One detail? Under 150 characters (count)? Run `python3 -I SCRATCH/art.py PATCH check` which reports lengths, banned words and missing names/numbers for your output; fix everything it flags. Then reply with just: the number of cards, the ids of any you're unsure about and why.

## Learned from the last five runs' blind reads (3 Dec)
A separate reader checks every card WITHOUT its line. It flagged 7 to 20% of cards for these, so get them right first time:
- Explain every person who isn't a household name in two or three words (the suffragette Minnie Lansbury, the architect Hawksmoor, the gangster Alice Diamond) or leave them out. Same for every organisation, event or thing (the London Internet Exchange, a data hub; the Nore mutiny, a 1797 navy revolt).
- Name the kind even for clubs and teams (Millwall, the football club) and for statues and objects.
- Pubs, shops, clubs, plaques: past tense always ("the Grapes was a Limehouse pub where...").
- No stray second detail: cut any clause that doesn't serve the one surprise.
- Re-read for garbled sentences: the card must make sense to someone who has never been to the borough.
- Before writing, grep /home/claude/forn/app/src/main/assets/spots.json for your main subject's name, so a story already shipped anywhere in London isn't told twice.
- Don't write more than 3 cards on one spot (one article's point); spread them.
