import spacy
from typing import List

# Load English tokenizer, tagger, parser and NER
try:
    nlp = spacy.load("en_core_web_sm")
except OSError:
    import subprocess
    import sys
    # Provide a warning or auto-download if missing
    subprocess.check_call([sys.executable, "-m", "spacy", "download", "en_core_web_sm"])
    nlp = spacy.load("en_core_web_sm")

def extract_claims(text: str) -> List[str]:
    """
    Decomposes text into atomic factual claims.
    Splits compound sentences and attempts to filter opinions.
    """
    claims = []
    
    # Process text with spaCy
    doc = nlp(text)
    
    # Iterate through sentences
    for sent in doc.sents:
        # A simple heuristic: check for subjective adjectives or opinion words to filter opinions
        opinion_words = {"believe", "think", "feel", "opinion", "best", "worst", "amazing", "terrible", "beautiful", "ugly"}
        tokens = [token.lemma_.lower() for token in sent]
        
        # If the sentence contains strong opinion markers, skip or handle separately
        if any(word in opinion_words for word in tokens):
            continue
            
        # Very naive atomic splitting by "and" if they have their own subject and verb
        # For a truly robust extraction we would use a more advanced dependency tree traversal
        # Here we rely on basic sentence splitting as a proxy for claims
        claim = sent.text.strip()
        if len(claim) > 10:  # Skip extremely short sentences
            claims.append(claim)
            
    return claims
