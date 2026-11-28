
import tempfile
from pathlib import Path
from urllib.error import HTTPError, URLError

from fastapi import APIRouter, File, HTTPException, UploadFile
from starlette.concurrency import run_in_threadpool

from .vcf_parser import VcfFormatError, parse_vcf
from .vep_client import UnexpectedVepResponse, annotate_variants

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
            temp_path = temp_file.name
            temp_file.write(await file.read())

        # Parse the VCF file
        variants = await run_in_threadpool(parse_vcf, temp_path)
        if not variants:
            raise HTTPException(status_code=400, detail="No variant records were found in this VCF file.")

        # Annotate variants with Ensembl VEP
        try:
            annotations = await run_in_threadpool(annotate_variants, variants)

        except HTTPError as error:
            error.close()
            raise HTTPException(
                status_code=502,
                detail="Ensembl VEP could not annotate the VCF. Check that the file uses GRCh38 or try again later."
            ) from error

        except UnexpectedVepResponse as error:
            raise HTTPException(
                status_code=502,
                detail="Ensembl VEP returned an unexpected annotation response. Try again."
            ) from error

        except (URLError, OSError) as error:
            raise HTTPException(
                status_code=502,
                detail="Could not connect to Ensembl VEP. Try again in a moment."
            ) from error

        return {
            "filename": file.filename,
            "number_of_variants": len(variants),
            "variants": variants,
            "annotations": annotations
        }

    except VcfFormatError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error

    except UnicodeDecodeError as error:
        raise HTTPException(
            status_code=400,
            detail="The VCF could not be read as UTF-8 text. Choose an uncompressed .vcf file."
        ) from error

    finally:
        if temp_path:
            Path(temp_path).unlink(missing_ok=True)

        await file.close()

