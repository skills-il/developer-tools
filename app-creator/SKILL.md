---
name: app-creator
description: "Takes an App idea or an existing Next.js repo to a submission-ready App for the Skills IL Apps marketplace (agentskills.co.il/apps). First checks that someone needs it (who, what they do today, proof, result) and stops when that is unclear. Then starts from skills-il/app-template, fills APP.md, agrees a design from a mockup, builds to the template rules (Hebrew RTL, demo mode, legal notice), loops the App validator until it passes, deploys the Live demo to Vercel, has a real person do a real job in it, adds the tag ruleset, tags a release, runs a readiness check and captures the listing images. Use when the user wants to build, redesign, fix, deploy or submit an App for agentskills.co.il/apps, or asks why the validator or the submit form refused it. Needs a shell agent with git, node, gh and a Vercel account. Do NOT use for publishing a skill or MCP server (skills-il-skill-creator), general Next.js or Vercel work, or reviewing Israeli UX bugs in an app (israeli-app-code-review)."
license: MIT
allowed-tools: Bash Read Write Edit
compatibility: "Shell agents only. The workflow clones repos, runs node and npm, calls the GitHub API with gh and deploys with Vercel, so chat-only hosts (Claude.ai, ChatGPT, Manus, Grok, Claude Desktop without a shell) and Gemini Spark cannot run it. scripts/check_ready.py needs Python 3; scripts/capture_listing_images.mjs uses the App's own Playwright."
---

# App Creator

## Problem

The Skills IL Apps marketplace lists small Hebrew web Apps whose code stays in the creator's own
GitHub repository. The submit form refuses a version whose manifest or `rules.json` fails the
App validator, whose demo URL is not a project domain on Vercel, or whose repo has no tag ruleset
that stops the version tag from moving, and it needs a logo plus at least one mobile and one
desktop screenshot. The checks that run after submission must pass before approval. Each of those has a rule that is easy
to miss (a colon after a template substitution fails the egress check; a ruleset that blocks
deletion but not force updates is not enough; a preview URL is not a demo URL). None of
them notices an App that passes everything and that nobody will use. This skill checks that first,
then takes the user from an idea, or a half-built repo, to a tagged, checked, deployed App and a
filled-in submission packet.

## What you need from the user

1. **The App.** One sentence on what it does and for whom, or the path or URL of an existing repo
   built from `skills-il/app-template`. An App not built from the template is rebuilt on it: port
   the features into a fresh copy rather than retrofitting the rules.
2. **Tools and accounts.** Node 22 or later, git, the GitHub CLI logged in (`gh auth status`),
   and a Vercel account (the CLI
   logged in with `vercel login`, or the dashboard). The user must be an admin of the repository:
   only a repo admin can submit, and adding the ruleset needs admin access (or a custom role
   allowed to edit repository rules).
3. **What it touches.** Does it compute or advise anything about tax, wages, benefits, legal
   rights, property value, health, insurance or rent? What personal data does it ask for, where is
   it kept, and which outside services does it call? These decide `legal_domain`, `rules`, `data`
   and `egress` (Step 2). Ask only what the idea does not already answer.

The agent does not sign in to agentskills.co.il or submit the form on the user's behalf. The last
step hands the user a packet to paste.

## Instructions

### Step 0: Check that someone needs it

For a new App, or one that was never submitted, get four answers before you create a repo, draw a
mockup or write code (`references/value.md`): **who** opens it and at what moment, **what they do
today** and why they would switch, **what proof** there is from outside this conversation, and **what
result** they have afterwards. Take them from what the user already said and ask for the rest in one
message.

If any answer is missing or weak, that message is also where you **stop**: say what is missing, name
the closest thing people use today, and offer to narrow the idea or a quick way to get a sign that it
is wanted. Go on without the answers only when the user has read that message and clearly says to build
this idea anyway. "No questions", a deadline or "everyone needs this" came before the message, and
"sounds good" does not say which way to go: ask.

Once the decision is to build, write the answers in `../<name>-listing/VALUE.md`, outside the public
repo, with `not known` where there is none. Never score how useful the App is, and never write the
proof yourself.

### Step 1: Start from the template

New App:

```bash
gh repo create <name> --template skills-il/app-template --public --clone
cd <name> && npm install
git clone https://github.com/skills-il/app-checks ../app-checks
```

Existing repo: clone it and `skills-il/app-checks` side by side. Read `AGENTS.md` in the App
before changing anything: it is the rulebook the checks enforce, and it may be newer than this
skill. Where the two disagree, `AGENTS.md` wins.

Keep the repository public and keep the MIT `LICENSE`: Apps are listed only under MIT. Use the
same slug for the repository and for `name` in `APP.md` (lowercase words and hyphens, at most 60
characters), and keep the template's `.gitignore`: it already excludes `.vercel/`, `.next/`,
`node_modules/` and `.env*`.

### Step 2: Decide the manifest

Fill in `APP.md` using `references/manifest-decisions.md`: whether the idea is an App at all,
`name` (fixed once a version is approved, never a protected professional title),
`legal_domain` and `rules`, `data`, `egress`, `demo.mode`. Leave `demo.url` pointing at a
placeholder `https://<name>.vercel.app` until Step 6.

Decide where the App keeps its data now, with `references/storage.md`: memory, the browser, or a
database (Supabase unless there is a reason not to). People run the App on their own accounts, so
with a database you ship the tables, the script that creates them on deploy, sign-in, the access
policies, and a setup guide for someone who does not write code.

Then rewrite `SPEC.md` (purpose, users, behaviour, data, demo mode, out of scope) and
`PROMPTS.md` (the prompts that build and change this App, shown on the listing) for this App.
Add App-specific notes at the end of `AGENTS.md` and keep the rest.

### Step 3: Agree on the design, then build to the rules

The template's look is a placeholder, and an App that keeps it looks unfinished even when every check
passes. Follow `references/design.md` before you write the screens:

1. Write the five-line brief: who opens it, the one question they come with, what they do most often,
   an object from their world to borrow the look from, and the one memorable element.
2. Choose the colours (light and dark), the fonts (from npm, with Hebrew letters) and the layout for
   a phone and for a wide screen.
3. Make a mockup of the main screen outside the repo, with the real Hebrew texts and sample data.
   Screenshot it at 390 and 1280 pixels wide, fix what looks wrong, show it to the user and wait for
   a yes. When the user asked for no questions, choose and say what you chose.
4. Build every page and state in that look (empty, error, over a limit, sign-in, dark mode), then
   look at screenshots of each.

Now replace the example bill splitter with the App. The MUST rules from `AGENTS.md`, with the parts
agents usually get wrong:

| Rule | Where agents slip |
|---|---|
| `<html lang="he" dir="rtl">` in `app/layout.tsx` | Switching it for an English toggle. Keep Hebrew as the default; add English inside the page if needed |
| Logical CSS only | `margin-left`, `left:`, `text-align: left`, Tailwind `ml-`/`pl-`. Use `margin-inline-start`, `inset-inline-end`, `ms-`/`ps-` |
| Demo mode | Sample data must be invented and Israeli (names, shekels, cities), the banner stays, and nothing is stored or sent to a paid service when `DEMO_MODE` is true |
| `<LegalNotice>` (regulated domains) | Rendering it under the result, or restyling it smaller. It goes above the result at the size the component sets |
| `rules.json` + `getRule()` | A rate written inline "just for now", or an entry left blank without fetching its source. Every figure that changes by law or year is read from `rules.json`, fetched from its official page now (shape in `references/manifest-decisions.md`) |
| `<DataLabel>` | Props that drift from `data` in `APP.md` after a feature adds a field |
| Data in a database | Treating a signed-in account as proof. Supabase lets anyone sign up, so every policy also checks a `members` table that only the server fills |
| Accessibility | Inputs without a `<label>`, icon buttons without a name, targets under 44px, the `app/accessibility/page.tsx` placeholders left unfilled |
| No secrets | An API key in code or in `.env` committed. Declare names in `deploy.env`; values go in Vercel |
| One lockfile | Deleting `package-lock.json`, mixing npm and pnpm, or adding a package without committing the updated lockfile (the checks install with `npm ci`, which fails when they disagree) |
| Demo switch | Reading it as `process.env[name]`: Next.js inlines only the literal `process.env.NEXT_PUBLIC_DEMO_MODE`, so keep `lib/demo.ts` as it is |

When you fix an existing App, hand back the changed files themselves (the full `APP.md`, the edited
component, `rules.json`, the page with `<LegalNotice>` placed above the result), not a description
of what to change.

Update the e2e tests in `e2e/` so they test this App (they keep the axe, RTL, no-storage and
CSP checks).

### Step 4: Loop the validator until it passes

```bash
node ../app-checks/tools/app-validator.cjs . --local --json
```

Fix every error by its `code` using `references/validator-codes.md`, then run it again. Repeat
until exit 0. Exit 2 means the validator itself failed: never treat it as a pass. Fix every
warning you can. Warnings do not block approval, but the reviewer reads each one before deciding, so
explain any you keep in the reviewer notes.

If `app-checks` was cloned a while ago, `git -C ../app-checks pull` first: the site checks
submissions with the current validator.

### Step 5: Build and test in demo mode

```bash
NEXT_PUBLIC_DEMO_MODE=1 npm run build
npx playwright install chromium   # first time only; on Linux: npx playwright install --with-deps chromium
npm run test:e2e
```

Both must pass. Then commit, and reproduce the build the site runs on submission, which installs
with `npm ci --ignore-scripts` and runs `next build` with none of your environment variables. The
script builds the last commit in a temporary folder, so no `.env` file, shell variable or
`~/.npmrc` leaks in, and your own `node_modules` and `.next` stay as they are:

```bash
git add <files> && git commit -m "..."     # it builds the last commit, so commit first
bash <skill>/scripts/site_build.sh          # exit 0 build passed; non-zero: uncommitted changes or build failed
```

If it fails here, it fails on the site: usually a package that needs its install script, or code
that expects a variable at build time. The site's checks also scan for secrets and dependencies:
any gitleaks finding fails (anywhere in the repo, tests and sample data included; `gitleaks:allow`
comments and an App's own `.gitleaksignore` are ignored), and any critical `npm audit` finding
fails while a high one is flagged. Before pushing, run `npm audit` and, if gitleaks is installed,
`gitleaks dir . --config ../app-checks/tools/gitleaks.toml --ignore-gitleaks-allow`. Then push. The template's GitHub Actions workflow runs the validator and the
same tests on every push to `main` and every pull request: open the run (`gh run list`, `gh run view --log-failed`) and fix what it
reports before going on.

### Step 6: Deploy the Live demo to Vercel

The demo is a Vercel project built from this repo with `NEXT_PUBLIC_DEMO_MODE=1` in its
**Production** environment. Set the variable BEFORE the first deploy: a new project's first
deployment is always a production one. With the CLI (version 64.6.0 or later for
`--environment`), from the App folder:

```bash
vercel link --yes --project <name>             # create or pick the project, do not deploy yet
echo 1 | vercel env add NEXT_PUBLIC_DEMO_MODE --environment production
vercel --prod                                  # run on main, at the commit you will tag
```

Or import the repository in the Vercel dashboard and add the variable for Production in the
import screen's Environment Variables before pressing Deploy. Never use `vercel deploy
--temporary`: an unclaimed temporary deployment expires and the listing loses its demo.

Then:

1. Find the project's production domain in the Vercel dashboard (Domains):
   `https://<project>.vercel.app`. Vercel also shows a generated production URL,
   `https://<project>-<scope>.vercel.app`, and per-deployment URLs with a hash or `-git-`. Those
   fit the `demo.url` pattern or look like it, but new projects protect them with Vercel
   Authentication, so the site's iframe cannot load them. `.vercel.app` names are first come,
   first served: if the project name was taken, the domain differs from the project name, so read
   it back instead of assuming it.
2. `NEXT_PUBLIC_` variables are baked in at build time, and existing deployments keep their old
   values. If the variable was added or changed after a deploy, redeploy.
3. Check the domain anonymously: `curl -sI https://<project>.vercel.app` must answer `200`, not
   `401` or a redirect to vercel.com. Open it in a private window: it shows the demo banner and the
   sample data. If it asks to log in, the protection level covers production ("All Deployments");
   set it back to Standard Protection in Settings, Deployment Protection.
4. Put the domain in `demo.url` in `APP.md`, run the validator again, commit and push.

The demo is shown inside agentskills.co.il, so keep the template's `headers()` in
`next.config.ts`: its `frame-ancestors` lets only the site frame the demo.

### Step 7: One real job, then protect the version tags

The demo is full of invented data, so it hides how hard it is to start. Before tagging, someone other
than you (the user, if the App is for them) does one whole real job, from empty and with their own information, in a working copy
**without demo mode** (Part 2 of `references/value.md`). Fix what stopped them and fill in the `Real
task` line of `VALUE.md`. Your own run and the e2e tests do not count. If nobody has done it yet, give
the user the working copy and the three questions, and say the App is built but not ready to submit. Do
the rest of this step while you wait, and do not start Step 8.

The site accepts a submission only when the repository has an active tag ruleset covering `v*`
that has all three rules: Restrict deletions, Block force pushes and Restrict updates (without the
last one a tag can still be moved forward). Create it with the command in
`references/tag-ruleset.md` (or the UI steps there), and leave its bypass list empty:
anyone on it can move the tag.

Turn on GitHub secret scanning for the repository too (a repo admin can see and change it). The
site reads the setting through the Skills IL Apps GitHub App, which asks for "Secret scanning
alerts: read" for this alone; accept it when GitHub asks:

```bash
gh api -X PATCH repos/<owner>/<name> -f 'security_and_analysis[secret_scanning][status]=enabled'
gh api repos/<owner>/<name> --jq .security_and_analysis.secret_scanning.status   # enabled
```

### Step 8: Tag the release

```bash
git tag -a v1.0.0 -m "v1.0.0"
git push origin main v1.0.0
```

Tag names are `v` plus 1 to 63 of letters, digits, `.`, `_`, `-`. The site pins the App to the
commit this tag points at. **Never move or delete a tag once it is pushed**, even before you submit
and even to fix a typo: others may already have fetched it, the submit form refuses a tag that
moved after it read it, and after approval the App is paused the moment its approved tag moves. A fix is a new commit and a new tag (`v1.0.1`),
submitted through the same form.

### Step 9: Readiness check

```bash
python3 <skill>/scripts/check_ready.py --app . --app-checks ../app-checks --tag v1.0.0 \
  --value ../<name>-listing/VALUE.md
```

It runs the validator on exactly the tagged commit (not your working folder, so untracked files and
local build folders do not hide a problem), and checks what the validator cannot see: the validator
build matches its published hash, the tag exists, is pushed and points where you think, the repo is public and MIT, the tag ruleset meets the
site's test, and the Live demo answers 200 without a login, can be framed by agentskills.co.il, is
Hebrew RTL and shows the template's demo banner (so it was built in demo mode). It
also checks that `VALUE.md` is filled in, not that it is true. Exit 0 ready, 1 fix every FAIL, 2 something could not be
checked (never a pass). Add `--json` for machine-readable output.

### Step 10: Listing images and the submission packet

Capture the screenshots from the Live demo, and render a logo from an SVG you draw (a simple shape
or letter on a solid colour, no text that becomes illegible at small size):

Keep the logo SVG, the images and `SUBMISSION.md` in a folder next to the App, not inside it, so
the tagged repo stays untouched:

```bash
node <skill>/scripts/capture_listing_images.mjs --url https://<label>.vercel.app --out ../<name>-listing --logo-svg ../<name>-listing/logo.svg
python3 <skill>/scripts/check_ready.py --app . --app-checks ../app-checks --tag v1.0.0 \
  --value ../<name>-listing/VALUE.md --logo ../<name>-listing/logo.png --mobile ../<name>-listing/screenshot_mobile.png --desktop ../<name>-listing/screenshot_desktop.png
```

Capture the demo's untouched first screen: the weekly demo check loads it the same way (1440x900,
fresh browser) and compares it with this desktop screenshot, and a difference over 15% swaps the
demo for the screenshot on the site. The weekly check renders with Chromium on Linux, whose
system fonts differ from macOS and Windows, so a screenshot taken elsewhere may already differ a
little (not measured); keep the first screen simple, and capture on Linux if you can. The images
are uploaded in the form. Check the
listing names, descriptions, logo and screenshots for protected professional titles (lawyer,
accountant, appraiser, tax or investment advisor, doctor, in Hebrew and English): the rule for
`name` applies to every one of them. Then write
`SUBMISSION.md` (format below) and hand it to the user with the steps in
`references/submission.md`.

## Output

`../<name>-listing/SUBMISSION.md`, outside the repo, for the user to paste into
agentskills.co.il/apps/submit:

```markdown
# Submission: <name>

Repository: https://github.com/<owner>/<name>
Tag: v1.0.0 (commit <sha>)
Live demo: https://<label>.vercel.app

## Listing
- Name (Hebrew, up to 80): ...
- Description (Hebrew, up to 2000): ...
- Name (English, optional): ...
- Description (English, optional): ...
- Category: <one Skills IL category slug>
- Video (optional, YouTube or Loom link): ...

## Images (../<name>-listing/)
- logo.png 512x512
- screenshot_mobile.png 780x1688
- screenshot_desktop.png 1440x900

## Reviewer notes (up to 2000)
<who uses it, what they did before, and what the person in the real job said (roles, no names); "no
proof yet that people want it", when VALUE.md says so; what the App does in one line; how to try it in the demo; any
outside service and why it is needed>

## Readiness
<the check_ready.py summary lines>
```

## Examples

### Example 1: A new general App

User says: "Build me an app that makes a packing list for a trip in Israel, by season and days, and
get it listed on agentskills.co.il. I take a youth group out every month, I copy last month's list
from WhatsApp, and in the last trip we had no water filter. The other two guides want it too."

Actions:
0. All four answers are in the message: a youth guide the week before a monthly trip; copying an old
   WhatsApp list; the last trip and two more guides; a full list for this trip. `Decision: build`.
1. Screen: an interactive page with its own result, not a calculation from a few numbers: an App.
2. `gh repo create trip-packing-list --template skills-il/app-template --public --clone`.
3. `APP.md`: `legal_domain: general`, `rules: none`, `data: {personal: [], stored_in: browser}`
   (outside demo mode the list is saved in localStorage; in demo mode nothing is saved), `egress: []`,
   `demo.mode: sample-data`.
4. Build the list generator, a demo with a 3-day Galilee trip in spring, `<DataLabel
   personal={[]} storedIn="browser" />`.
5. Validator: `egress_dynamic_host` on `` `${item.name}: ${item.qty}` `` in the list renderer.
   Changed to `` `${item.name} (${item.qty})` ``. Second run: exit 0.
6. Deploy, `demo.url: https://<project>.vercel.app` (here the project is `trip-packing-list`). The
   user packs for the real next trip in a copy without demo mode, cannot find how to add an item of
   their own, and finishes after the fix. Ruleset, `v1.0.0`, readiness: READY.
7. Images captured, `SUBMISSION.md` written, handed to the user.

### Example 2: A regulated App the validator refused

User says: "The submit page says my severance calculator failed the checks. Fix it."

Actions:
1. Run the validator. Errors: `manifest_invalid` (`/rules` must be `file` once the domain is
   regulated, so the form refuses the manifest outright), `regulated_needs_rules` (APP.md says `legal_domain: employment`,
   `rules: none`) and `legal_notice_missing`. Warning: `undeclared_rules` on a hard-coded monthly
   salary ceiling in `lib/calc.ts`.
2. Set `rules: file`. Create `rules.json` with that ceiling, its official `source_url` and
   `effective_from`, read on the source page, never from memory; read it with `getRule()`.
3. Render `<LegalNotice>` above the result: not a substitute for a lawyer or a payroll
   professional, the source of each figure, the date checked.
4. Validator: exit 0 with no warnings (the `undeclared_rules` warning is gone once the figure is in
   `rules.json`). Rebuild, redeploy, and tag `v1.0.1` (the refused `v1.0.0` stays as is).
5. Readiness: READY. Tell the user to submit the repo again with tag `v1.0.1`.

### Example 3: Readiness fails on the demo

`check_ready.py` prints `[FAIL ] demo is public: ... answers 401 behind a Vercel login`.
Turn off Vercel Authentication for production in the project's Deployment Protection settings,
then rerun. Nothing in the repo changes, so the tag stays.

### Example 4: An idea that stops at Step 0

User says: "A daily water and mood tracker with an inspiring sentence, really beautiful. Let's start."

Reply, and nothing is created: "Before I build: phones and free apps already track water and mood, and
I don't see yet why someone would move to this one. Who would open it, and when? Do you have someone
who tried to track this and gave up? If it came from something you do with other people, such as a
clinic, a class or a team, tell me about that, because an App for that moment may be worth building.
If you want this one anyway, say so and I will build it, and the reviewer will be told there is no
proof yet that people want it."

## Bundled Resources

| File | What it is |
|---|---|
| `scripts/check_ready.py` | Readiness check: validator build hash and result, tag, ruleset, public MIT repo, Live demo (login wall, framing, RTL, banner), `VALUE.md` filled in, image sizes. Exit 0/1/2 |
| `scripts/site_build.sh` | Builds the last commit the way the site does (clean install without install scripts, no environment). Exit 0 or non-zero |
| `scripts/capture_listing_images.mjs` | Captures the mobile (780x1688) and desktop (1440x900) screenshots from the demo and renders the 512x512 logo from an SVG, with the App's own Playwright |
| `scripts/test_check_ready.py` | Unit tests for the readiness check |
| `references/value.md` | The four questions before building, when to stop, `VALUE.md`, and the real job before the tag |
| `references/manifest-decisions.md` | App or not, `name`, `legal_domain` and `rules`, `data`, `egress`, `demo`, `deploy` |
| `references/design.md` | The design brief, defaults to avoid, the mockup, the states to build and how to check them by looking |
| `references/storage.md` | Memory, browser or database: how to choose, and what an App with a database ships |
| `references/validator-codes.md` | Every validator error and warning code with its fix |
| `references/tag-ruleset.md` | The ruleset the site requires: `gh api` command and UI steps |
| `references/submission.md` | The submit form's fields, limits and what happens after submitting |
| `references/domain-checklist.md` | Coverage checklist this skill is reviewed against |

## Reference Links

| Source | URL | What to Check |
|---|---|---|
| App template | https://github.com/skills-il/app-template | `AGENTS.md`, the current rules and manifest schema |
| App checks and validator | https://github.com/skills-il/app-checks | `tools/app-validator.cjs`, `tools/SOURCE.md` |
| Fontsource | https://fontsource.org/docs/getting-started/install | Package names, and importing only the weights in use |
| GitHub rulesets REST API | https://docs.github.com/en/rest/repos/rules | Request body for `POST /repos/{owner}/{repo}/rulesets` |
| GitHub CLI `gh repo create` | https://cli.github.com/manual/gh_repo_create | `--template`, `--public`, `--clone` |
| Vercel environment variables | https://vercel.com/docs/environment-variables | Per-environment scope, redeploy after a change |
| Vercel deployment protection | https://vercel.com/docs/deployment-protection | Which deployments Vercel Authentication covers |
| GitHub: creating rulesets | https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/creating-rulesets-for-a-repository | UI path for a tag ruleset, "Restrict deletions", "Block force pushes", "Restrict updates" |

## Gotchas

- **A tidy idea is not a needed one.** Agents see "tracker" or "planner", confirm it is an App, and
  start building. That answers what it is, not who will open it a second time. Do Step 0 first.
- **Passing every check says nothing about how the App looks.** Agents keep the template's page, put
  each thing in the same bordered card, and stop when the tests are green. Do the design part of
  Step 3 first, and open the screenshots yourself before saying it is done.
- **A string that opens with a substitution and a colon fails egress.** `` `${a}: ${b}` `` anywhere in code (UI text, a
  log line, a test) is read as `scheme:host` and fails `egress_dynamic_host`. Agents write this
  pattern constantly. Use `` `${a} (${b})` `` or put the colon in JSX.
- **Every `https://` string is egress, even in tests and constants.** Only `href` on `<a>`,
  `<area>` or `Link` from `next/link` is exempt. A source link in a footer component that is not
  one of those counts.
- **The no-title rule covers the App's agent files too.** `AGENTS.md`, `PROMPTS.md` and `SPEC.md`
  are part of what a reviewer reads, alongside the listing. Keep protected titles out of them, avoid
  `advisor`/`יועץ` and `appraisal`/`שמאות` in the App's name altogether, and with
  `legal_domain: general` keep the language of documents for an authority or a court, or of what the
  user is entitled to, out of those files: if the App needs it, its `legal_domain` is not `general`.
- **The demo URL is the project's production domain, `<project>.vercel.app`.** Agents copy the
  deployment URL `vercel` prints (with a hash or `-git-main-`) or the generated
  `<project>-<scope>.vercel.app`. All of these pass the schema, but they sit behind Vercel
  Authentication, so the demo never loads on the site.
- **`NEXT_PUBLIC_DEMO_MODE` is baked in at build.** Setting it after deploying does nothing until a
  redeploy, and a new project's first deploy is always production, so `vercel` before `vercel env
  add` ships a demo that runs as the real App and may call a paid service.
- **Do not add a "Restrict creations" rule to the tag ruleset.** It blocks the owner's own next
  tag. The site needs the other three rules only.
- **The demo follows `main`.** With the repo connected to Vercel, every push to `main` redeploys
  the demo. After approval, a visible change pushed before the new version is approved makes the
  weekly demo check (which compares against the approved screenshot) swap the demo for the
  screenshot. Develop on a branch, and merge to `main` when you tag and submit.
- **Vercel's Hobby plan is for personal, non-commercial use** under Vercel's terms, and Vercel can
  remove Hobby deployments. If the App is commercial, tell the user to check Vercel's terms and
  plans before deploying the demo on Hobby.
- **The demo must look the same every week.** Sample data built from today's date, random values
  or an animation still running after two seconds makes the weekly comparison drift, and the site
  swaps the demo for its screenshot. Keep the demo's first screen fixed.
- **A rule that ends breaks the page.** `getRule()` throws when no entry in `rules.json` is in force
  on the day. When a rate changes, add the new figure as a second entry with the same `key` and
  its own `effective_from`, and keep the old one with its `effective_until` set to the day before:
  `getRule()` picks the one in force on the date. An entry with no `effective_until` is open-ended,
  so leaving the old one open makes the two overlap. Periods of one key must not overlap, both ends
  counting (the validator rejects that with
  `rules_file_invalid`). Submit the new version before the old `effective_until` passes.
- **`frame-ancestors` only works as an HTTP header.** Moving the CSP into a `<meta>` tag silently
  drops it; keep the template's `headers()`.
- **Moving a tag pauses the App.** With Restrict updates in the ruleset, pushing a moved `v1.0.0`
  (`git tag -f`) is refused. Without it, moving a tag forward to a later commit is a fast-forward
  that goes through, and after approval it pauses the listing. Always tag a new version.
- **A ruleset with only some of the three rules is not enough.** A missing Restrict updates, which
  the GitHub screen does not select for you, a ruleset left **Disabled** (the status a new ruleset starts
  with in the UI), or a pattern like `release-*` all fail the site's check.
- **`general` is not a way around review.** Declaring `general` for an App that computes tax or
  wages raises `general_looks_regulated`, and the reviewer sees it. The legal scan the site runs is
  wider than the validator: Hebrew words about preparing or filing documents, form numbers, and
  professional titles (accountant, broker, architect, פסיכולוג, תזונאי and more) are flagged, and
  English titles match inside words, so "architecture" counts as "architect". A flag does not block
  approval, but the reviewer sees a failed legal check; reword what you can and explain the rest.

## Troubleshooting

| Symptom | Cause | Fix |
|---|---|---|
| Validator exits 2 | The validator itself failed, not your App. Usually a wrong path to the App or to `tools/app-validator.cjs` | Check both paths and read stderr |
| `check_ready.py`: validator build does not match | The `app-checks` clone was edited (the hash check cannot tell a stale clone, so pull anyway before each run) | Re-clone `skills-il/app-checks` |
| `check_ready.py`: `CERTIFICATE_VERIFY_FAILED` | This Python cannot find CA certificates to check the site's TLS certificate (common with some macOS Python installs; not reproduced on every setup) | The script retries with `curl` automatically; if curl is missing too, install certificates for that Python or use another Python |
| Demo answers 404 | `demo.url` names a project that does not exist, or the first production deploy has not finished | Compare `demo.url` with the domain shown in the Vercel project |
| Demo shows no banner | Demo mode was not set for Production at build time | Add the variable for Production and redeploy |
| `gh api` returns 403 or 404 on rulesets | Not reproduced; most likely the logged-in account is not an admin of the repo, `gh` is logged in to another account, or the token lacks the rights | `gh auth status`; create the ruleset in the UI (`references/tag-ruleset.md`), or ask the repo owner |

Messages from the submit form and the reviewer: the table at the end of `references/submission.md`.
