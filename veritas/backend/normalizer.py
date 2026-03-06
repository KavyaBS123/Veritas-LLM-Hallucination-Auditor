import spacy

try:
    nlp = spacy.load("en_core_web_sm")
except OSError:
    pass # Should be handled by claim_extractor.py assuming it runs first, or we can load it here.

def normalize_claim(claim: str) -> str:
    """
    Performs basic Named Entity Recognition, standardizes entities and dates (stubbed).
    Returns normalized claim text.
    """
    try:
        # Re-ensure nlp is loaded if it failed previously
        global nlp
        if 'nlp' not in globals() or nlp is None:
             nlp = spacy.load("en_core_web_sm")
    except:
        return claim # fallback

    doc = nlp(claim)
    
    # Example logic: we could canonicalize dates (e.g. "today" -> concrete date based on metadata)
    # or expand contractions. For now, a simple whitespace cleanup and entity preservation.
    
    normalized_tokens = []
    for token in doc:
        # A full implementation would resolve aliases to canonical entities (e.g., "USA" -> "United States")
        # For our MVP, we just preserve the claim text clearly.
        normalized_tokens.append(token.text)
        
    return " ".join(normalized_tokens).strip()

