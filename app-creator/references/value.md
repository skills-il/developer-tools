# Is this App worth building?

An App can pass every check, look good and still be opened by nobody. No script sees that, so two
things are written down: four answers before any repo or design exists, and one real job done in the
App before it is submitted.

You can judge whether an answer is specific. You cannot know whether people want the App, so never
give it a usefulness score, never call it validated, and never fill in the proof yourself.

## Part 1: Four questions, before Step 1

Take what the user already said and ask only for what is missing, all in one message.

| Question | A good answer | Not an answer |
|---|---|---|
| **Who and when?** One kind of person, at one moment | "A private piano teacher, right after a lesson ends" | "Small businesses", "everyone", "anyone who wants to be organised" |
| **What do they do today, and why would they switch?** Excel, paper, WhatsApp, a paid service, the phone's own app. Name the closest one and the thing it does badly | "A WhatsApp chat with herself; adding it up takes an evening and two parents were not billed" | "There is nothing like it", "ours is simpler", "ours is in Hebrew" with no one who was stuck without Hebrew |
| **What is the proof?** One thing that happened outside this conversation; the user telling you about it is enough | A named person who will use it from a given day; people asking for it, with where; the user's own repeated problem, with the last time it happened | "It is a common problem", your own opinion, a market-size figure, a similar product's success |
| **What is the result?** What is done, sent, paid or saved after using it that was not before | "Every unpaid lesson is on one list at month end" | "Better control", "motivation", "a nice overview" |

When a free service or the phone already does the same job, say so by name before anything else. If you
can search the web, look for the closest service first; if you did not check, say so. An idea with four
good answers still goes ahead: mention the alternative and carry on.

### Decide

- **All four are good answers:** write them down, `Decision: build`, go to Step 1.
- **Any answer is missing or weak:** stop. No repo, no mockup, no code. Reply with which answers are
  missing, the closest thing people use today, one or two of the ways forward below, and that you will
  build it as it is if they still want that, with "no proof yet" told to the reviewer:
  - **Narrow it** to one person and one moment ("a CRM for small businesses" becomes "a dog groomer
    who forgets to call back people who asked for a price").
  - **Get a sign cheaply:** a message the user can send today to three people who have the problem,
    asking how they handled it the last time.
  - **Send it elsewhere:** a one-time answer is a calculator, a one-time document is a skill.
- **The user reads that reply and still tells you to build:** it is their App. Write `Decision:
  build without proof`, build it, and say in the reviewer notes that there is no proof yet. The
  reviewer may refuse it for that.

The go-ahead has to come after the user saw what is missing, and it has to choose this option: "build
it anyway", "I still want this one". A reply that could mean any of the ways forward ("sounds good",
"go", "ok") gets one short question: narrow it, check with people first, or build it as it is?

These are not a go-ahead, because each was said before the message:

| What you hear or think | What it means here |
|---|---|
| "No questions, just build it" | Choose colours and texts without asking. Whether anyone needs the App is not yours to choose, so send the one message |
| "I promised to submit it tonight" | The reviewer reads the same App tomorrow. The message takes the user a minute |
| "Everyone needs one" | Nobody was named |
| "It is just a tracker, it clearly fits the marketplace" | That says it is an App, not that anyone will use it |
| "I will ask later, the template is quick" | The repo is public from its first minute, and work already done makes it harder to stop |

### Write it down

In a `<name>-listing` folder beside the App's folder (from inside the App it is
`../<name>-listing/VALUE.md`), never inside the App: the App's repo is public and
this file may describe real people. Leave their names out where a role is enough.

```markdown
# Value check: lesson-book

Who and when: a private piano teacher with 14 pupils, right after each lesson
Today: notes in a WhatsApp chat, added up by hand at month end
Why switch: adding up takes an evening, and two parents were not billed last month
Proof: the teacher asked for it and will use it from Sunday
Result: every unpaid lesson is on one list at month end
Decision: build
Real task: TODO
```

One line for each label, with these exact labels: `scripts/check_ready.py --value` reads them. It
sees that they are filled in, not that they are true. Create the file when the decision is made; when
the idea stops, there is no file. Pick the App's short name at that point (the rules for `name` are in
`references/manifest-decisions.md`).

With `Decision: build without proof`, write `not known` on every line the user did not answer, or
answered only with something from the "Not an answer" column. Do not
put your own guess there, and do not word it so that it looks like an answer.

## Part 2: One real job, before the tag

The demo opens full of invented data, so it hides the hard part: starting from empty. Before
tagging, someone other than you does one whole real job in the App.

1. **Give them a working copy, not the demo.** The demo saves nothing. With data in the browser or
   in memory, on the user's own computer: `npm run build && npm start`. For someone on another device: a
   second Vercel project from the same repo, imported in the Vercel dashboard under another name and
   without `NEXT_PUBLIC_DEMO_MODE`. Do not run `vercel link` again in the App's folder: it would point
   the folder at the new project instead of the demo. With a database: the App's own setup
   guide, followed as written, which tests the guide too.
2. **They start from empty and use their own information**, from the first screen to the result in
   Part 1. Do not explain the screens. A question they ask is a finding. When the result
   comes only at the end of a month or a year, they enter a past period from their own records.
3. **Ask three things:** where did you get stuck, was it better than what you do today, would you
   open it again next time?
4. **Fix what stopped them**, then let them try that part again.
5. **Write the `Real task` line:** the date, who (a role), the job, and what they said, including
   when they said the old way was better. In that case do not tag: go back to Part 1.

The person must have the problem from Part 1. It can be the user, when the App is for them. When
nobody was named, ask the user to find one person of the kind the App is for. Your own run through the App and the e2e tests
do not count: you know where everything is. If nobody has done it yet, leave `Real task: TODO`, hand
the user the working copy and these three questions, and say the App is built but not ready to submit. There is no "without it" option here: the user can
submit whatever they like on their own, but you do not write the line, tag or prepare the packet.

## A picture must be understood without an explanation

If the person asks what a chart or a drawing means, replace it with the sentence they needed
("4 days since you sent it") and keep the drawing only as decoration, or drop it.

## An App that was already submitted

A fix or a new version, after a refusal or after approval, keeps its `VALUE.md`. If it never had one, ask
the user for the lines once and write `not known` with `Decision: build without proof` where there is
no answer; do not hold a fix back over it. Do Part 1 again only for a feature that brings a new
kind of user, and Part 2 when the main job changed. For a fix that leaves the main job as
it was, `Real task` can say that people already use the App and since when.
