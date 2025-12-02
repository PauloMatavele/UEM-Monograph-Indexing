import reflex as rx
import PyPDF2
import datetime
import uuid
import logging
from pathlib import Path
from typing import TypedDict, Optional


class Document(TypedDict):
    id: str
    title: str
    author: str
    year: str
    abstract: str
    keywords: str
    filename: str
    upload_date: str
    status: str
    extracted_text: str
    file_size: str
    embedding_status: str
    vector_count: int
    entities: dict[str, list[str]]
    auto_keywords: list[str]


class RepositoryState(rx.State):
    active_tab: str = "upload"
    upload_title: str = ""
    upload_author: str = ""
    upload_year: str = ""
    upload_abstract: str = ""
    upload_keywords: str = ""
    is_uploading: bool = False
    upload_progress: int = 0
    documents: list[Document] = []
    selected_document: Optional[Document] = None
    is_modal_open: bool = False

    @rx.event
    def set_active_tab(self, tab: str):
        self.active_tab = tab

    @rx.event
    def set_upload_title(self, val: str):
        self.upload_title = val

    @rx.event
    def set_upload_author(self, val: str):
        self.upload_author = val

    @rx.event
    def set_upload_year(self, val: str):
        self.upload_year = val

    @rx.event
    def set_upload_abstract(self, val: str):
        self.upload_abstract = val

    @rx.event
    def set_upload_keywords(self, val: str):
        self.upload_keywords = val

    @rx.event
    def toggle_modal(self, doc: Document = None):
        self.selected_document = doc
        self.is_modal_open = not self.is_modal_open

    @rx.event
    def delete_document(self, doc_id: str):
        self.documents = [d for d in self.documents if d["id"] != doc_id]
        yield rx.toast.success("Document deleted successfully")

    @rx.event
    async def handle_upload(self, files: list[rx.UploadFile]):
        """
        Handles the file upload, saves the file, and triggers processing.
        This MUST be an async event handler without background=True to handle file streams.
        """
        if not files:
            yield rx.toast.warning("Please select a file to upload.")
            return
        if not self.upload_title or not self.upload_author:
            yield rx.toast.warning("Title and Author are required.")
            return
        self.is_uploading = True
        yield rx.toast.info("Starting upload...")
        upload_dir = rx.get_upload_dir()
        upload_dir.mkdir(parents=True, exist_ok=True)
        for file in files:
            if not file.filename.lower().endswith(".pdf"):
                yield rx.toast.error(f"File {file.filename} is not a PDF.")
                continue
            safe_filename = f"{uuid.uuid4()}_{file.filename}"
            file_path = upload_dir / safe_filename
            upload_data = await file.read()
            if len(upload_data) > 50 * 1024 * 1024:
                yield rx.toast.error(f"File {file.filename} exceeds 50MB limit.")
                continue
            with open(file_path, "wb") as f:
                f.write(upload_data)
            new_doc: Document = {
                "id": str(uuid.uuid4()),
                "title": self.upload_title,
                "author": self.upload_author,
                "year": self.upload_year
                if self.upload_year
                else str(datetime.datetime.now().year),
                "abstract": self.upload_abstract,
                "keywords": self.upload_keywords,
                "filename": safe_filename,
                "upload_date": datetime.datetime.now().strftime("%Y-%m-%d"),
                "status": "Processing",
                "extracted_text": "",
                "file_size": f"{round(len(upload_data) / 1024 / 1024, 2)} MB",
                "embedding_status": "pending",
                "vector_count": 0,
                "entities": {"PER": [], "ORG": [], "LOC": []},
                "auto_keywords": [],
            }
            self.documents.insert(0, new_doc)
            self.upload_title = ""
            self.upload_author = ""
            self.upload_year = ""
            self.upload_abstract = ""
            self.upload_keywords = ""
            from app.states.semantic_state import SemanticIndexingState
            from app.states.ner_state import NERState

            yield RepositoryState.process_document(new_doc["id"], file_path)
            yield SemanticIndexingState.generate_embedding(new_doc["id"])
            yield NERState.extract_metadata(new_doc["id"])
        self.is_uploading = False
        yield rx.toast.success("Upload complete. Processing started.")
        yield rx.clear_selected_files("upload_pdf")

    @rx.event(background=True)
    async def process_document(self, doc_id: str, file_path: str):
        """
        Background task to extract text from the uploaded PDF.
        """
        try:
            text_content = ""
            import asyncio

            await asyncio.sleep(1)
            path = Path(file_path)
            if path.exists():
                try:
                    reader = PyPDF2.PdfReader(path)
                    for page in reader.pages:
                        text = page.extract_text()
                        if text:
                            text_content += (
                                text
                                + """
"""
                            )
                except Exception as e:
                    logging.exception(f"Error reading PDF: {e}")
                    text_content = "Error extracting text."
            async with self:
                for i, doc in enumerate(self.documents):
                    if doc["id"] == doc_id:
                        self.documents[i]["extracted_text"] = text_content
                        self.documents[i]["status"] = "Ready"
                        self.documents[i]["embedding_status"] = "pending"
                        break
        except Exception as e:
            logging.exception(f"Processing error: {e}")
            async with self:
                for i, doc in enumerate(self.documents):
                    if doc["id"] == doc_id:
                        self.documents[i]["status"] = "Error"
                        break