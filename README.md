# Trinetra

**A self-updating immune system for your code.**

![Trinetra](https://github.com/Sarthak-Patil-1102/trinetra/actions/workflows/trinetra.yml/badge.svg)

> Two eyes find today's bugs. The third sees tomorrow's.

Most security scanners are a frozen checklist: they only catch yesterday's
attacks, and they just *warn* you. Trinetra has three eyes:

1. **Reads your code** (static analysis) for weak spots: 35 checks.
2. **Attacks a running copy** and *proves* the exploit with real evidence:
   not "this might be vulnerable," but "here's the request that broke it." 21 checks.
3. **Learns tomorrow's attacks**: it reads public security disclosures and
   drafts a new check (an *astra*) for each new technique, using a brain you
   choose. A human approves every new astra before it goes live.

It also **remembers**: a git pre-commit hook (the *wall*) blocks any commit that
brings back a High or Critical problem.

## Trinetra Studio: one click, no commands
Double-click **`Start Trinetra Studio.command`** (Mac), or run:
```bash
python3 -m trinetra.cli studio
```
It opens at `http://127.0.0.1:8000` (your laptop only) and lets you:
- **Scan** a GitHub link, a project folder, or the bundled ChaiCart demo shop, and watch every check light up live
- **Attack lab**: start ChaiCart, open its holes in the browser, then let the attack eye prove all 21
- **The wall**: a real git demo where a commit with a leaked key is blocked and the fix goes through
- **Third eye**: read the feed, sandbox-test the drafted astra, approve it, and watch the library grow
- **History**: every scan saved to SQLite and charted, so you can see a score improve as bugs get fixed

## Why we built this
Veracode's 2025 GenAI Code Security Report found that AI-generated code
introduced a security flaw in 45% of its test cases. The people shipping the
most AI-written code (students, hackathon teams, small startups) rarely run
security tools, and most tools only warn and never learn. We wanted one free,
offline tool that proves the hole, shows the fix, remembers it, and keeps
itself current.

## What it protects against
56 checks across:
- **Broken access control** — IDOR, missing auth, privilege escalation (mass assignment)
- **Business logic** — price tampering, negative quantity, coupon reuse
- **Injection** — SQLi, reflected XSS, SSTI
- **Web/API misconfig** — CORS (`*` + credentials), SSRF, open redirect, path traversal, verbose error/stack-trace leaks, missing security headers
- **AI-specific** — prompt injection on naive LLM endpoints (the kind vibe coders add without guards)
- **Secrets & unsafe code** — hardcoded keys, debug mode, string-built SQL, `eval`, insecure deserialization (`pickle`), keys leaked into the JS bundle / `.env`
- **Auth weakness** — no rate limiting
- **Data/AI-app hygiene** — incomplete PII redaction (regex that misses Aadhaar/PAN/card/name), unverified TLS, silent exception swallowing

…and it grows more over time through the third eye.

## Quickstart
```bash
# scan a deliberately-vulnerable demo app (bundled)
python -m trinetra.cli scan --launch chaicart --html report.html

# make it a wall: block commits that (re)introduce High/Critical issues
python -m trinetra.cli arm --repo /path/to/your/repo
python -m trinetra.cli freeze --repo /path/to/your/repo

# the third eye: learn new attacks from disclosures
python -m trinetra.cli feed --brain template   # offline, no model (default)
#   real brains (run on your machine):
#     ollama:  `ollama pull qwen2.5-coder:7b && ollama serve`, then  --brain ollama
#     claude:  `export ANTHROPIC_API_KEY=...`,                 then  --brain claude
python -m trinetra.cli review                            # see what it drafted
python -m trinetra.cli validate --astra A19 --launch chaicart  # sandbox-test it first
python -m trinetra.cli review --approve A19               # approve one

# see everything
python -m trinetra.cli dashboard --launch chaicart --out dashboard.html
```

## How it's powered
Almost everything runs locally on your laptop in plain Python — no GPU, no
cloud. The only part that uses an AI model is the third eye (turning a
disclosure into a new astra), and the brain is pluggable — three are wired:
`template` (offline, no model), `ollama` (free local model, private), and
`claude` (API, higher quality). With Ollama your code never leaves your machine.
Every drafted astra is sandbox-validated (`trinetra validate`) and needs human
approval before it goes live.

## Brains (pluggable)
The third eye uses a *brain* to turn a disclosure into a new astra. Pick one per
run with `trinetra feed --brain <name>`:

- `template`: offline and deterministic, no model. The default; always works.
- `ollama`: a free local model, so your code never leaves your machine.
- `claude`: Anthropic's API, for higher-quality drafts of free-text disclosures.

To add a brain, write a small class with a `.name` and a
`.draft_astra(entry) -> str` and register it in `BRAINS` in
`trinetra/brain/registry.py`. A brain that is offline degrades gracefully: the
feed reports the error for that entry instead of crashing. Every drafted astra
is sandbox-validated and needs human approval before it goes live.

## Scanning Trinetra itself
Trinetra scans its own repository on every push (GitHub Actions) and scores
100/100. `.trinetraignore` lists the paths the code eye skips here, and every
scan prints that list: the detector rules (they contain the patterns they look
for), the deliberately vulnerable ChaiCart demo, the test samples, and the wall
demo's fake key.

## Honest limits (read these)
- Trinetra makes an app *expensive to hack and always current* — **not
  unhackable.** No tool stops a true zero-day nobody has disclosed yet.
- The third eye adapts fast to *published, known* attacks; it does not invent
  defenses for secret attacks.
- Astras are surface-specific. Trinetra is strongest on web apps with
  request/response endpoints (Flask/FastAPI/Express-style). A clean result on a
  different kind of app (e.g. a Streamlit data dashboard) means "clean on the
  checks Trinetra currently runs," not "fully audited."

## Responsible use
Trinetra runs real exploits. **Only run it against targets you own or have
written permission to test.** `targets/chaicart` is a deliberately vulnerable
demo app; its "secrets" are fake demo values, not a real leak. Attacking
systems you don't own is illegal.

## Status
Built by Sarthak J Patil. Pitch deck:
[sarthak-patil-1102.github.io/trinetra](https://sarthak-patil-1102.github.io/trinetra/).
See `SPEC.md` for the design and build log.

## License
MIT — see `LICENSE`.
