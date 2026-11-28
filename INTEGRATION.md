# Python analysis integration

Genetic Analysis opens at `/` and accepts uncompressed human `.vcf` files using GRCh38. The browser checks the VCF version header. On **Run analysis**, the Next.js proxy forwards the multipart `file` field to FastAPI’s `POST /api/upload-vcf`. Genome Explorer runs independently at `/explorer` using its existing API endpoints.

## For the Python teammate

1. Put your analysis functions in `backend/app/analysis/`. Use plain Python functions with type hints and keep FastAPI and web UI details outside those functions.
2. For each function, describe the input format, required fields, expected output, and errors a caller should handle. For genomic files, include the format and reference assembly if your function needs them.
3. Add any Python dependencies the function needs to `backend/requirements.txt`.
4. Add a pytest case in `tests/` with a small synthetic or public fixture. Include an expected result and a case for an invalid input. Run the tests from the project root with `.\.venv\Scripts\python.exe -m pytest`.

## For the website integration

The upload route calls `parse_vcf` and `annotate_variants` in `backend/app/analysis/`. It returns `filename`, `number_of_variants`, `variants`, and `annotations`. The backend sends variant coordinates, IDs, and alleles to Ensembl VEP. The user supplies the GRCh38 file, and the endpoint uses Ensembl’s human GRCh38 service. [Ensembl human assembly](https://rest.ensembl.org/info/assembly/homo_sapiens)

The workspace displays those results with plain-language definitions of reported consequence terms and links from available identifiers. Any future AI interpretation should use the agreed result fields and independently retrieved evidence.

Changes to the underlying Python functions can be integrated entirely in the backend while the API's response format stays stable. If a new result requires a new field or display, agree on that change together before updating the UI.

Use public or synthetic files for integration tests. FastAPI reads the upload from a temporary file and removes it after processing. Keep raw uploads in the analysis path when adding future explanations.
