from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Dict, Any
import io

from claim_extractor import extract_claims
from normalizer import normalize_claim
from retriever import retrieve_evidence
from verifier import verify_claim
from scorer import compute_truth_score

try:
    import PyPDF2
    import docx
except ImportError:
    PyPDF2 = None
    docx = None

app = FastAPI(
    title="Veritas: LLM Hallucination Auditor",
    description="Middleware for auditing LLM outputs by extracting, retrieving, and verifying factual claims.",
    version="1.0.0"
)

# Allow all origins for local development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class AuditRequest(BaseModel):
    text: str

class Evidence(BaseModel):
    text: str
    source: str
    url: str = ""
    similarity_score: float

class ClaimResult(BaseModel):
    claim: str
    status: str
    confidence: float
    evidence: List[Evidence]
    explanation: str
    truth_score: float
    highlight_color: str # "green", "red", "yellow"

class AuditResponse(BaseModel):
    claims: List[ClaimResult]
    overall_reliability: float

def process_text_for_audit(text: str) -> AuditResponse:
    if not text.strip():
        raise HTTPException(status_code=400, detail="Text cannot be empty.")
    
    # 1. Claim Extraction
    raw_claims = extract_claims(text)
    
    claim_results = []
    
    for c in raw_claims:
        # 2. Claim Normalization
        normalized_claim = normalize_claim(c)
        
        # 3. Retrieval
        evidence_items, retriever_confidence = retrieve_evidence(normalized_claim)
        
        # 4. Verification with Explanations
        label, verifier_confidence, top_evidence, explanation = verify_claim(normalized_claim, evidence_items)
        
        # 5. Scoring
        truth_score = compute_truth_score(label, verifier_confidence, retriever_confidence)
        
        # 6. Highlighting mapping
        color = "yellow"
        if label == "Supported":
            color = "green"
        elif label == "Refuted":
            color = "red"
            
        claim_results.append(ClaimResult(
            claim=normalized_claim,
            status=label,
            confidence=verifier_confidence,
            evidence=[Evidence(**ev) for ev in top_evidence], # use top_evidence returned by verifier
            explanation=explanation,
            truth_score=truth_score,
            highlight_color=color
        ))
        
    # Calculate overall reliability
    if not claim_results:
        overall_reliability = 1.0
    else:
        # Simple mean of truth scores
        overall_reliability = sum(cr.truth_score for cr in claim_results) / len(claim_results)
        
    return AuditResponse(
        claims=claim_results,
        overall_reliability=overall_reliability
    )

@app.post("/audit", response_model=AuditResponse)
async def audit_text(request: AuditRequest):
    return process_text_for_audit(request.text)

@app.post("/audit/file", response_model=AuditResponse)
async def audit_file(file: UploadFile = File(...)):
    """Extracts text from uploaded files (txt, pdf, docx) and audits them."""
    try:
        content = await file.read()
        extracted_text = ""
        
        if file.filename.endswith('.txt'):
            extracted_text = content.decode('utf-8')
            
        elif file.filename.endswith('.pdf'):
            if PyPDF2 is None:
                raise HTTPException(status_code=500, detail="PDF processing library not installed.")
            pdf_reader = PyPDF2.PdfReader(io.BytesIO(content))
            for page in pdf_reader.pages:
                extracted_text += page.extract_text() + "\n"
                
        elif file.filename.endswith('.docx'):
            if docx is None:
                raise HTTPException(status_code=500, detail="DOCX processing library not installed.")
            doc = docx.Document(io.BytesIO(content))
            extracted_text = "\n".join([para.text for para in doc.paragraphs])
            
        else:
            raise HTTPException(status_code=400, detail="Unsupported file format. Use txt, pdf, or docx.")
            
        return process_text_for_audit(extracted_text)
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing file: {str(e)}")
