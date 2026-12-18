<p align="center">
  <img src="media/hero.png" alt="Deploymaxxing. Every real change deserves its own preview. A satirical local receipt counter at 42." width="100%">
</p>

<h1 align="center">Deploymaxxing</h1>

<p align="center"><strong>The agent skill for developers whose code changes faster than their Vercel recap.</strong></p>

<p align="center">
  <a href="#get-started">Get started</a> · <a href="#what-it-does">How it works</a> · <a href="#the-rules">The rules</a> · <a href="skills/deploymaxxing/SKILL.md">Read the skill</a>
</p>

---

You fixed a typo.

You tested it.

You were about to bundle it into twelve other fixes and deploy once.

**Stop.**

That typo is a release. Give it the preview deployment it deserves.

Deploymaxxing teaches your coding agent to ship real, independently useful changes one at a time to Vercel Preview. Not fake commits. Not infinite redeploy loops. Just an aggressively unbatched shipping philosophy.

<p align="center">
  <img src="media/demo.gif" alt="Simulated terminal demo: a typo is fixed, tests pass, a preview is created, and the local receipt counter increases." width="100%">
  <br><em>Illustrated demo. Example URLs and counts, not live Vercel data.</em>
</p>

## The problem no one was brave enough to solve

| Before Deploymaxxing | After Deploymaxxing |
| :--- | :--- |
| 5 real fixes, 1 big batch | 5 small, reviewable previews |
| "I fixed some stuff" | 5 individual preview links |
| What changed in that deploy? | Exactly what changed in that deploy |
| Number go up occasionally | Number go up when something actually changes |

<p align="center">
  <img src="media/meme.png" alt="Normal developer: I fixed a typo. Deploymaxxer: I shipped a release. Both refer to the same genuine one-character fix." width="90%">
</p>

## What it does

- **Anti-batch mode.** Tell your agent to finish one real change, review the diff, test it, create a preview, then move to the next.
- **One change, one receipt.** The helper calls the official Vercel CLI for a preview, and records the actual returned URL.
- **Local number-go-up technology.** View the successful receipt count, your daily submission budget, and recent previews.
- **Duplicate detection.** Fingerprints your source files and skips the unchanged baseline or previously attempted snapshots.
- **Project protection.** Requires explicit confirmation of the already-linked Vercel project; does not link a new project or switch teams for you.
- **Self-preservation.** Daily submission budget, cooldown, pause/resume, and a stop on ambiguous outcomes.
- **Production untouched.** No production deploys, fake edits, empty commits, background watchers, token storage, or dependency on a Deploymaxxing cloud service.

<p align="center">
  <img src="media/number-go-up.gif" alt="Simulated receipt counter increasing as five useful changes are completed and previewed." width="85%">
</p>

## Get started

**Requires:** a Git working tree, Python 3.10+, an authenticated official Vercel CLI, and an existing Vercel project that you have permission to deploy to.

### 1. Install the skill

Clone this repository or download its source. From your own project's root, copy the entire skill folder (including its helper):

```sh
# Codex — from the project that will receive the skill
mkdir -p .agents/skills
cp -R /path/to/deploymaxxing/skills/deploymaxxing .agents/skills/
```

For Claude Code, use `.claude/skills/` instead. See [official Agent Skills installation guidance](https://developers.openai.com/api/reference/cli) for supported skill directory conventions.

### 2. Activate it

Tell your coding agent:

> Use Deploymaxxing for this session. I want each real, completed and tested change to get its own Vercel preview. Confirm the linked project and set a sensible daily budget before starting.

Or, for the full experience:

> **Deploymaxx this.** Every actual change is a release.

The agent should confirm your intended project and get explicit permission to create previews before doing anything with Vercel.

### 3. Deploymaxx

Example with three independently useful fixes:

```text
✓ Fixed a broken navigation label     → preview #0001
✓ Added missing image alt text        → preview #0002
✓ Fixed an empty state                → preview #0003

3 real changes. 3 preview receipts.
The graph has never looked better.
```

If a change needs several files or logically coupled edits, ship them together. Do not manufacture extra changes to increase the count.

## Manual CLI mode

You can also run the helper without an agent. Use the path to the installed copy of the script. Run these commands from the intended, already-linked Vercel project directory.

```sh
# Show the current linked project and local state
python3 /path/to/deploymaxx.py status

# Opt in once (project name or exact ID from status)
python3 /path/to/deploymaxx.py start --confirm-project my-project

# Make and test a real source change.
# Inspect eligibility before submitting a real preview.
python3 /path/to/deploymaxx.py plan

# Create one preview deployment, explicitly
python3 /path/to/deploymaxx.py ship --apply --message "fix mobile spacing"

# Admire the receipt count
python3 /path/to/deploymaxx.py status

# Touch grass
python3 /path/to/deploymaxx.py pause
```

Use `resume --confirm-project my-project` to resume an existing session. On first opt-in, the current source snapshot becomes the baseline; nothing is deployed until you actually change it.

Set a smaller daily budget as needed:

```sh
python3 /path/to/deploymaxx.py start \
  --confirm-project my-project \
  --max-per-day 5 \
  --cooldown 120
```

| Command | Effect |
| --- | --- |
| `status` | Show linked project, local receipts, budget, recent attempts |
| `start` | Opt in, store baseline, set submission budget |
| `plan` | Check eligibility without deploying |
| `ship --apply --message "…"` | Attempt one actual preview deployment |
| `pause` | Disable future submissions |
| `resume` | Re-authorize previews for the same project |

State is stored locally in Git metadata (under `deploymaxxing/` in the Git directory), not in source code. Budget counts **all attempts**, including failed ones. A pending attempt blocks the session until its outcome can be inspected. If a deployment is rejected, don't automatically retry.

## The rules

**We ship small, not fake.**

- Only deploy code you own or are authorized to release.
- One real, independently reviewable, tested snapshot per preview. Never make broken intermediate states, no-op commits, or fake source changes.
- Check project access, source contents, ignore rules and preview visibility before uploading. Never ship secrets or unrelated unreviewed work.
- Keep normal Git integration in mind: if it already produced a preview for the same change, use that preview instead of also submitting a CLI deployment.
- Vercel previews consume build resources and quota, and may cost money. Default local limit: 12 submissions per UTC day, 30 seconds between submissions. Set it lower if needed.
- Respect [Vercel's limits](https://vercel.com/docs/limits) and [terms](https://vercel.com/legal/terms). Never use this to bypass limits or spam infrastructure.

## Frequently unserious questions

**Will this actually deploy?**  
Yes — with your explicit opt-in and the authenticated official CLI. It calls [`vercel deploy`](https://vercel.com/docs/cli/deploy), which normally creates a preview deployment. It's not a simulator.

**Will every preview appear in my Vercel year-end recap?**  
I make no promises about Vercel's proprietary reporting or recap rules. The included number is a local count of successful CLI preview receipts, not Vercel's official metric. The project is satire about vanity metrics.

**Does this make me a better engineer?**  
Your smaller, tested releases might. The green number cannot.

**Does this create free Vercel deployments?**  
No. Check your plan and usage. Your cloud bill is not a meme.

**Can I use it in production?**  
No, it intentionally ships previews. Continue to use your normal, reviewed production release workflow.

**What if I fix a problem that spans seven files?**  
That is one coherent change. The number will survive.

**Does it run in CI forever?**  
No. It is a foreground, explicitly enabled workflow, not a bot that repeatedly deploys.

## Development

```sh
python -m unittest discover -s tests -v
```

The suite uses a mock Vercel CLI. It never contacts Vercel or submits real deployments. Artwork is original and its generator is included in `media/generate.py`.

## Contribute

Bug fixes, safer deployment checks, better memes and improvements to the skill are welcome. Please don't add mechanisms for fake changes, forced rebuild loops, or quota evasion.

MIT licensed. Not affiliated with, endorsed by, or sponsored by Vercel.

**Ship small. Build well. Number go up.**

If this made you laugh, star the repo. If it made you rethink your deployment workflow, even better.
