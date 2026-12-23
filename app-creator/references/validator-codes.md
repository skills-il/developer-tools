# App validator codes and their fixes

The validator is `tools/app-validator.cjs` in a clone of `skills-il/app-checks`. Run it from the
App's folder:

```bash
node ../app-checks/tools/app-validator.cjs . --local --json
```

`--local` skips `node_modules`, `.next` and `.vercel` for your own run. The checks run on the
submitted commit never use it, so those folders must not be committed.

Exit codes: `0` passed (warnings allowed), `1` failed, `2` the validator itself failed. Exit 2 is
never a pass: read stderr, it is usually a wrong path.

The JSON is `{ ok, errors[], warnings[], manifest }`, each finding
`{ code, file?, line?, message: { he, en } }`. Fix by `code`, not by the message text.

## Errors (a manifest or `rules.json` error makes the form refuse the version; any other error fails the checks and blocks approval)

| Code | What it means | Fix |
|---|---|---|
| `manifest_missing` | No `APP.md` at the repo root | Restore the template's `APP.md` and fill it in |
| `manifest_invalid` | The frontmatter does not parse, or breaks `docs/app-manifest.schema.json` (the message names the field) | Fix that field. Common: `name` with capitals or spaces, `description` under 10 or over 300 characters, `demo.url` with a path or not on `vercel.app`, an unknown key (the schema allows no extra keys) |
| `required_file_missing` | One of `APP.md`, `SPEC.md`, `PROMPTS.md`, `AGENTS.md` is gone | Restore it from the template and make it true for this App |
| `rules_live_reserved` | `rules: file+live` | Not supported. Use `rules: file` and keep the figures in `rules.json` |
| `regulated_needs_rules` | `legal_domain` is not `general` but `rules` is `none` | Set `rules: file` and add `rules.json` |
| `rules_file_invalid` | `rules.json` is missing or malformed (the message says why) | Each rule needs `key` (`[a-z0-9_]+`; a key may repeat as dated versions whose periods do not overlap, both ends counting), `label_he`, `label_en`, `value`, an `https` `source_url`, `effective_from` as `YYYY-MM-DD`, and `effective_until` null or not before `effective_from` |
| `legal_notice_missing` | Regulated domain, and the main page does not render `<LegalNotice>` | Render it in `app/page.tsx`, ABOVE the result. Importing it without rendering it fails, and so does a commented-out one |
| `demo_mode_missing` | `NEXT_PUBLIC_DEMO_MODE` is not read anywhere in code | Keep `lib/demo.ts` and use `DEMO_MODE` for the sample data and the banner |
| `not_hebrew_rtl` | The root layout does not render `<html lang="he" dir="rtl">` | Restore it in `app/layout.tsx`. A bilingual App still defaults to Hebrew |
| `egress_undeclared` | The code names a host missing from `egress` (file and line given) | Add the bare hostname to `egress` in `APP.md`, or remove the call. Any `https://` string counts, even in a constant or a test file. Only `href` on `<a>`, `<area>` or `Link` from `next/link` is exempt |
| `egress_dynamic_host` | An address whose host is built at run time | Write the host as a literal. This also fires on text, not only URLs: `` `${a}: ${b}` `` reads as `scheme:host`. Write `` `${a} (${b})` `` or put the colon in JSX: `{a}: {b}` |
| `vendored_folder_present` | `node_modules`, `.next` or `.vercel` is in the repository | `git rm -r --cached <folder>` and keep it in `.gitignore` |
| `symlink_not_allowed` | A symbolic link anywhere in the App | Replace it with the real file |
| `file_too_large` | A code file over 512 KB | Split it, or stop committing generated or minified code |

## Warnings (the validator still exits 0; they do not block approval, but the reviewer reads each one, so fix it or explain it in the reviewer notes)

| Code | What it means | What to do |
|---|---|---|
| `general_looks_regulated` | `legal_domain: general`, but the code, `SPEC.md`, `PROMPTS.md` or `AGENTS.md` uses regulated-domain words (the message lists them) | If the App really computes or advises in that domain, change `legal_domain`, add `rules.json` and `<LegalNotice>`. If the word is incidental, reword it. Do not just delete words to hide what the App does |
| `undeclared_rules` | A shekel amount, percentage or year sits next to a term like מס, ביטוח לאומי, פיצויים, נקודות זיכוי | Move the figure into `rules.json` with its source and read it with `getRule()` |
| `english_missing` | `name_en` or `description_en` is not in `APP.md` | Add both. Without them the submit form has no English to fill in |
| `template_outdated` | `template: skills-il/app-template@N` with N below the current major | Compare with the current template and update |

## Read the line number

`file` and `line` point at the exact place. For `egress_*`, open the line: the offending string is
often in a test, a constant file, or a comment-free template literal far from any `fetch`.
