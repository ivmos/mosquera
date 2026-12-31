---
name: geneanet-sync
description: >-
  Use this skill when the user asks to check whether the Mosquera family tree on
  Geneanet (gw.geneanet.org/ivmosquera) is up to date, or to upload/sync
  data/mosquera.ged to Geneanet. Handles local GEDCOM validation, browser-based
  Cloudflare and login handoff, safe Replace-tree GEDCOM import, and post-import
  verification.
---

# Geneanet Sync (`ivmosquera`)

Runbook for checking and updating the live Geneanet tree (`https://gw.geneanet.org/ivmosquera`) from `data/mosquera.ged`.

> **Important:** There is no automated GitHub Actions sync to Geneanet; `.github/workflows/validate.yml` only runs `scripts/validate.py`. Furthermore, `gw.geneanet.org` returns `HTTP 403` (Cloudflare anti-bot) to raw HTTP clients (`curl`, Python `urllib`, etc.), so always use the shared browser (`preview_*` tools).

## 1. Local Pre-Flight Check

Before touching Geneanet:

1. Run the repository validator from the repo root:
   ```bash
   python3 scripts/validate.py
   ```
   Do **not** upload if validation fails. Record the exact expected individual count (`N individuals`) and family count.
2. Check `git status` and the current branch (`git branch --show-current`) so the user knows which version of `data/mosquera.ged` is being uploaded (and check `1 DATE` in the header of `data/mosquera.ged`).
3. Pick 1–2 recently added or edited individuals (for example from `git diff main...HEAD -- data/mosquera.ged` or `git log -n 3`) to spot-check after import.

## 2. Open Geneanet in the Shared Browser

1. Call `preview_status` first. If no reusable tab exists, call `preview_open` with `open: true`:
   - If the user only asked to **check status**: open `https://gw.geneanet.org/ivmosquera`.
   - If the user asked to **update / sync**: open `https://gw.geneanet.org/my-tree/operations/update` (if not logged in yet, Geneanet will prompt to sign in).
2. Inspect the page with `preview_snapshot` (`includeImage: false`).
3. **Human handoff rules (strict):**
   - **Cloudflare / CAPTCHA gate** (`Just a moment...`, `Performing security verification`, Turnstile): stop immediately. Never click, wait out, or attempt to bypass it. Keep the visible tab open and ask the user to complete verification and reply when ready.
   - **Login required** (`Sign in` shown or login page): never ask for credentials in chat. Keep the visible tab open and ask the user to sign in directly in the browser and reply when ready.

## 3. Check Current State

From the tree home page (`https://gw.geneanet.org/ivmosquera`) or the update page (`https://gw.geneanet.org/my-tree/operations/update`), note:

- **Number of individuals** (compare against `N` from `scripts/validate.py`)
- **Last online update** / **Last file import**
- **Exported from** (expected: `MOSQUERA_REPO`)

If the user only asked whether Geneanet is up to date, report these values compared with `data/mosquera.ged` and stop.

## 4. Upload `data/mosquera.ged` (Replace Mode)

On `https://gw.geneanet.org/my-tree/operations/update`:

1. Confirm the radio option **`Replace family tree`** (*"Replace your current family tree with the new file (photos are preserved)"*) is `[checked]`. Never select `Add a branch` for a full repository sync, as that would duplicate individuals.
2. Attach the GEDCOM using `preview_act`:
   - `action: "upload"`
   - `locator: "aria-ref=<Choose File ref>"`
   - `paths: ["<absolute-path-to-repo>/data/mosquera.ged"]`
3. Take a fresh `preview_snapshot` and verify:
   - `mosquera.ged` appears in the upload box.
   - The **`Upload your family tree`** button is enabled (take its new `aria-ref` from this snapshot; refs expire on DOM updates).
4. Click **`Upload your family tree`** via `preview_act`.
5. Wait for background processing to complete using `preview_wait_for` with `text: "<N>"` (the expected individual count from `scripts/validate.py`) and `timeoutMs: 30000`.
6. Take a `preview_snapshot` and verify the confirmation message reads:
   - `Your family tree has been updated.`
   - `It now contains <N> individuals`

## 5. Post-Import Verification

1. Navigate to a recently added or modified individual on `https://gw.geneanet.org/ivmosquera` (URL pattern: `https://gw.geneanet.org/ivmosquera?lang=en&n=<surname>&oc=0&p=<given+name>`, lowercased, without accents if needed).
2. Take a `preview_snapshot` and confirm:
   - The profile exists and links to the expected spouse/parents/children.
   - Spanish diacritics (`á`, `é`, `í`, `ó`, `ú`, `ñ`), occupation, dates, notes, and sources (`S1`, `S17`, `S18`, etc.) rendered cleanly.
   - The root person (`Sosa/Ahnentafel #1`) is still **Iván Mosquera Paulo**.
3. Report a concise summary to the user: previous count → new count, spot-checked individual(s), and confirmation that `Sosa #1` and sources look clean.
