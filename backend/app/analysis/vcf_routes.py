
import tempfile
from pathlib import Path
from urllib.error import HTTPError, URLError

from fastapi import APIRouter, File, HTTPException, UploadFile
from starlette.concurrency import run_in_threadpool

from .vcf_parser import parse_vcf
from .vep_client import annotate_variants

router = APIRouter(prefix="/api", tags=["VCF"])


@router.post("/upload-vcf")
async def upload_vcf(file: UploadFile = File(...)):

    if not file.filename or not file.filename.lower().endswith(".vcf"):
        raise HTTPException(
            status_code=400,
            detail="Please upload a .vcf file."
        )

    temp_path = None

    try:
        # Save uploaded file temporarily
        with tempfile.NamedTemporaryFile(
            mode="wb",
            suffix=".vcf",
            delete=False
        ) as temp_file:
            temp_file.write(await file.read())
            temp_path = temp_file.name

        # Parse the VCF file
        variants = await run_in_threadpool(parse_vcf, temp_path)

        # Annotate variants with Ensembl VEP
        try:
            annotations = await run_in_threadpool(annotate_variants, variants)

        except HTTPError as error:
            error_details = error.read().decode(
                "utf-8", errors="replace"
            )
            print("VEP HTTP ERROR:", error.code, error_details)

            raise HTTPException(
                status_code=502,
                detail=f"Ensembl VEP error {error.code}: {error_details}"
            )

        except (URLError, TimeoutError, OSError, ValueError) as error:
            print("VEP CONNECTION ERROR:", repr(error))

            raise HTTPException(
                status_code=502,
                detail=f"Could not connect to Ensembl VEP: {error}"
            )

        return {
            "filename": file.filename,
            "number_of_variants": len(variants),
            "variants": variants,
            "annotations": annotations
        }

    except (UnicodeDecodeError, ValueError):
        raise HTTPException(
            status_code=400,
            detail="Could not read the VCF file."
        )

    finally:
        if temp_path:
            Path(temp_path).unlink(missing_ok=True)

        await file.close()

