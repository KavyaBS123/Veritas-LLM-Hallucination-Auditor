def compute_truth_score(label: str, verifier_confidence: float, retriever_confidence: float) -> float:
    """
    Computes a normalized truth likelihood score (0 to 1).
    We base it on:
    Truth Score = Evidence-backed confidence of support.
    
    If supported, score tends towards 1.0 (weighted by retrieval & verification confidence)
    If refuted, score tends towards 0.0
    If insufficient evidence, score is around 0.5
    """
    base_score = 0.5
    
    # Weight verifier confidence by how good the retrieval was (simple heuristic)
    # If we retrieved garbage, our verification confidence means less
    effective_confidence = verifier_confidence * retriever_confidence
    
    if label == "Supported":
        base_score += 0.5 * effective_confidence
    elif label == "Refuted":
        base_score -= 0.5 * effective_confidence
        
    # Clamp between 0.0 and 1.0
    return max(0.0, min(1.0, float(base_score)))

