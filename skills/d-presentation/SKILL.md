---
name: d-presentation
description: "Build a short HTML slide deck on a topic the developer names, for people with no context: hand-drawn diagrams that build up click by click, and a source behind every number. Given an architecture record or tech spec, it builds the deck for the sign-off meeting. Given any other topic, such as a feature, a design, an incident or a migration, it covers that topic from the sources the developer names, the repo, the PRs and the conversation. Use it for /d-presentation, and whenever the developer asks for a presentation, slides, a deck, or a way to walk reviewers or a team through a topic, even if they do not say dstack. For a .pptx file or a customer-facing deck in the company's branding it collects the facts and the slide plan, then hands them to the PowerPoint skill."
license: MIT
compatibility: "Needs Python 3 and Chrome or Edge to check the slides. The finished deck runs offline in any browser."
---

# d-presentation

Read [the rules](../d-mode/references/rules.md) first. They set who decides what and how to write.

A deck here covers one topic the developer names, in a few slides for an audience with no context and a few minutes. Each slide has one outcome, one drawing and at most three numbers. Collect the facts first, plan the slides second and draw last. A deck built drawing-first fills up with whatever was easy to draw, and its numbers lose their sources.

## Pick the deck

| Prompt | Deck | Facts from |
| --- | --- | --- |
| An architecture record, a tech spec, or "the design for X" | The deck for the sign-off meeting | The record and its governing spec |
| Any other topic | That topic | The sources the prompt names, the repo, the PRs and the conversation |

The developer always picks the topic. With no prompt, ask one question: what the deck is about and who will watch it. Do not build a recap of the developer's own work unless they name it as the topic.

The output is an HTML deck. When the developer asks for PowerPoint, a `.pptx` file, Google Slides, or a deck in the company's branding for customers or executives, run steps 1 and 2 here, then hand `facts.md` to the installed PowerPoint skill that uses the company template, or to `anthropic-skills:pptx` for an unbranded file. The fact rules below still hold.

Write the deck to a new folder outside the repo, by default `<Desktop>/<short-name>/`. On Windows, get the desktop with `[Environment]::GetFolderPath('Desktop')`, because it often sits under OneDrive. Use another place only when the developer names one. Never commit the deck.

Beyond the topic, ask only when it is unclear. Do not ask about layout, order or wording. Build a first version and let the developer correct it.

## 1. Collect the facts

Write `facts.md` in the deck folder, one line per fact, each with its source as a link: a PR, a Jira ticket, a Confluence page, a commit, or a path and line. Every number and claim on a slide comes from a line in this file. The fact check in step 5 works from it, and it lets the developer answer "where does that number come from?" in the meeting.

For a topic deck, read the sources the developer names first, then the repo, the PRs and tickets about the topic, and the conversation. Read a PR's description with `gh pr view <number> --json title,body,url`. Group what you find into three to six points the audience should take away. For each point, write down the problem it solves (who runs into it today and what it costs them) and the value of solving it (what changes for a user, a customer or the team), with the numbers the sources state. An audience with no context decides whether a point matters by its problem and its value. A point that only says what was built leaves them asking why they should care. Stay on the topic: work the developer did not name stays out.

For a record deck, read the record and its governing spec. Collect the problem, the context and flow diagrams, the decisions, each deviation from the spec, the critical behaviours and the open questions. Mark the decisions that need the audience's word.

Rules for numbers:

- Use only numbers a source states. Keep each number with what it counts and over which dates: "p95 export time 4.1 s, measured Nov 20 to 27".
- A diff line count measures changed code, not work done. Show it only when deleting code is the point.
- When a drawing needs an example value you made up, mark it `example` in `facts.md` and name it in the final message.
- Do not name a customer unless the developer did.

## 2. Plan the slides

Before you draw, write two things at the top of `facts.md`: the one sentence the audience should leave with, and one line per slide. Drop each slide that does not change what the audience knows. Use at most ten slides, and fewer is better.

A topic deck runs in this order:

1. Title: the topic and the date, with the presenter's name under it.
2. Overview: one drawing of the whole topic, such as the product flow or the system, with each point of the deck marked where it lands. Related work outside that drawing goes in a frame under it.
3. For each point, its problem and the value of solving it: one slide each, or one slide that shows both. Add a slide on how it works only when the audience needs it to believe the value.
4. Questions.

Add a "what's next" slide only when the developer asks for one.

The record deck runs in this order:

1. Title: the feature, the record's status line and the date, with a link to the record.
2. The problem: who runs into it today, in one drawing.
3. Context: the record's context diagram, redrawn with the feature in the middle.
4. How it works: one concrete example moving through the parts.
5. Decisions that need your word: at most four cards, each with the decision and why. A deviation from the governing spec gets a red card.
6. What we will test: the critical behaviours as "given, then" lines, at most five.
7. Asks: the open questions, numbered, each with the recommendation.

Rules for every slide:

- The title states the outcome in plain words, on one line: "A buyer now pays on one page", not "Checkout refactor".
- A slide is a drawing. The one exception is a slide of decisions or asks, which uses cards, one decision or question per card. A slide is never a bullet list, a status list, a table, or a drawing of boxes with nothing connecting them. A slide for a point is a drawing plus at most three numbers.
- Pick the kind of drawing that fits each point, and vary it across the deck: a loop for a cycle, a scale for a limit, lanes for who calls whom, a funnel for many becoming few, a grid of dots for a count, a diamond for a choice, a code card for a change to a rule. When every slide is a row of boxes and arrows, the slides look alike and the audience stops seeing what each one is for. Within one point, keep its picture and change it from slide to slide. A color means the same thing on every slide.
- Text takes the color of the shape it sits on, or stays black or gray. Never put one color's text on another color's fill, such as green text in a blue box. It is hard to read, and it mixes two meanings.
- Put each label on the thing it names, in words a person would say out loud, not tags like "Tests: pass". Never caption what the picture already shows, and never give a fact twice.
- Explain each term the audience may not know, once, in one short line.
- A before and now comparison works for one flow or one real text example. As a table of many rows it reads badly, so do not use it for a list.
- End a slide that shows numbers with a `p.sources` line that links where they came from.
- Write short sentences with common words. Leave out filler and metaphors.

## 3. Build the deck

Copy the [deck template](assets/deck/index.html) folder, `assets/deck/`, to the output folder. It has no build step and needs no network, because Rough.js and the Virgil font are in `vendor/`. Change only `index.html`, with one `<section class="slide">` per slide, and `content.js`, with the drawings (`SCENES`). The [deck format reference](references/deck-format.md) lists the layouts, the shapes, the colors and the steps. The template is an example deck about a made-up bookshop, so replace all of its content, including the source links.

Reveal each drawing in steps, in the order you will talk: the context first, then the problem, then the result. Each click shows the next step, and an orange ring marks the one thing to look at. The audience then reads only the part you are talking about, instead of the whole drawing at once. Two to four steps per slide is enough. Numbers and cards can be steps too.

Add the Clawd mascot only when the developer asks for it. The reference says how.

## 4. Check every slide

```bash
python <this skill>/scripts/check_deck.py <deck folder>
```

The script opens the deck in headless Chrome or Edge at 1440 by 810, measures every slide, prints one line per layout problem and saves a screenshot of each slide with all its steps shown in `<deck>/shots/`. It finds text wider than its box, shapes outside the drawing, a title on two lines, more than one lede, a part that runs off or overlaps another part, text below the WCAG contrast minimum, colored text in a card of another tone, a slide whose scene is missing, and a click that shows nothing. Fix each problem and run it again until it reports 0 layout problems.

Then open every screenshot and look at it, because the script cannot judge these:

- a drawing too small to read, or numbers crowding it
- colored text or a colored shape on a fill of another color, in a drawing or anywhere the script does not measure
- a step order that does not match the story, such as the result showing before the problem
- in a deck with Clawd, Clawd or its speech bubble on top of text in the last pose
- a drawing that does not show what the title claims

Exit code 2 means no browser was found. Say then that the slides were not checked.

## 5. Check the facts

A deck that other people will see gets one fact checker: a fresh delegate, on another vendor's model when one is available, resolved as the rules describe. A deck only for the developer's own use skips this step.

The brief starts with the unslop line from the rules. It gives the paths of `index.html`, `content.js` and `facts.md`, and this task: for every number and claim on a slide, find its line in `facts.md` and open the source. Report each claim with no line, each line whose source says something else, and each number shown without what it counts, quoting the slide text and the source. Change nothing.

Check each finding yourself and fix the slides. A timeout or an empty reply is not a pass: say that the facts were not checked.

## Completion

Open `index.html` in the developer's default browser: `Start-Process` on Windows, `open` on macOS, `xdg-open` on Linux. In the reply, embed the title and the overview or context screenshot inline by absolute path, give the deck folder's path, list the slides in one line each, and name every example value, every claim you did not verify and the fact check result. Keep it short.

Sharing the deck, uploading it, or posting it to Slack or Confluence is a write outside the repo. Do it only after the developer says yes.

## Examples

The developer runs `/d-presentation the new rate limits on the paid routes, for the platform sync`. You read the two PRs and the ticket they name, find three points, and build a six-slide deck in the desktop folder `rate-limits/`. The check script finds a chip label 20 units too wide, which you shorten. The fact checker finds that one slide says "limits are live" where the PR says the gateway deploy is manual, which you correct. You open the deck and name the one example value.

The developer runs `/d-presentation` with no prompt. You ask what the deck is about and who will watch it, and wait.

The developer runs `/d-presentation the CSV export design, for Thursday's review` with an approved record in the repo. You build a seven-slide record deck, with the export's two critical behaviours on the test slide and the open question about file size limits on the asks slide.

The developer asks for "a deck about the new pay page for the customer call, in our template". You collect the facts and plan the slides here, then hand `facts.md` to the company's PowerPoint skill.
