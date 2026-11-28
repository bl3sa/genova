# Python analysis integration

Genetic Analysis opens at `/`. The current workspace selects files and previews limited format checks in the browser. Its planned inputs are VCF (`.vcf`) and gzip-compressed VCF (`.vcf.gz`). Server uploads, results, and AI interpretation are in development. Genome Explorer runs independently at `/explorer` using its existing API endpoints.

## For the Python teammate

1. Put your analysis functions in `backend/app/analysis/`. Use plain Python functions with type hints and keep FastAPI and web UI details outside those functions.
2. For each function, describe the input format, required fields, expected output, and errors a caller should handle. For genomic files, include the format and reference assembly if your function needs them.
3. Add any Python dependencies the function needs to `backend/requirements.txt`.
4. Add a pytest case in `tests/` with a small synthetic or public fixture. Include an expected result and a case for an invalid input. Run the tests from the project root with `.\.venv\Scripts\python.exe -m pytest`.

## For the website integration

Agree on one example input and its expected output before adding a route. Define the analysis request and response in a dedicated FastAPI adapter. The adapter will validate file contents and the reference assembly, call the typed Python functions in `backend/app/analysis/`, translate expected failures into helpful errors, and return structured findings for the website.

The workspace will use those structured findings to display biological results. FastAPI will retrieve evidence for each finding and include source links, record identifiers, and review status when available. The AI interpretation will use that evidence and the agreed result fields so readers can review the findings and their sources.

Changes to the underlying Python functions can be integrated entirely in the backend while the API's response format stays stable. If a new result requires a new field or display, agree on that change together before updating the UI.

Use public or synthetic fixtures for the first integration. Decide together how the future upload feature will handle file size, storage, and deletion before accepting personal genetic data. If you later use an AI explanation for an analysis result, decide which result fields may be sent to the provider and keep raw uploads in the analysis path.
