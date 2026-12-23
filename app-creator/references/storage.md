# Where the App keeps its data

An App earns its place when people come back to what they saved. Decide where that is before you
build, because the listing shows it and the Deploy button sets it up. People download your App to
run it on their own accounts, so everything it needs has to come with it.

## Choose

| The App needs | Use | In APP.md |
|---|---|---|
| Nothing kept after closing the page | Memory | `stored_in: none` |
| One person, one device | The browser, with backup and restore | `stored_in: browser` |
| Several devices, or several people | **Supabase**: Postgres, sign-in and files in one account | `stored_in: user-database`, `integrations: [supabase]` |
| A database, with sign-in from somewhere else | Neon | `stored_in: user-database`, `integrations: [neon]` |
| Something short-lived next to the above: a cache, a usage limit | Upstash | add `upstash` to `integrations` |

Take the first row that is enough. Supabase is the default once data has to leave the browser,
because sign-in comes with it. You can also support two: the browser with nothing configured, and
the database when its settings are present. Then declare the database, since that is what the Deploy
button sets up.

The template carries this page as `docs/storage.md`. A worked example to copy from: [osek-patur-income-log](https://github.com/skills-il/osek-patur-income-log).
Its `docs/changing.md` maps every file named below.

## What to ship with a database

1. **The tables, as files** in `supabase/migrations/`, and a script that runs them before every
   build. The person deploying has no terminal. Example: `scripts/setup-db.mjs`, called from
   `build` in `package.json`. It does nothing when no database is connected, so the checks and the
   demo build without one.
   Skip Vercel previews (`VERCEL_ENV=preview`): they usually share the real database.
2. **Sign-in that cannot be walked around.** Supabase lets anyone with the public key create an
   account through its own address, so "signed in" proves nothing. Keep a `members` table that only
   the server can add to, and check it in every policy.
3. **Row level security on every table**, with a policy on `user_id` and on `members`. Then
   `revoke` everything and `grant` only what is needed: older projects grant all of it by default,
   newer ones grant none.
4. **A first screen that creates the owner.** The first person to open a new copy creates the
   account, on the server, and after that it refuses. Do not count on confirmation or reset
   emails: a new Supabase project can not send them to everyone. Say how to set a new password.
5. **Saving that admits when it failed.** Show what was typed at once, say when it did not reach the
   database, keep it and try again. Send what changed, not the whole list, or two devices will
   erase each other's work.
   Give up on a request after some seconds: on a phone it can hang without an error. Deleting
   everything and restoring a backup are the exception: they replace all of it.
6. **Backup, restore and delete** that work with the database too.
7. **A setup guide** for someone who does not write code, `docs/setup.md`: each click, what it costs,
   what to do when it stops working. Say that a free Supabase project is paused after about a week
   of little use and how to resume it.
8. **A map for changing it**, `docs/changing.md`: where things are, how to add a table, how to run it
   locally, how to use another database. Add matching prompts to `PROMPTS.md`.
9. **Who is responsible.** Whoever runs a copy holds the personal data in it, also under Israel's
   Privacy Protection Law. Say so in the setup guide, and ask for as little as the App needs.

## The settings

Declare them in `deploy.env` with `required: false`: Vercel fills them in when Supabase is connected,
and a required one would make the person type it.

| Name | Where it may appear |
|---|---|
| `NEXT_PUBLIC_SUPABASE_URL` | Anywhere |
| `NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY` | Anywhere |
| `SUPABASE_SECRET_KEY` | One server file. It bypasses every policy |
| `POSTGRES_URL_NON_POOLING` | The setup script |

Read each one by its full name (`process.env.NEXT_PUBLIC_SUPABASE_URL`): Next.js copies the public
ones in at build time and does not find them any other way. `egress` stays as it is: the address
comes from the settings, not from the code.

## Demo mode

`NEXT_PUBLIC_DEMO_MODE=1` wins over everything. The demo runs on sample data in memory, with no
database and no account, even when the settings are present.

## Test it

Against a local Supabase (`supabase start`, needs Docker), never a real project:

- a new copy asks for an owner, and a second person can not become one;
- someone who only signed up, and another member, can not read or write the owner's rows;
- two devices keep each other's changes;
- a save that failed is shown, kept, and goes through later;
- more than 1,000 rows come back. The API stops there by default without an error.
