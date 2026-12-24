# Domain Coverage Checklist: app-creator
Generated: 2026-12-20 via research on: GitHub Docs (repository rulesets: about, creating, available rules, REST `repos/rules`; creating a repository from a template), GitHub Changelog (2024-05-29 tag protections sunset notice), GitHub CLI manual (`gh repo create`), Vercel Docs (environment variables, `vercel env`, `vercel deploy`, deployments/environments, generated URLs, working with domains, deployment protection, Vercel Authentication, Hobby plan, fair use), Vercel Terms of Service, Vercel KB (alias errors), Vercel Community (vercel.app squatting thread), Next.js environment variables guide, Playwright docs (screenshots, emulation), git-scm (git-tag, Pro Git "Tagging"), MDN (CSP `frame-ancestors`), npm docs (package-lock.json, npm ci), and the two skills-il repos (`skills-il/app-template`: AGENTS.md, README.md, APP.md, docs/app-manifest.schema.json, next.config.ts, package.json; `skills-il/app-checks`: README.md, tools/SOURCE.md).

Evidence for every external claim: `evidence.json` in this folder.

## Must cover (core)

- [ ] Someone needs it, checked before any repo, design or code: who and when, what they do today and why switch, proof from outside the conversation, the result. A weak answer stops the work, and only a go-ahead given after the user saw what is missing continues it, marked as built without proof. source: owner decision, 2026-12-24 . why core: every other check passes on an App nobody will use.
- [ ] One real job before the tag, by a person who is not the agent, from empty, with their own information, in a copy without demo mode. source: owner decision, 2026-12-24 . why core: the demo opens full and hides how hard it is to start.
- [ ] Create the repo from the template, public: `gh repo create <name> --template skills-il/app-template --public --clone` (or "Use this template" then "Create a new repository" in the UI). source: https://cli.github.com/manual/gh_repo_create , https://docs.github.com/en/repositories/creating-and-managing-repositories/creating-a-repository-from-a-template . why core: the checks fetch the App by repository, rulesets on GitHub Free exist only for public repos, and `skills-il/app-template` is confirmed `is_template: true`, public, default branch `main`.
- [ ] Prerequisites: `gh` authenticated (`gh auth status`), Node 22+ (`engines.node >=22` in template package.json), npm, git, a Vercel account and the Vercel CLI (or Git integration). source: app-template package.json; https://vercel.com/docs/cli/deploy . why core: every later step shells out to these.
- [ ] Read AGENTS.md first and keep it; follow its MUST list (Hebrew RTL `<html lang="he" dir="rtl">`, logical CSS, demo mode, LegalNotice above result when `legal_domain` is not `general`, rules in `rules.json` read via `getRule()`, DataLabel matches APP.md `data`, accessibility incl. 44px targets and a real contact on `app/accessibility/page.tsx`, no secrets, one committed lockfile, no `node_modules`/`.next`/`.vercel`, no symlinks, no file over 512 KB). source: https://github.com/skills-il/app-template (AGENTS.md) . why core: any MUST breach is rejected by the automated checks before a human looks.
- [ ] APP.md frontmatter per schema: `name` (lowercase-hyphen, max 60), `description` 10 to 300 chars, `license: MIT`, `template: skills-il/app-template@1`, `stack: nextjs`, `demo.url` + `demo.mode` (`sample-data` or `canned-ai`), `rules` (`none` or `file`, MUST be `file` when `legal_domain` is not `general`), `legal_domain`, `data.personal` + `data.stored_in` (`none`/`browser`/`user-database`), `egress` (every host contacted). source: app-template docs/app-manifest.schema.json + AGENTS.md . why core: schema validation is the first validator gate.
- [ ] Egress honesty: every `https://` address in code counts (except link `href`); a URL built at run time from variables is rejected, including a `${x}: ${y}` substitution right before a colon. source: AGENTS.md . why core: a common agent-written pattern that fails validation for a non-obvious reason.
- [ ] SPEC.md and PROMPTS.md filled and true to the code. source: AGENTS.md . why core: SPEC is reviewed against the code; PROMPTS is shown on the listing.
- [ ] Design before building: a brief from the App's own subject, a mockup of the main screen the user approves, every state built in the same look (empty, error, bad result, sign-in, dark) and checked in screenshots at 390 and 1280 wide. source: owner decision, 2026-12-23, after the first App passed every check and still looked bad . why core: the checks do not see how an App looks.
- [ ] Run the validator from a clone of `skills-il/app-checks`: `node <app-checks>/tools/app-validator.cjs . --local`; exit 0 pass, 1 fail, 2 validator broke (never a pass). source: AGENTS.md, app-checks README . why core: this is the same validator the submission checks run.
- [ ] `NEXT_PUBLIC_DEMO_MODE=1 npm run build` then `npm run test:e2e` (Playwright; install browsers with `npx playwright install` first if missing). source: AGENTS.md, README.md . why core: the submission `build` job runs `next build`; e2e covers a11y and privacy.
- [ ] `NEXT_PUBLIC_DEMO_MODE` is inlined at build time, so it must be set in the Vercel Production environment BEFORE the production build, and any change needs a new production deployment. source: https://nextjs.org/docs/app/guides/environment-variables , https://vercel.com/docs/environment-variables . why core: a demo built without it opens on the real (non-demo) path, stores data or calls paid services, failing the Live demo rules.
- [ ] Set the env var for Production: dashboard (Settings, Environment Variables, tick Production) or `echo 1 | vercel env add NEXT_PUBLIC_DEMO_MODE --environment production` (CLI 64.6.0+), then `vercel --prod`. source: https://vercel.com/docs/cli/env , https://vercel.com/docs/cli/deploy . why core: Preview-only scope does not reach the production URL.
- [ ] The first deployment of a new Vercel project is always a production deployment, even without `--prod`. source: https://vercel.com/docs/deployments/environments . why core: if the agent runs `vercel` before adding the env var, production is live without demo mode; the fix is add var then `vercel --prod`.
- [ ] `demo.url` must be the project's production domain `https://<label>.vercel.app` (one label, no path), NOT the unique deployment URL `<project>-<hash>-<scope>.vercel.app` and NOT the generated production URL `<project>-<scope>.vercel.app`. Read the real domain from the project Domains page (or `vercel project inspect` / deploy output "Aliased"). source: https://vercel.com/docs/deployments/generated-urls , app-template schema . why core: `<project>-<scope>.vercel.app` passes the regex but is restricted under the default Standard Protection and is served with `x-robots-tag: noindex`.
- [ ] Production domain must be publicly reachable: verify with an unauthenticated `curl -sI https://<label>.vercel.app` (expect 200, not 401 or a redirect to vercel.com/login) and that the CSP header is present. source: https://vercel.com/docs/deployment-protection . why core: the Live demo iframe and the weekly demo-health job load the page anonymously.
- [ ] Keep the template's `frame-ancestors 'self' agentskills.co.il *.agentskills.co.il` header in next.config.ts (HTTP header, not `<meta>`). source: https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Content-Security-Policy/frame-ancestors , app-template next.config.ts . why core: removing it either blocks the site's iframe (if tightened) or lets anyone frame the demo; `frame-ancestors` is ignored in `<meta>`.
- [ ] Tag ruleset: target `tag`, enforcement `active`, `conditions.ref_name.include: ["refs/tags/v*"]`, rules `deletion`, `non_fast_forward` and `update` (the site requires all three), via Settings, Rules, Rulesets, New tag ruleset, or `gh api --method POST repos/{owner}/{repo}/rulesets` with a JSON body (`--input`). `target` defaults to `branch`, so it must be set explicitly. source: https://docs.github.com/en/rest/repos/rules , https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/available-rules-for-rulesets . why core: the submission requires tags to be immutable so the pinned version cannot be swapped.
- [ ] Verify the ruleset exists and is active: `gh api repos/{owner}/{repo}/rulesets` then `gh api repos/{owner}/{repo}/rulesets/<id>`. source: https://docs.github.com/en/rest/repos/rules . why core: a ruleset left `disabled` (or created with default `branch` target) silently protects nothing.
- [ ] Annotated tag on the intended commit: commit and push all work first, then `git tag -a v1.0.0 -m "v1.0.0"` and `git push origin v1.0.0` (git push does not send tags by default). source: https://git-scm.com/book/en/v2/Git-Basics-Tagging . why core: the submission pins a tagged version; an unpushed tag does not exist on GitHub.
- [ ] Screenshots with Playwright of the production demo: `browser.newContext({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 2 })`, `page.screenshot({ path })` (no `fullPage` for a fixed frame), plus a desktop shot. source: https://playwright.dev/docs/emulation , https://playwright.dev/docs/screenshots . why core: the listing needs screenshots and the weekly health check compares the demo (at 1440x900) with the approved screenshot.
- [ ] Submit at agentskills.co.il/apps/submit with the repo and tag. source: AGENTS.md . why core: the end of the workflow.
- [ ] Lockfile committed (`package-lock.json`), single lockfile. source: https://docs.npmjs.com/cli/v11/configuring-npm/package-lock-json , AGENTS.md . why core: the checks install from the lockfile with install scripts off and run `npm audit` from it.

## Should cover (advanced / edge cases)

- [ ] Vercel project name collision: `.vercel.app` names are first-come, first-served and cannot be reserved; if the name is taken (by another project or a team slug) Vercel assigns a different label. Always read the actual domain back after deploy and put THAT in `demo.url`; to get a nicer label, rename the project or pick another name. source: https://vercel.com/docs/domains/working-with-domains .
- [ ] Adding a taken alias fails with "The chosen alias <xyz>.vercel.app is already in use." source: https://vercel.com/kb/guide/how-to-resolve-alias-errors-on-vercel .
- [ ] Deployment Protection defaults: new projects start with Standard Protection + Vercel Authentication, which leaves production domains public but restricts preview URLs, unique deployment URLs and the generated production URL. If the team default or the user chose "All Deployments", the production domain is also behind Vercel login: switch to Standard Protection (or None) under Settings, Deployment Protection. source: https://vercel.com/docs/deployment-protection , https://vercel.com/docs/deployment-protection/methods-to-protect-deployments/vercel-authentication .
- [ ] Env var added or changed after a deploy has no effect until a new deployment; existing deployments keep the old value. source: https://vercel.com/docs/environment-variables .
- [ ] Preview vs Production scopes: Preview applies to non-production branches and plain `vercel`; Production to the production branch and `vercel --prod`. Ticking only Preview is a classic miss. source: https://vercel.com/docs/environment-variables .
- [ ] Git integration path: with the repo connected, pushing to `main` triggers a production deployment by default, so a later push also redeploys the demo (keep demo mode intact on `main`). source: https://vercel.com/docs/deployments/environments .
- [ ] `vercel deploy --temporary` (no login) deploys to production but unclaimed deployments expire: never submit a temporary URL; claim it or log in. source: https://vercel.com/docs/cli/deploy .
- [ ] `NEXT_PUBLIC_` must be read by its full literal name; `process.env[name]` is not inlined. source: https://vercel.com/docs/environment-variables , https://nextjs.org/docs/app/guides/environment-variables .
- [ ] Hobby plan terms: Vercel's Terms limit Hobby to "personal or non-commercial use", Vercel can remove Hobby deployments without notice, and can pause a Hobby team over its usage limits. A commercial App (or one run by a business) should be on Pro; a paused or removed demo gets swapped for its screenshot by the health check. source: https://vercel.com/legal/terms , https://vercel.com/docs/limits/fair-use-guidelines .
- [ ] Repo must stay public: on GitHub Free rulesets are only available in public repositories, and the checks fetch the repo by ID. source: https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/about-rulesets .
- [ ] Tag points at the commit you mean: run validator, build and e2e on the exact commit, `git status` clean, `git log -1` before tagging; check with `git ls-remote --tags origin v1.0.0`.
- [ ] Never move or delete a pushed tag (with the `update` rule the ruleset refuses it, and git's own guidance is "use a different name"). Updating the App = new commit, new tag (`v1.0.1`, `v1.1.0`), resubmit. source: https://git-scm.com/docs/git-tag (On Re-tagging), ruleset rules.
- [ ] Ruleset tag pattern uses fnmatch; `*` does not match `/`. `refs/tags/v*` covers `v1.0.0`. Do not add a `creation` rule, or you block your own future tags (no bypass actor on a personal repo by default). source: https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/creating-rulesets-for-a-repository , https://docs.github.com/en/rest/repos/rules .
- [ ] `evaluate` enforcement is Enterprise only; use `active`. source: https://docs.github.com/en/rest/repos/rules .
- [ ] `gh api` auth scope: creating a ruleset needs admin rights on the repo (the owner has them); the exact token permission was not verified in this research, so if `gh api` returns 404/403, fall back to the UI. source: https://docs.github.com/en/rest/repos/rules .
- [ ] Repo name rules: max 100 chars, ASCII letters, digits, `.`, `-`, `_`. APP.md `name` is stricter (lowercase-hyphen, 60). Pick one slug that satisfies both, and ideally the same Vercel project name so the label matches. source: https://docs.github.com/en/repositories/creating-and-managing-repositories/creating-a-repository-from-a-template , app-template schema.
- [ ] Long or domain-like Vercel project names get truncated (63-char label) or shortened (`www-company-com` to `company`). source: https://vercel.com/docs/deployments/generated-urls .
- [ ] `npm ci` fails if the lockfile and package.json disagree: run `npm install` and commit the updated lockfile after adding deps. source: https://docs.npmjs.com/cli/v11/commands/npm-ci .
- [ ] Do not commit `.vercel/` (created by `vercel link`) or `.env*` files; the checks scan every file for secrets with gitleaks. source: AGENTS.md, app-checks README.
- [ ] Validator exit 2 means the validator itself broke (wrong Node, bad clone): never treat as pass; re-clone app-checks and use Node 22. source: AGENTS.md, app-checks tools/SOURCE.md.
- [ ] `legal_domain` honesty and `rules: file` with `source_url` + `effective_from` in `rules.json` for anything with law-driven figures. source: AGENTS.md.
- [ ] `canned-ai` demo mode for Apps that call a model: recorded answers, no paid call in demo. source: AGENTS.md.
- [ ] Demo health: weekly 1440x900 load compared with the approved screenshot; a large pixel change (the threshold is `MAX_DIFF_RATIO` in skills-il/app-checks `scripts/lib.mjs`) is `diff`, so a redesign after approval should come with a new version and screenshots. source: app-checks README.
- [ ] Template CI (`.github` workflow) runs the validator and tests on push; read its failures before submitting. source: app-template README.

## Out of scope (explicit, with rationale)

- Custom domains for the demo: `demo.url` must be `*.vercel.app` per the schema, so a custom domain cannot be the submitted demo. Users will ask, so the skill answers: "keep the vercel.app domain as demo.url; a custom domain can exist alongside but is not what you submit."
- Other hosts (Netlify, Cloudflare Pages, self-hosting): schema only accepts `vercel.app`. Answer briefly: not accepted for the Live demo.
- Other stacks than Next.js (`stack: nextjs` only in template v1). Answer: not supported in template v1.
- Private repositories: not accepted (checks and rulesets). Answer, not silence.
- Non-MIT licenses: Apps are listed only under MIT. Answer briefly.
- GitHub Releases, Sigstore attestations, signed tags: not required by the submission; a plain annotated tag is enough. Users may ask; say optional.
- Organisation-level rulesets, bypass actors, push rulesets: not needed for a personal App repo.
- Vercel Pro features (Password Protection, Custom Domain Suffix, Deployment Protection Exceptions): not needed; mention only that Password Protection would block the demo.
- Building the App's own business logic (design, features): handled by the user's prompts and AGENTS.md, not by this skill.
- Creating a real database project for the creator: the listing's Live demo is demo mode only and has none. The skill does cover choosing a store and what an App must ship so that whoever deploys it gets a working database (`references/storage.md`).
- Reviewer approval process after submission: done by a person at Skills IL; the skill explains only that checks run automatically and a person approves.

## Known bad figures / common wrong advice

- "Turn on tag protection rules (Settings, Tags)": legacy. GitHub's 2024-05-29 sunset notice: from May 30, 2024 repos without tag protection rules could no longer add them in the UI; on August 30, 2024 all tag protection rules were migrated to tag rulesets and the REST/GraphQL endpoints deprecated. The old docs URL now redirects to "Creating rulesets for a repository". The app-template README still says "turn on tag protection", which should be read as "create a tag ruleset". source: https://github.blog/changelog/2024-05-29-sunset-notice-tag-protections .
- The old tag protection REST endpoints (the `tags/protection` path under a repository) were deprecated on August 30, 2024; do not use them. Use `POST /repos/{owner}/{repo}/rulesets`.
- Omitting `"target": "tag"`: `target` defaults to `branch`, which would create a branch ruleset matching nothing.
- `"include": ["v*"]` vs `"refs/tags/v*"`: the REST docs' example uses full ref names; use `refs/tags/v*`.
- `vercel env add NAME production` (positional): current Vercel docs document `vercel env add NAME --environment production` (CLI 64.6.0+) or the interactive prompt; prefer the documented form.
- "Standard Protection blocks production": false for the project production domain (`<project>.vercel.app` stays public), true for the generated production URL `<project>-<scope>.vercel.app` and for every preview/unique URL. "All Deployments" does block production.
- "Copy the URL `vercel` prints": that is the unique deployment URL (`<project>-<hash>-<scope>.vercel.app`), protected by default and pinned to one build. Use the project domain.
- "Changing NEXT_PUBLIC_DEMO_MODE in the dashboard updates the live site": false, it is inlined at build time; redeploy.
- "Rulesets need a paid plan": false for public repos; GitHub Free includes rulesets in public repositories (private repos need Pro/Team/Enterprise).
- "Force-push the tag to fix it" / `git tag -f`: blocked by the ruleset and against git's own guidance once pushed; cut a new version.
- "Vercel Hobby is fine for anything free": the Terms restrict Hobby to personal or non-commercial use.
- Setting `frame-ancestors` in a `<meta>` tag: ignored by browsers for this directive.

## Authoritative sources

- GitHub CLI `gh repo create`: https://cli.github.com/manual/gh_repo_create
- Creating a repository from a template: https://docs.github.com/en/repositories/creating-and-managing-repositories/creating-a-repository-from-a-template
- About rulesets: https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/about-rulesets
- Creating rulesets for a repository: https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/creating-rulesets-for-a-repository
- Available rules for rulesets: https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/available-rules-for-rulesets
- REST API, repository rules: https://docs.github.com/en/rest/repos/rules
- Tag protections sunset notice: https://github.blog/changelog/2024-05-29-sunset-notice-tag-protections
- Vercel environment variables: https://vercel.com/docs/environment-variables
- Vercel CLI env: https://vercel.com/docs/cli/env
- Vercel CLI deploy: https://vercel.com/docs/cli/deploy
- Vercel environments: https://vercel.com/docs/deployments/environments
- Vercel generated URLs: https://vercel.com/docs/deployments/generated-urls
- Vercel working with domains: https://vercel.com/docs/domains/working-with-domains
- Vercel alias errors KB: https://vercel.com/kb/guide/how-to-resolve-alias-errors-on-vercel
- Vercel Deployment Protection: https://vercel.com/docs/deployment-protection
- Vercel Authentication: https://vercel.com/docs/deployment-protection/methods-to-protect-deployments/vercel-authentication
- Vercel Terms of Service (Hobby section 4): https://vercel.com/legal/terms
- Vercel fair use: https://vercel.com/docs/limits/fair-use-guidelines
- Next.js environment variables: https://nextjs.org/docs/app/guides/environment-variables
- Playwright screenshots: https://playwright.dev/docs/screenshots
- Playwright emulation: https://playwright.dev/docs/emulation
- Pro Git, Tagging: https://git-scm.com/book/en/v2/Git-Basics-Tagging
- git-tag reference: https://git-scm.com/docs/git-tag
- MDN CSP frame-ancestors: https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Content-Security-Policy/frame-ancestors
- npm package-lock.json: https://docs.npmjs.com/cli/v11/configuring-npm/package-lock-json
- npm ci: https://docs.npmjs.com/cli/v11/commands/npm-ci
- skills-il/app-template: https://github.com/skills-il/app-template (AGENTS.md, README.md, docs/app-manifest.schema.json, next.config.ts)
- skills-il/app-checks: https://github.com/skills-il/app-checks (README.md, tools/SOURCE.md)
