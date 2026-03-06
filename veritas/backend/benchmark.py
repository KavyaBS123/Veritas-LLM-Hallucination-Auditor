import json
import logging
from typing import List, Dict
import random

# We import the required backend modules
from claim_extractor import extract_claims
from normalizer import normalize_claim
from retriever import retrieve_evidence
from verifier import verify_claim
from scorer import compute_truth_score

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Mock FEVER dataset for demonstration
MOCK_FEVER = [
    {"id": 1, "claim": "The Eiffel Tower is in Paris.", "label": "SUPPORTS"},
    {"id": 2, "claim": "Python is a snake.", "label": "REFUTES"},
    {"id": 3, "claim": "Albert Einstein was born in Mars.", "label": "REFUTES"},
    {"id": 4, "claim": "Water boils at 100 degrees Celsius.", "label": "SUPPORTS"},
]

def load_dataset(path: str = None) -> List[Dict]:
    if path:
        try:
            with open(path, 'r') as f:
                return [json.loads(line) for line in f]
        except Exception as e:
            logger.warning(f"Could not load dataset from {path}, using mock dataset: {e}")
            return MOCK_FEVER
    return MOCK_FEVER

def evaluate_system(dataset: List[Dict]):
    """
    Evaluates the auditor against a standard dataset (e.g. FEVER format)
    Computes Accuracy, Precision, Recall, F1
    """
    logger.info(f"Starting benchmark on {len(dataset)} examples...")
    
    y_true = []
    y_pred = []
    
    for item in dataset:
        claim = item["claim"]
        true_label = item["label"]
        
        # 1. Normalize
        normalized = normalize_claim(claim)
        
        # 2. Retrieve
        evidence, ret_conf = retrieve_evidence(normalized)
        
        # 3. Verify
        pred_label, ver_conf, _ = verify_claim(normalized, evidence)
        
        # Mapping true labels to our system API
        # FEVER labels: SUPPORTS, REFUTES, NOT ENOUGH INFO
        if true_label == "SUPPORTS":
            y_true.append("Supported")
        elif true_label == "REFUTES":
            y_true.append("Refuted")
        else:
            y_true.append("Insufficient Evidence")
            
        y_pred.append(pred_label)
        
    # Metrics computation
    correct = sum(1 for t, p in zip(y_true, y_pred) if t == p)
    accuracy = correct / len(dataset) if dataset else 0.0
    
    # Calculate Precision, Recall, F1 for the "Supported" class as a demo
    tp_s = sum(1 for t, p in zip(y_true, y_pred) if t == "Supported" and p == "Supported")
    fp_s = sum(1 for t, p in zip(y_true, y_pred) if t != "Supported" and p == "Supported")
    fn_s = sum(1 for t, p in zip(y_true, y_pred) if t == "Supported" and p != "Supported")
    
    precision = tp_s / (tp_s + fp_s) if (tp_s + fp_s) > 0 else 0.0
    recall = tp_s / (tp_s + fn_s) if (tp_s + fn_s) > 0 else 0.0
    f1 = 2 * (precision * recall) / (precision + recall) if (precision + recall) > 0 else 0.0
    
    logger.info(f"--- Benchmark Results ---")
    logger.info(f"Accuracy:  {accuracy:.4f}")
    logger.info(f"Precision (Supported): {precision:.4f}")
    logger.info(f"Recall (Supported):    {recall:.4f}")
    logger.info(f"F1 Score (Supported):  {f1:.4f}")

if __name__ == "__main__":
    import sys
    dataset_path = sys.argv[1] if len(sys.argv) > 1 else None
    dataset = load_dataset(dataset_path)
    evaluate_system(dataset)
