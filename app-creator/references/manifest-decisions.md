# Filling in APP.md: the decisions

The schema is `docs/app-manifest.schema.json` in the App (copied from the template, do not edit
it). Every field is required except `deploy` and `agents`, and the schema allows no extra keys.

## 1. Is this an App at all?

An App is a small web page that runs on its own: someone opens it in a browser and gets a result
without installing anything or talking to an agent. Before building, check that the idea fits:

| The idea is mainly... | Better as |
|---|---|
| An interactive page with its own screen (a planner, a splitter, a form that produces a document, a tracker) | An App |
| A conversation with an agent that applies rules to the user's documents | A skill (agentskills.co.il/submit) |
| One calculation from a few numbers | Probably a calculator on agentskills.co.il/tools; say so and ask before building an App |

**An App must not produce a document reserved to a licensed profession, or a firm conclusion about
the user's own case.** A form that fills in a filing-ready statement of claim, a tax objection, a
will, a property valuation or a professional opinion, or that tells the user what their own legal,
tax or medical position is: do not build that, with or without a notice. Build
it instead as a template the user adapts with an explanation of the principles, or as a checklist
of what to bring to the professional, and say plainly that the result is a draft to review with
one. If the idea only works as a finished instrument, it is not an App for this marketplace: say
so before building.

## 2. `name`

Lowercase words joined by hyphens, at most 60 characters. It becomes the listing address and
cannot change once a version of the App is approved. Never use a protected professional title in the name or
the description (רואה חשבון, שמאי, עורך דין, יועץ מס, יועץ השקעות, רופא and similar): a notice
does not make such a name acceptable. The same applies to every
surface the user sees: the Hebrew and English names and descriptions in the submit form, the text
inside the App, the logo and the screenshots.

## 3. `legal_domain` and `rules`

| The App... | `legal_domain` | `rules` | `<LegalNotice>` |
|---|---|---|---|
| Computes or advises nothing regulated (splitting a bill, a packing list, a timer) | `general` | `none` | No |
| Computes tax, VAT or deductions | `tax` | `file` | Yes, above the result |
| Bookkeeping or accounting records | `accounting` | `file` | Yes |
| Wages, severance, leave, employment rights | `employment` | `file` | Yes |
| Bituach Leumi or other benefits | `benefits` | `file` | Yes |
| Legal documents, claims, rights | `legal` | `file` | Yes |
| Property value | `appraisal` | `file` | Yes |
| Health, symptoms, medication | `medical` | `file` | Yes |
| Insurance | `insurance` | `file` | Yes |
| Rent, purchase, mortgage, property tax | `real-estate` | `file` | Yes |

**Investments, savings and pensions have no row of their own, and they carry the highest
exposure.** Do not
build an App that ranks or recommends specific products for the user. An App that only explains
how fees or tracks work in general, with no recommendation, uses the closest row (`tax` for tax
treatment, otherwise `legal`) with `rules: file`, and the reviewer notes must say it touches
investments or pensions so the reviewer can check it by hand.

If two rows fit, pick the one closest to the result the user acts on. Choosing `general` for an App
that belongs in a row below it does not avoid review: the validator warns
`general_looks_regulated`, and the reviewer reads the warning next to the code.

With `rules: file`, every figure that changes by law or by year (a rate, a ceiling, a fee, a date)
goes in `rules.json` with its `source_url` and `effective_from`, and the code reads it with
`getRule()` from `lib/rules.ts`. **Fetch the official page now, before writing the entry** (web
fetch or search, whichever you have), read the figure there, and write the entry with that page's
address and the date the figure took effect. Do not hand an unfilled entry to the user when you
have web tools: that is the one step they need you for. Never put a figure in `rules.json` that
you did not read on its source page. Only if the fetch actually fails, write the entry with the
value marked for the user to fill, say which page failed, and still write the `getRule()` call
and `rules: file`. The shape the template expects (see `rules.example.json` in the template):

```json
{
  "rules": [
    {
      "key": "credit_point_monthly",
      "label_he": "<what it is, in Hebrew>",
      "label_en": "<what it is, in English>",
      "value": "<the number as read on the page>",
      "source_url": "<the official page you read it on>",
      "effective_from": "<YYYY-MM-DD the figure took effect>"
    }
  ]
}
```

```ts
import rulesFile from '@/rules.json';
import { getRule, type RulesFile } from '@/lib/rules';

const pointValue = Number(getRule(rulesFile as RulesFile, 'credit_point_monthly').value);
```

`getRule()` takes the file and the key and returns the whole entry; the figure is in `.value`.

The template's `<LegalNotice>` has a title but no text: you write it. It must say, in plain Hebrew
(and in English if the App has English):

1. What the App is: a tool that computes or organises general information from public sources.
2. What it is not: not a substitute for a licensed professional in that field, and not advice on
   the user's own case.
3. What it does not do: name the specific things a professional would do that the App does not
   (for example: does not check the user's documents, does not file anything, does not represent
   them).
4. Where each figure comes from (the sources in `rules.json`) and the date they were last checked.
5. For an App that drafts text: the draft is for the user to review with a professional before
   using it, and must not be filed or sent as is.

It sits above the result and keeps the size the component sets. Never put it only under the
result, and never shrink it.

## 4. `data`

`data.personal`: what the App asks for, in lowercase words with underscores (`name`, `email`,
`phone`, `id_number`, `address`, `salary`). Empty list when it asks for nothing.
`data.stored_in`: `none` (kept in memory, gone when the page closes), `browser` (localStorage or
IndexedDB on the user's device), or `user-database` (a database the person running the App
controls). `references/storage.md` helps choose and lists what an App with a database must ship.
`<DataLabel personal={...} storedIn="..." />` on the main page must say exactly the
same. Collect as little as the App needs: an App that never asks for an ID number has nothing to
lose.

## 5. `egress`

Every host the code contacts, as a bare hostname (`api.example.com`, no scheme or path). Leave it
`[]` when the App calls nothing. In demo mode the App must call no paid service, so a paid API
call goes behind `!DEMO_MODE`.

## 6. `demo`

`demo.url`: the production address of the Vercel project, `https://<label>.vercel.app`, one label
and no path. Fill it in after the first deploy (Step 6 of the workflow).
`demo.mode`: `sample-data`, or `canned-ai` when the App calls an AI model and the demo replays
recorded answers instead.

## 7. `deploy` (optional)

`deploy.env`: each environment variable the App needs, `{ name, description, required }`, names
in `UPPER_SNAKE_CASE`. `deploy.integrations`: up to three of `supabase`, `neon`, `upstash`.
Never write a value, only the name: values go in Vercel's environment settings. Settings that Vercel
fills in when a database is connected get `required: false`, or the person deploying is asked to
type them.

## 8. `category` (optional)

The Skills IL category the submit form selects for you: the last part of the category's address on
agentskills.co.il, for example `tax-and-finance`.

## 9. `name_en` and `description_en` (optional)

The App's name (up to 80 characters) and description (10 to 2000) in English. The submit form fills
them in, so write them here once. The validator warns when either is missing (`english_missing`).
In a regulated domain both descriptions must open with the domain's exact legal sentence; the submit
form shows it and will not send without it. For `tax`: `אינו ייעוץ מס ואינו דוח שהוגש.` and
`Not tax advice and not a filed return.`
