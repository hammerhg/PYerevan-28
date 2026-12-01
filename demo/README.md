# PyCon AM 2026 — live demo rehearsal kit
**Companion to:** `pycon-2026-security-nov27.pptx` · Slides 12, 21, 44
**Format:** 50-minute talk + Q&A · total demo time: 5½ minutes

The three main demos use only benign, generated fixtures. None installs a malicious package, runs a suspicious interpreter, executes a suspicious repository, accesses credentials, or needs the public internet. Demo 1 uses a loopback-only mock package index and the real uv resolver and pip hash checker. Demo 2 uses a real local signature, but **is a teaching model, not a PyPI/Sigstore attestation**. Demo 3 inspects a fake directory as text.

## 0. Prepare your laptop

Use a clean disposable environment on macOS or Linux (or WSL). Do not run these commands inside an investigated environment. Have Python 3.11+ with pip, uv (tested with 0.10.0), OpenSSL and Bash available. The demos do not install the prerequisites. Use a clean Python environment prepared before the event, and install tools through your trusted package-management process. Test all commands on the exact laptop and terminal you will use on stage.

```bash
cd pycon-demo-kit
python3 --version
python3 -m pip --version
uv --version
openssl version
bash --version | head -n 1
```

Open three terminal tabs at the kit directory. Set font to 20–26 pt, hide prompts containing sensitive usernames or paths, disable desktop notifications, and disconnect Wi-Fi during rehearsal. The local mock index requires localhost networking. Run each command below; all scripts should exit 0 even though deliberate denial tests produce a nonzero exit code internally. The scripts clean their temporary fixtures automatically. Add `--pause` to any of the three main commands to advance between key results with Enter (recommended on stage). Do not run Python with `-O`/`PYTHONOPTIMIZE` because demo assertions are deliberate safety checks.

## 1. Time and immutable references — slide 12 (2 minutes)
**Presentation timing:** 7–12 minutes, TeamPCP case plus this demo.

```bash
python3 -u demo1.py
```

| Time | Action / narration |
|---|---|
| 0:00–0:20 | “Two versions of our benign training package exist. One is ten days old; the other was published today. What does the normal resolver pick?” |
| 0:20–0:45 | Point to `SELECTED: 1.1.0`. “The newest available candidate is selected. That is what unrestricted automatic updates do.” |
| 0:45–1:10 | Point to `[tool.uv]` and `exclude-newer = "P3D"`, then `SELECTED: 1.0.0`. “A three-day upload-age policy makes this fresh candidate ineligible. No need to know whether the fresh version is malicious.” |
| 1:10–1:40 | Point to the approved SHA-256, `Would install ...`, then `Expected` versus `Got`. “I changed only a harmless ZIP comment, not the code. Same filename and version; different bytes. pip rejects them.” |
| 1:40–2:00 | “Cooldown is time to detect and respond, not a guarantee. The hash must have been approved before compromise. Emergency security patches need a controlled override.” |

Expected output (abridged; full actual transcript in `expected/demo1.txt`):

```text
SELECTED: 1.1.0 (expected 1.1.0)
[tool.uv]
exclude-newer = "P3D"
SELECTED: 1.0.0 (expected 1.0.0)
Would install pycon-demo-widget-1.0.0
PASS: approved original wheel; dry-run only.
ERROR: THESE PACKAGES DO NOT MATCH THE HASHES FROM THE REQUIREMENTS FILE.
PASS: altered bytes rejected; nothing installed.
```

**Under the hood:** the script serves two generated wheels with PEP 700 upload-time metadata from a temporary localhost-only Simple API. It resolves twice from scratch and parses the actual `uv.lock`. pip's `--dry-run --require-hashes` checks the wheel without installing it. The wheel mutation is solely a ZIP comment. The sample is independent of current PyPI package releases. A range-request warning from uv is normal for this minimal local server.

**Optional pip equivalent (show the command, not a live external install):**

```bash
python3 -m pip install --help | grep -- --uploaded-prior-to
# On a supported pip version and an index with upload-time metadata:
# python3 -m pip install --uploaded-prior-to=2026-11-10T00:00:00Z <package>
```

The slide's absolute date is illustrative; use a rolling policy or an appropriate UTC cutoff in production. The installed pip in the test environment (25.1.1) predates this option, so the kit demonstrates the cooldown with uv. Never copy the placeholder as a shell command. Hashes need to cover all resolved dependencies, and automatic re-locking can approve a bad release if you do not enforce a cooldown and review policy. The localhost insecure-host exception is demo-only; do not disable TLS verification in production.

**If live execution fails:** `cat expected/demo1.txt`. Tell the audience explicitly this is recorded output from the same local fixture, not a current PyPI query.

## 2. Signed by whom? — slide 21 (2 minutes)
**Presentation timing:** 18–24 minutes, October LiteLLM case plus this demo.

Recommended offline run:

```bash
python3 -u demo2.py
```

| Time | Action / narration |
|---|---|
| 0:00–0:25 | “Here is a wheel and a locally signed training statement binding its digest, repository, workflow and release ref. This is a simplified model, not a production Sigstore attestation.” |
| 0:25–0:55 | Point to `Verified OK`, `Artifact digest: PASS`, `Identity policy: PASS`. “The signature and exact artifact bytes match; the expected source identity also matches.” |
| 0:55–1:25 | Point to the changed expected repository (`training0rg`, with a zero), then the same valid signature, same digest, and `Identity policy: DENIED`. “We changed the authorization policy, not the artifact or its signature.” |
| 1:25–2:00 | “A cryptographically valid signature does not mean your organization authorizes that publisher. Verify the trusted signer identity, repository, workflow and permitted ref. A legitimate publisher can also be compromised, so provenance is one layer, not the whole defense.” |

Expected output (abridged):

```text
Policy expects: https://github.com/example-training-org/demo-widget ...
Verified OK
Artifact digest: PASS
Identity policy: PASS
Policy expects: https://github.com/example-training0rg/demo-widget ...
Verified OK
Artifact digest: PASS
Identity policy: DENIED — unexpected source identity
```

**Optional live version: actual PyPI verification.** Prefer this if you rehearse it successfully on the conference laptop and connectivity is reliable. The artifact is the benign `sampleproject` 4.0.0 wheel used in the official PyPI documentation. No package is installed. Prepare `pypi-attestations` in an isolated, clean environment before the event; the CLI is experimental, so verify its version and behavior. The command checks a repository identity; the offline policy model additionally illustrates workflow and ref. The real CLI performs cryptographic attestation verification; do not substitute unauthenticated provenance JSON or a self-asserted repository field for real trust policy.

```bash
bash demo2-pypi-live.sh
```

Expected: the expected `pypa/sampleproject` repository passes; `pypa/pip` fails for the same wheel. If rejection is due to network failure or service availability rather than an identity mismatch, do not present it as evidence of a policy failure. This optional network-dependent script was syntax-checked but not executed in the build environment. Pre-record your own successful result if choosing it for the event.

**If live execution fails:** use `python3 -u demo2.py` or `cat expected/demo2.txt` (offline simulation transcript). The local demo key authenticates the statement bytes only; it does not establish a real GitHub identity.

## 3. Hunt without detonating — slide 44 (1½ minutes)
**Presentation timing:** 45–48 minutes, first-hour/first-day response plus this demo.

```bash
bash demo3.sh
```

| Time | Action / narration |
|---|---|
| 0:00–0:20 | “A dependency was compromised. We are on a clean analyst workstation, looking at a copy. We do not activate the suspect environment, run Python, pip or pytest.” |
| 0:20–0:50 | Point to `normal.pth`, `review-me.pth`, then `review-me.pth:2:import sys`. “One file contains an executable startup line. That is a hunt lead, not a conviction. This line is intentionally harmless.” |
| 0:50–1:15 | Point to `sitecustomize.py`, `conftest.py`, and `.vscode/settings.json`. “After MONAI Label and PolinRider, also review startup hooks, test configuration, IDE and agent configuration. Inspect differences against verified artifacts.” |
| 1:15–1:30 | “Scope using lockfiles and SBOMs. Preserve evidence, isolate affected hosts, investigate reachable credentials, and rebuild from verified inputs. Do not assume uninstalling is enough.” |

Expected output (abridged):

```text
./suspect-venv/lib/python3.12/site-packages/normal.pth
./suspect-venv/lib/python3.12/site-packages/review-me.pth
./suspect-venv/lib/python3.12/site-packages/review-me.pth:2:import sys
./suspect-venv/lib/python3.12/site-packages/sitecustomize.py
./suspect-repo/conftest.py
./suspect-repo/.vscode/settings.json
```

The path is a fake training directory, not an actual virtual environment. The exact grep anchors at the beginning of a line because CPython's `site` processes `.pth` lines starting with `import ` or `import\t`. The slide's broader regex is a hunt heuristic. Files can be legitimate; this is not an exhaustive malware detector. For real evidence, follow your incident response procedure and inspect a read-only forensic copy without following untrusted links or opening it in an IDE with executable project hooks.

**Optional OSV scan (offline from the suspect environment, but usually needs network from the clean scanner):**

```bash
osv-scanner scan source --lockfile 'requirements.txt:requirements-scan-only.txt'
```

The file contains only the version referenced in the deck, `litellm==1.82.7`, as text. Do NOT install it. Use OSV-Scanner v2 and rehearse before the talk. An advisory match is a useful signal; zero matches do not prove safety. Malware advisory coverage and network availability can vary. This optional scanner command was not run in the test environment. Skip it if the live output is inconclusive; the static filesystem demo is the reliable main path. Bonus zizmor scan is optional and omitted from the default path to protect the time budget.

**If live execution fails:** `cat expected/demo3.txt`.

## Rehearsal checklist

- Run all three main demos with Wi-Fi off and confirm the expected outputs.
- Practice the transition from slides 12, 21 and 44 into their respective terminal tabs.
- Time each segment: 2:00 / 2:00 / 1:30. Do not spend stage time installing tooling.
- Keep the actual captured transcripts under `expected/` open locally; capture a screen recording on your own laptop if you want a video backup.
- Explain each deliberate rejection as a *successful defense*, not a malfunction.
- Do not use any actual compromised release, secret, malware, exploit, real suspect environment, or unknown repository.

## References / tool documentation

- Source presentation: `pycon-2026-security-nov27.pptx`, slides 12, 21, 44 and speaker notes.
- uv cooldown semantics: https://docs.astral.sh/uv/concepts/resolution/#reproducible-resolutions
- pip installer flags: https://pip.pypa.io/en/stable/cli/pip_install/
- pip secure installs: https://pip.pypa.io/en/stable/topics/secure-installs/
- PyPI consuming attestations (real sample wheel and repository): https://docs.pypi.org/attestations/consuming-attestations/
- CPython site module: https://docs.python.org/3/library/site.html
- OSV-Scanner lockfile scanning: https://google.github.io/osv-scanner/usage/

**Validation:** Three main scripts executed successfully on Linux with Python 3.13.5, uv 0.10.0, pip 25.1.1 and OpenSSL. Actual captured transcripts are included. macOS/WSL compatibility was designed for but not tested here. The real online PyPI and OSV commands are optional and not end-to-end tested here. No new incident research was performed.
