# Designing the App

The template's look is a placeholder: a neutral page with boxes, there so the example runs. An App
that keeps it passes every check and still looks like every other App. Design comes before the
screens are built, and the user sees it before the code changes.

If your host has a design skill (for example `frontend-design` or `impeccable`), load it and give it
the brief below. This file is what to add to it for a Skills IL App, and it is enough on its own.

## 1. The brief: five lines, from the idea

1. **Who opens it, and where?** Assume a phone, Hebrew, and no technical background unless the user
   says otherwise.
2. **What one question do they come with?** "How much is left?", "who owes whom?", "what is still
   missing?" The answer is the first thing on the page after the legal notice, as a sentence or a
   picture, not a number under a small label.
3. **What do they do most often?** That action is always one tap away.
4. **What object from their world does this replace?** A receipt book, a fridge list, a class
   register, a bus ticket. Take the colours, the shapes and the words from it.
5. **What is the one memorable element?** One only. Everything around it stays quiet. Someone who
   never saw it must understand it at first look. A drawing that needs a legend or an explanation
   loses to a plain sentence ("4 days since you sent it").

Example, an income log for a small business under a yearly ceiling. Question: how much is left?
Object: a carbon-copy receipt book, so blue ink, white sheets and a yellow copy. Memorable element:
the Hebrew word for the limit is also the word for a ceiling, so the months climb to a real ceiling
and whatever passes it turns red. The form is the yellow slip.

## 2. Small system, written down before any screen

- **Colours:** 4 to 6 named variables, for light and for dark. Name them by role (`--ink`, `--slip`,
  `--over`), and keep red for things that are wrong.
- **Type:** one font for headings and amounts, one for text, or one for both. Both must have Hebrew
  letters and a shekel sign. Install them from npm (`@fontsource/<font>` or
  `@fontsource-variable/<font>`) and import only the weights used. A link to an outside font service
  is an outside address in the code. A bundled font also looks the same on every computer, which
  helps the weekly demo comparison.
- **Layout:** one sentence for the phone and one for a wide screen. On a wide screen use the width:
  the form beside the list, not one narrow column in an empty page.

Then check the plan: would you have drawn the same thing for any other App? Change what is generic.

## 3. Defaults to avoid

- A cream or beige page with a dark serif heading and an orange accent; near-black with one neon
  accent; purple gradients.
- Everything in the same rounded card with a border and a grey shadow.
- One large block of strong colour that reads as an error when nothing is wrong.
- A big number under a small label, and the explanation far from it.
- Words on every row that an icon says as well. Use an icon button with an `aria-label` and a
  `title`, 44px or larger.
- Repeating a figure that is already on the screen, such as a monthly sum under a single row.
- A legal notice styled as an alarm. Keep its text, its place above the result and the size the
  component sets. A line at its side is enough.

## 4. Show a mockup, wait for a yes

Make one HTML file outside the repo with the main screen, the real Hebrew texts and the demo's sample
data. Screenshot it at 1280 and at 390 pixels wide, look at both yourself, fix what is wrong, and
send the pictures with two or three plain sentences: the idea, what is easier now, what is not drawn
yet. Build only after the user agrees. If the user asked you to go on without questions, choose, say
what you chose, and go on.

## 5. Build every state, not only the good one

Carry the same look to every page, and look at each of these when the App has it:

- empty, one item, and many items
- the bad result (over the limit, late, missing), by a little and by a lot
- something the App does not know, such as a figure that was not published yet
- a form with an error, editing, and undo after a delete far down the list
- sign-in, loading, and no connection
- dark mode, and a long Hebrew name

On a phone, the main action may stay fixed at the bottom. Hide it while the form it leads to is on
the screen, and leave room under the page so it covers nothing.

A chart next to a sentence that says the same is hidden from screen readers (`aria-hidden`). A chart
that says more than the text needs a text alternative.

## 6. Check it by looking

Run the demo build and screenshot every page and state above at 390 and 1280 pixels, in light and in
dark. Open the pictures; passing tests do not show overlaps. Look for:

- a page that scrolls sideways, text over a bar, a button over content
- an amount cut from its shekel sign at the end of a line (join them with a non-breaking space)
- numbers, arrows and charts that run the wrong way. In Hebrew, time runs from right to left
- text that is hard to read. The axe tests must pass in light and in dark, on every page

Test what the design promises (the answer sentence, the button that returns to the form, the size of
the touch targets), so a later change does not lose it.

## Redesigning an App that exists

Keep the texts, the data, the legal notice and the tests. A test that fails after the redesign is a
question about the design first: change the test only when what it checks was meant to change. A new
look is a new version: retake the listing images and the logo, tag, and submit again.
