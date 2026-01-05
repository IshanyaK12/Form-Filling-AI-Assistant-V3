"""Document processing routes."""

from fastapi import APIRouter, UploadFile, File

router = APIRouter()

@router.post("/upload")
async def upload_document(file: UploadFile = File(...)):
    """Upload a document for processing."""
    return {"filename": file.filename, "message": "Document uploaded"}

@router.get("/{document_id}")
async def get_document(document_id: str):
    """Retrieve a processed document."""
    return {"document_id": document_id, "message": "Document retrieved"}

@router.delete("/{document_id}")
async def delete_document(document_id: str):
    """Delete a document."""
    return {"document_id": document_id, "message": "Document deleted"}
