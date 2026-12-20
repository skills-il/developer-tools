# The tag ruleset the site requires

agentskills.co.il pins a listed App to the commit its version tag points at, so it accepts a
submission only when the repository has a ruleset that:

- targets **tags** (`target: tag`),
- is **active** (`enforcement: active`),
- covers version tags: `refs/tags/v*` (or all tags: `refs/tags/*` or `~ALL`); leave `exclude` empty,
- has **both** rules: `deletion` (Restrict deletions) and `non_fast_forward` (Block force pushes).

Those two are what the site checks, but they do not make a tag fully immutable: moving a tag
forward to a later commit is a fast-forward, which `non_fast_forward` does not block. Add a third
rule, `update` (Restrict updates), which lets only bypass users update a matching tag. It does not
stop you creating new tags (that is the separate `creation` rule), and the site's check still
passes with it. Without it, a moved tag still pauses the listing, but only after it has moved.

Anything less fails: one of the two required rules, `disabled` enforcement, a `release-*` pattern, or a
branch ruleset. Several rulesets on the same tags are combined, and the strictest applies, so an
existing broader ruleset is fine as long as one of them meets the test.

The old "tag protection rules" settings page no longer exists: GitHub moved every tag protection
rule to a tag ruleset on August 30, 2024. Rulesets are available on public repositories with
GitHub Free.

## With the GitHub CLI

Run as an admin of the repository:

```bash
gh api --method POST repos/OWNER/REPO/rulesets --input - <<'EOF'
{
  "name": "protect-version-tags",
  "target": "tag",
  "enforcement": "active",
  "conditions": { "ref_name": { "include": ["refs/tags/v*"], "exclude": [] } },
  "rules": [
    { "type": "deletion" },
    { "type": "non_fast_forward" },
    { "type": "update", "parameters": { "update_allows_fetch_and_merge": false } }
  ]
}
EOF
```

`target` defaults to `branch` when left out, so it must be written. Patterns are full ref names
(`refs/tags/v*`, not `v*`). Leave `bypass_actors` out: anyone on it can move the tag.

If `gh api` answers 403 or 404, the logged-in account is not an admin of the repo or the token
lacks the rights; use the UI steps below or ask the owner.

## In the GitHub UI

1. Repository **Settings**. In the left sidebar, under "Code, planning, and automation", click
   **Rulesets**, then **Rulesets**.
2. **New ruleset**, then **New tag ruleset**.
3. Under "Ruleset name", type `protect-version-tags`.
4. **Change the enforcement status to Active.** A new ruleset starts as **Disabled**, and a disabled
   ruleset does not count.
5. In "Target tags", select **Add a target**, choose to include tags by pattern, and enter `v*`.
6. In the "Tag protections" section, keep **Restrict deletions** and **Block force pushes**
   selected (both are on by default) and also select **Restrict updates**. Do not select
   **Restrict creations**: it lets only bypass users create matching tags, which blocks your own
   next version.
7. Leave the "Bypass list" empty and click **Create**.

## Check it

```bash
python3 <skill>/scripts/check_ready.py --app . --app-checks ../app-checks --tag v1.0.0
```

The `tag ruleset` line applies the same test the site applies.
