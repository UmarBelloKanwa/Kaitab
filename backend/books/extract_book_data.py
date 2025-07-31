import logging
import zipfile
import io
import json

from fastapi import UploadFile

from adobe.pdfservices.operation.auth.service_principal_credentials import (
    ServicePrincipalCredentials,
)
from adobe.pdfservices.operation.exception.exceptions import (
    ServiceApiException,
    ServiceUsageException,
    SdkException,
)
from adobe.pdfservices.operation.io.cloud_asset import CloudAsset
from adobe.pdfservices.operation.io.stream_asset import StreamAsset
from adobe.pdfservices.operation.pdf_services import PDFServices
from adobe.pdfservices.operation.pdf_services_media_type import PDFServicesMediaType
from adobe.pdfservices.operation.pdfjobs.jobs.extract_pdf_job import ExtractPDFJob
from adobe.pdfservices.operation.pdfjobs.params.extract_pdf.extract_element_type import (
    ExtractElementType,
)
from adobe.pdfservices.operation.pdfjobs.params.extract_pdf.extract_pdf_params import (
    ExtractPDFParams,
)
from adobe.pdfservices.operation.pdfjobs.params.extract_pdf.extract_renditions_element_type import (
    ExtractRenditionsElementType,
)
from adobe.pdfservices.operation.pdfjobs.result.extract_pdf_result import (
    ExtractPDFResult,
)
from .config import PDF_SERVICES_CLIENT_ID, PDF_SERVICES_CLIENT_SECRET
from adobe.pdfservices.operation.exception.exceptions import (
    ServiceApiException,
    ServiceUsageException,
    SdkException,
)
from requests.exceptions import Timeout, ConnectionError


class ExtractDataFromPDF:
    def __init__(self):
        self.json_data: dict | None = None
        self.other_files: list[dict] = []

    async def process(self, file: UploadFile):
        # Initialize logging
        logging.basicConfig(level=logging.INFO)

        try:
            input_stream = await file.read()

            # Initial setup, create credentials instance
            credentials = ServicePrincipalCredentials(
                client_id=PDF_SERVICES_CLIENT_ID,
                client_secret=PDF_SERVICES_CLIENT_SECRET,
            )

            # Creates a PDF Services instance
            pdf_services = PDFServices(credentials=credentials)

            # Creates an asset(s) from source file(s) and upload
            input_asset = pdf_services.upload(
                input_stream=input_stream, mime_type=PDFServicesMediaType.PDF
            )

            # Create parameters for the job
            extract_pdf_params = ExtractPDFParams(
                elements_to_extract=[
                    ExtractElementType.TEXT,
                    ExtractElementType.TABLES,
                ],
                elements_to_extract_renditions=[
                    ExtractRenditionsElementType.TABLES,
                    ExtractRenditionsElementType.FIGURES,
                ],
                add_char_info=True,
                styling_info=True,
            )

            # Creates a new job instance
            extract_pdf_job = ExtractPDFJob(
                input_asset=input_asset, extract_pdf_params=extract_pdf_params
            )

            # Submit the job and gets the job result
            location = pdf_services.submit(extract_pdf_job)
            pdf_services_response = pdf_services.get_job_result(
                location, ExtractPDFResult
            )

            # Get content from the resulting asset(s)
            result_asset: CloudAsset = pdf_services_response.get_result().get_resource()
            stream_asset: StreamAsset = pdf_services.get_content(result_asset)

            # In-memory zip processing
            zip_content = stream_asset.get_input_stream()

            with zipfile.ZipFile(io.BytesIO(zip_content)) as zip_file:
                for zip_info in zip_file.infolist():
                    filename = zip_info.filename
                    content = zip_file.read(filename)

                    # Get structured JSON output
                    if filename.endswith("structuredData.json"):
                        self.extracted_json: dict = json.loads(content.decode("utf-8"))
                    else:
                        self.other_files.append({"filename": filename, "data": content})

            return self

        except (Timeout, ConnectionError) as net_ex:
            error_detail = extract_clean_error(net_ex)
            logging.error(f"Network error occurred: {error_detail}")
            raise ValueError(
                f"Network timeout. Please check your connection and try again. {error_detail}"
            )

        except (ServiceApiException, ServiceUsageException, SdkException) as e:
            error_detail = extract_clean_error(e)
            logging.exception(
                f"Exception encountered while executing operation: {error_detail}"
            )
            raise ValueError(
                f"Exception encountered while executing operation: {error_detail}"
            )

        except Exception as e:
            error_detail = extract_clean_error(e)
            logging.exception(f"An unexpected error occurred. {error_detail}")
            raise ValueError(
                f"An unexpected error occurred while processing the PDF. {error_detail}"
            )
            


def extract_clean_error(e: Exception) -> str:
    if hasattr(e, "args") and isinstance(e.args[0], tuple):
        return str(e.args[0][1])
    return str(e)
