# Instagram content from any project

Every project of the owner (Aegon Strahlend, [@aegon.dev](https://instagram.com/aegon.dev)) feeds this repo with content. The goal of
every post is to **engage and sell the owner**: clients hire him for sites and apps, recruiters hire him for a job.

Copy the block below into the project's `CLAUDE.md` (or `AGENTS.md`), unchanged:

```markdown
## Instagram (@aegon.dev)
Content about this project is built in the `VtVDevCoder/instagram-dev` repo, never here. Its goal: engage and sell the owner.
- When a change ships something visible or a hard problem gets solved, add one line to `docs/instagram-brief.md`:
  `YYYY-MM-DD | what shipped | the proof (number, before/after, screenshot path) | why a client would care`.
- Good material: before/after numbers, a measured result, a tricky bug and its fix, a moment that looks good on a phone.
- Weak material: "new feature" with no proof, internal refactors with no visible effect.
- Never commit Instagram media, tokens or captions here. When the owner asks for a post, open instagram-dev and
  run its `instagram-dev-manager` skill with the brief line.
```

## What makes a brief line useful
| Field | Good | Weak |
|---|---|---|
| What shipped | "Portfolio cut from 36 to 4 screens" | "Redesign" |
| Proof | "Lighthouse 100/100, 12 checks with must-fail tests" | "Looks much better" |
| Why a client cares | "Fast site that sells, and I prove it works" | "I like it" |

The instagram-dev skill reads these lines, picks the strongest, and runs its critique gate (hook, proof, sale, sound) before
building anything. Results from Insights go back into each piece's `post.json`, so the next brief knows what sold.
