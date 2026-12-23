# Submitting at agentskills.co.il/apps/submit

The user submits; the agent prepares `SUBMISSION.md` and the images. Walk the user through this.

## Before the form will accept the repo

1. **Sign in with GitHub** on agentskills.co.il. The site checks that this account is an admin of
   the repository; a collaborator without admin cannot submit.
2. **Install the Skills IL GitHub App** when the form asks, on this repository only. Removing it later pauses the listing.
3. **Repo URL and tag**: `https://github.com/<owner>/<name>` and `v1.0.0`. The form reads
   `APP.md` at that tag and runs the validator there, so whatever was not pushed is not there.

## The listing fields

| Field | Limit | Notes |
|---|---|---|
| Name (Hebrew) | 1 to 80 characters | Required |
| Description (Hebrew) | up to 2000 | Required. What the App does and for whom, plain Hebrew |
| Name and description (English) | same limits | Optional. Filled in when `APP.md` has `name_en` and `description_en` |
| Category | one slug | one of the Skills IL categories the form lists. Selected for you when `APP.md` has a `category` |
| Live demo | `https://<label>.vercel.app` | Same as `demo.url` |
| Video | optional | `https://www.youtube.com/watch?v=<id>`, `https://youtu.be/<id>` or `https://www.loom.com/share/<id>` only |
| Reviewer notes | up to 2000 | Explain each outside service and how to try the demo |

## The images

| Kind | Size stored | Count | Max upload | Types |
|---|---|---|---|---|
| Logo | 512x512 | 1 | 2 MB | PNG, JPEG, WebP |
| Mobile screenshot | 780x1688 | at least 1, up to 5 | 5 MB each | PNG, JPEG, WebP |
| Desktop screenshot | 1440x900 | exactly 1 (up to 5 allowed) | 5 MB each | PNG, JPEG, WebP |

Every image is re-encoded to these sizes. An image of another aspect ratio is cropped (logos from
the centre, screenshots from the top), so capture at these sizes with
`scripts/capture_listing_images.mjs`.

Upload one desktop screenshot, of the demo's first screen. The weekly demo check compares the
live demo with a desktop screenshot, and with several it is not defined which one.

## Last step on the form

Confirm you are 18 or older and submit.

## What happens next

1. The automated checks run on the tagged commit: the validator, a build with install scripts
   off, a secret scan, a dependency audit, and more.
2. A Skills IL admin reviews the listing, the checks and the code.
3. Once approved, Download and "Run with your agent" serve exactly the tagged commit.
4. To update: commit, push a new tag, and submit that tag on the same form.
5. You can pause the listing yourself from My Apps. Moving or deleting the approved tag, turning
   the ruleset off, making the repo private or deleting it, removing the GitHub App, or a rule in
   `rules.json` that ended more than 60 days ago with no newer version approved pauses it
   automatically; only Skills IL or a newly
   approved version lifts a pause.
