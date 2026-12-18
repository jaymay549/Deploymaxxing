---
name: deploymaxxing
description: "Opt-in Vercel preview deployment workflow for real, individually reviewable code changes, with a satirical deployment counter, configurable limits, and a local shipment ledger. Use only when the user explicitly requests Deploymaxxing, a preview for each completed change, or a deliberately granular shipping session. Never trigger for ordinary coding or production deploy requests."
---

# Deploymaxxing

Ship tiny. Ship responsibly. Celebrate the number.

## The protocol

1. Confirm the user has authorized a **granular preview deployment session** for this exact project and understands that previews consume Vercel quota and may incur usage or build costs. Never opt them in silently.
2. From the intended Vercel project root, inspect the Git status and the existing `.vercel/project.json`. Ask the user to link the intended project themselves if needed. Do not create or switch projects automatically. Confirm the project name/ID, team, preview environment, and that the source is safe to upload. Do not print tokens or secret values.
3. Use the included helper via its absolute path (relative to this skill's directory). Run `status` first. If inactive, show the project and obtain consent before `start --confirm-project <name-or-id>`. The default limit is 12 submissions per UTC day, with at least 30 seconds between submissions. Lower it if appropriate.
4. Implement the requested work as a sequence of **real, coherent, independently useful changes**. A typo fix, an accessibility improvement, or a one-line bug fix can be its own checkpoint. Do not invent edits, split a coupled change into broken states, add no-op commits, deploy repeatedly unchanged, or omit necessary tests.
5. At each completed checkpoint, review the diff and run the relevant local checks. Avoid deploying unreviewed work, secrets, destructive migrations, or other contributors' unrelated changes. Use `plan` to check eligibility and budget. When an opted-in session explicitly authorizes preview deploys for completed changes, run `ship --apply --message "brief change"` once.
6. Report the actual preview URL and the helper's local receipt count. If Vercel rejects a deploy, quota is exhausted, a cooldown is active, or deployment status is ambiguous, stop and report it. Never circumvent limits, retry automatically, switch accounts, or claim that a local receipt counts toward a particular Vercel recap.
7. At the end of the requested session, run `pause`. Report what actually shipped, checks run, relevant failures, and any unshipped change.

## Helper commands

```sh
python3 /path/to/deploymaxxing/scripts/deploymaxx.py status
python3 /path/to/deploymaxxing/scripts/deploymaxx.py start --confirm-project my-project --max-per-day 12
python3 /path/to/deploymaxxing/scripts/deploymaxx.py plan
python3 /path/to/deploymaxxing/scripts/deploymaxx.py ship --apply --message "fix button alignment"
python3 /path/to/deploymaxxing/scripts/deploymaxx.py pause
python3 /path/to/deploymaxxing/scripts/deploymaxx.py resume --confirm-project my-project
```

## Boundaries

- Use the installed official Vercel CLI. Deploy previews only; never pass `--prod`, force rebuild flags, shell-supplied user arguments, or a different project scope.
- This skill does not commit, push, alter Vercel settings, add watchers, or trigger a second automatic Git deployment. If the normal Git push already deployed the exact checkpoint, use that existing preview instead and do not call the helper.
- Every deployment reflects genuine source changes. This is satire about vanity metrics, not permission to fake activity or abuse a hosting service.
- Before using the helper, ensure the intended project is linked, review the source and ignore rules, understand preview access controls, and verify that the project credentials and team are authorized.
