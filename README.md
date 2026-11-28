# Genova

Genova is a university hackathon project for genetic analysis and AI-assisted interpretation. Genetic Analysis opens at `/` with a preview of the analysis workflow. Genome Explorer at `/explorer` provides genetics explanations, variant glossary entries, human gene lookup, and source links.

## Windows setup

Install [Node.js LTS](https://nodejs.org/en/download/) version 22 or newer and [Python 3.12](https://www.python.org/downloads/windows/), then open a fresh PowerShell window in the `genova` folder. If you use the Python Install Manager, install that runtime with `py install 3.12`.

```powershell
node --version
npm.cmd --version
py -3.12 --version
```

Use `npm.cmd` in PowerShell so the commands also work on systems that block PowerShell scripts.

### Install dependencies

Run these commands from the project root. The virtual environment stays in `.venv` and the commands use its Python executable directly.

```powershell
Copy-Item .env.example .env
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r backend/requirements-dev.txt

Set-Location frontend
npm.cmd ci
Set-Location ..
```

If `py` is unavailable and `python --version` shows Python 3.12, use `python -m venv .venv`. If you already have a `.env` with local settings, keep it and skip the copy command. The dev requirements install both FastAPI and pytest. `npm.cmd ci` installs the frontend versions recorded in `frontend/package-lock.json`.

### Start Genova

In the **first PowerShell window**, from the project root, start FastAPI.

```powershell
.\.venv\Scripts\python.exe -m uvicorn app.main:app --app-dir backend --reload --reload-dir backend --host 127.0.0.1 --port 8000
```

In a **second PowerShell window**, from the project root, start Next.js.

```powershell
Set-Location frontend
npm.cmd run dev
```

Open [Genetic Analysis](http://localhost:3000) or [Genome Explorer](http://localhost:3000/explorer). Visits to `/analysis` redirect to `/`. Leave both terminals open while using the app. Press `Ctrl+C` in each terminal when finished. The API serves [interactive docs](http://127.0.0.1:8000/docs) and a [health check](http://127.0.0.1:8000/health).

### Try the Genetic Analysis workspace

The workspace previews Upload → Analyze → Interpret → Review. File selection and bounded format checks run locally in the browser. The `.vcf` check reads the file-format header, and the `.vcf.gz` check reads the gzip signature. Server uploads, full file and reference assembly validation, biological results, and AI interpretation are in development.

To try file selection, create a synthetic VCF header in PowerShell.

```powershell
$genovaPreview = Join-Path $env:TEMP ("genova-{0}.vcf" -f [guid]::NewGuid())
@('##fileformat=VCFv4.3', "#CHROM`tPOS`tID`tREF`tALT`tQUAL`tFILTER`tINFO") |
  Set-Content -LiteralPath $genovaPreview -Encoding ascii
$genovaPreview
```

On the homepage, choose **Start genetic analysis** and select or drop the printed file. The workspace shows file information after the local check. Remove the file to restore the empty state, or drop a `.txt` file to see the unsupported-format message.

### Try the Variant glossary

Open **Genome Explorer** in the navigation.

1. Search for `Missense` in the main search bar, read its definition, and open a source link.
2. In the **Variant glossary**, select **Insertions and deletions** and search for `frameshift`.
3. Expand **Frameshift** to read its definition, mechanism, example, potential impact, and linked references.
4. Search for `Inversion` in the main search bar to see a verification note and a companion reference alongside the original citation.
5. Search for `Allele` and `BRCA1` in the main search bar to check the concept and human gene results.

### Optional configuration

Use the root `.env` file for local configuration. Restart the affected server after editing it.

| Setting | Purpose |
| --- | --- |
| `BACKEND_URL` | FastAPI address used by the Next.js server. The default is `http://127.0.0.1:8000`. |
| `AI_API_KEY` | Optional key for an OpenAI-compatible provider in Genome Explorer. Leave it blank to use source-based explanations. |
| `AI_API_BASE_URL` | Base URL for the AI provider. The example uses OpenAI. |
| `AI_MODEL` | Model to use with the configured provider. |
| `NCBI_API_KEY` | Optional key for NCBI Datasets requests. |

Keep API keys in the backend environment. Use `.env.example` to share configuration names and example values.

## How Genome Explorer works

Next.js forwards searches to FastAPI. The backend matches common concepts against a small collection based on the NHGRI glossary and queries NCBI Datasets for human genes. The result links to the original glossary entry or gene record. [NHGRI Talking Glossary](https://www.genome.gov/genetics-glossary), [NCBI Datasets API](https://www.ncbi.nlm.nih.gov/datasets/docs/v2/api/rest-api/)

FastAPI gathers evidence before requesting an optional AI explanation. It supplies the source links from that evidence and labels generated explanations in the response. If the AI service is unavailable, the app can show source-based content. Some example genes have saved source records for use when NCBI is unavailable.

FastAPI also serves the variant glossary from `backend/app/explorer/variant_terms.py` using the dependencies above. The glossary displays the supplied wording and sources. `/api/explore` can return a glossary entry by name, and `/api/explore/glossary` supports browsing by `q` and `category`.

Future genetic analysis belongs in `backend/app/analysis/`. See the integration guide for the planned FastAPI handoff. [INTEGRATION.md](INTEGRATION.md)

## Checks

Run the backend tests from the project root.

```powershell
.\.venv\Scripts\python.exe -m pytest
```

Run the frontend checks from `frontend`. Stop its development server before the build.

```powershell
npm.cmd run typecheck
npm.cmd run build
npm.cmd run test:e2e
```

The Playwright suite starts its own production frontend and FastAPI server. On Windows it uses installed Google Chrome. Set `PLAYWRIGHT_CHANNEL` to `msedge` to use installed Edge. On other platforms, install the test browser with `npx playwright install chromium` before running the suite.

To check FastAPI directly while it is running, use PowerShell.

```powershell
Invoke-RestMethod 'http://127.0.0.1:8000/health'
Invoke-RestMethod 'http://127.0.0.1:8000/api/explore?q=allele'
Invoke-RestMethod 'http://127.0.0.1:8000/api/explore?q=Missense'
Invoke-RestMethod 'http://127.0.0.1:8000/api/explore/glossary?q=frameshift&category=Insertions%20and%20deletions'
```

If the site cannot reach FastAPI, check that the health endpoint responds and that `BACKEND_URL` matches the host and port used by Uvicorn. If Next.js chooses a different port, use the URL printed in its terminal.

## Project layout

```text
frontend/              Next.js pages, styles, and server proxy
backend/app/           FastAPI and Genome Explorer
backend/app/analysis/  Location for future Python analysis functions
tests/                 Python tests
```

## Artwork

The original decorative DNA illustration is archived in `frontend/public/dna-helix.png`. It was created with the built-in image generation tool.

<details>
<summary>Image generation prompt</summary>

> Website header illustration, no text. Create a premium science-editorial 3D visualization of a single elegant human DNA double helix, a physical molecular-style sculpture formed entirely from thousands of precise, tiny violet-blue and lavender points of light. Wide landscape composition with the helix on the center-right, extending diagonally from the lower left toward the upper right of the illustration. Make two strands and subtle ladder crossbars clearly readable, with delicate white-lilac highlights and sparse small floating particles. Deep near-black indigo backdrop (#0c1020) with the left and all outer edges dissolving into uniform dark negative space, designed to blend seamlessly into a dark web header. Quiet, sophisticated, dimensional, high contrast on the helix, restrained palette, sharp microtexture, subtle depth of field. No typography, no glyphs, no captions, no humans, no borders, no dashboards.

</details>
