---
name: interview-deck
description: Ask the owner a round of decisions as an interactive interview deck, published as an artifact page with clickable options, a recommendation per question, an Other box and a copyable reply sheet. Use for owner-decides questions in a spec or plan round (lite-workflow's round deck, `deck-round<N>`), and when asked to "make a deck to question/interview me". Not for stress-testing an idea in chat, and never a list of questions in chat.
---

# Interview deck

One HTML page per round of questions, published as an Artifact. The owner answers on it, often on a phone,
and pastes the reply sheet into chat. It is a **page**, never the Slides artifact type and never a list in chat.

## Steps

1. **Settle the questions.** Each one is a product choice the owner must make. Facts come from a grep or a probe,
   never from the owner. For each question:
   - one line of context, citing the code or the measured fact behind it;
   - 2–4 options, each saying what it gets and what it costs;
   - your recommendation first, marked `.rec`.

   Where the options differ in something the owner can see, give each option a **figure**: a mock-up at the
   app's own sizes and colours, a `<pre>` of the response or the frames, or a timeline. Done when every
   question has its options, its recommendation and, where it helps, a figure.
2. **Fill the template.** Copy [`template.html`](template.html) to `<feature folder>/deck-round<N>.html`, where N is
   the round number. Fill it in this order:
   - the hero: an eyebrow `<feature> · round N · <date>`, the h1 `<Feature>: Your Choices`, and one line on what the
     round asks;
   - **The proposal in one view**: the whole change with every recommendation applied;
   - the **defaults I took: object in the notes** box: the choices you made yourself that the owner may want to
     overturn;
   - one `.q` card per question;
   - the reply sheet, as it is.

   The `<script>` block and the "Interview controls" CSS stay **byte for byte**. They work on any page whose
   questions are `.q` cards with a `.qid` and direct `.opt` rows (`.optkey` = the value, `.rec` = recommended),
   and whose reply section holds `#sheet`, `#notes`, `#controls`, `#actions`, `#copy`, `#pickrec`, `#progress` and
   `#copystatus`. The script adds the Other row and the radio dots itself.

   Colours and fonts are tokens on `:root`, with the two dark blocks. Change them to the product's look where the
   figures are mock-ups. Done when no `{{…}}` placeholder is left.
3. **Publish.** Use the Artifact tool with the file path, `icon: "question"`, a `<title>` of `<Feature> Round N` (the
   reply sheet's first line repeats it) and a one-sentence `description`. Republish to the same path. Keep the
   question ids and option keys stable within a round, so saved picks survive a republish. Done when the link is
   in your reply, with one line per question naming its recommendation.
4. **Stop for the reply.** A pasted sheet (`Q1: A`, `Q3: other: <text>`, `Q2: (no answer)`, `Notes: …`) settles
   questions only:
   - fold each answer into the spec or plan;
   - any answer that opens a new choice goes to round N+1;
   - then ask for the phase's go, separately.

   The owner's pick of a recommended option counts. A recommendation the owner left unpicked does not.
