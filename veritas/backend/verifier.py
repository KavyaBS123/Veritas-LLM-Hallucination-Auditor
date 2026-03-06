from typing import List, Dict, Tuple
import os
import logging

try:
    from transformers import pipeline
except ImportError:
    pipeline = None

# Configure basic logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class VerificationEngine:
    def __init__(self):
        self.classifier = None
        self.qa_pipeline = None
        self._initialized = False

    def initialize(self):
        if self._initialized or pipeline is None:
            return
            
        # 1. NLI Model for Entailment/Contradiction
        model_name = "cross-encoder/nli-deberta-v3-small"
        try:
            self.classifier = pipeline("text-classification", model=model_name)
        except Exception as e:
            logger.warning(f"Failed to load NLI model {e}")
            self.classifier = None
            
        # 2. Extractive QA Model for Explanations
        qa_model_name = "deepset/roberta-base-squad2"
        try:
            self.qa_pipeline = pipeline("question-answering", model=qa_model_name)
        except Exception as e:
            logger.warning(f"Failed to load QA model {e}")
            self.qa_pipeline = None
            
        self._initialized = True

    def _extract_explanation(self, claim: str, context: str, label: str) -> str:
        """Extracts a precise snippet explaining why the claim is supported or refuted."""
        if not self.qa_pipeline:
            return "QA pipeline unavailable for explanation."
            
        try:
            # We formulate a question based on the NLI label
            if label == "Supported":
                question = f"What supports the claim: '{claim}'?"
            elif label == "Refuted":
                question = f"What refutes or contradicts the claim: '{claim}'?"
            else:
                return "No definitive explanation available."
                
            result = self.qa_pipeline(question=question, context=context)
            if result and "answer" in result:
               return result["answer"].capitalize()
        except Exception as e:
            logger.error(f"Error extracting explanation: {e}")
            
        return "Explanation could not be generated."

    def verify(self, claim: str, evidence: List[Dict]) -> Tuple[str, float, List[Dict], str]:
        if not self._initialized:
            self.initialize()
            
        if not evidence or self.classifier is None:
             return "Insufficient Evidence", 0.0, evidence, "No evidence provided."
             
        entailment_scores = []
        contradiction_scores = []
        best_doc_for_explanation = None
        highest_score_overall = -1.0
        final_label = "Insufficient Evidence"
        
        for doc in evidence:
            text_pair = {"text": claim, "text_pair": doc["text"]}
            
            try:
                result = self.classifier(text_pair, top_k=None) 
                
                # Handle different pipeline return formats
                if isinstance(result, list) and len(result) > 0 and isinstance(result[0], list):
                    scores_by_label = {r['label'].lower(): r['score'] for r in result[0]}
                elif isinstance(result, list) and len(result) > 0 and isinstance(result[0], dict) and 'label' in result[0]:
                    if isinstance(result[0].get('score'), float):
                        label = result[0]['label'].lower()
                        score = result[0]['score']
                        scores_by_label = {label: score}
                    else:
                         scores_by_label = {}
                else:
                    scores_by_label = {}

                ent_score = scores_by_label.get('entailment', scores_by_label.get('label_1', 0.0))
                con_score = scores_by_label.get('contradiction', scores_by_label.get('label_0', 0.0))
                
                entailment_scores.append(ent_score)
                contradiction_scores.append(con_score)
                doc["entailment_score"] = ent_score
                doc["contradiction_score"] = con_score
                
                # Track the best document to extract explanations from
                max_doc_score = max(ent_score, con_score)
                if max_doc_score > highest_score_overall:
                    highest_score_overall = max_doc_score
                    best_doc_for_explanation = doc["text"]
                    
            except Exception as e:
                logger.error(f"Error classifying: {e}")
                entailment_scores.append(0.0)
                contradiction_scores.append(0.0)

        if not entailment_scores:
            return "Insufficient Evidence", 0.0, evidence, "No evidence analyzed."

        max_ent = max(entailment_scores)
        max_con = max(contradiction_scores)
        final_score = 0.0
        
        if max_con > 0.6: # Refutation threshold
            final_label = "Refuted"
            final_score = max_con
        elif max_ent > 0.6: # Support threshold
            final_label = "Supported"
            final_score = max_ent
        else:
            final_label = "Insufficient Evidence"
            final_score = max(max_ent, max_con)
            
        # Generate explanation using the best matching document
        explanation = "No explanation generated."
        if best_doc_for_explanation and final_label in ["Supported", "Refuted"]:
             explanation = self._extract_explanation(claim, best_doc_for_explanation, final_label)
             
        return final_label, final_score, evidence, explanation

_verifier_instance = VerificationEngine()

def verify_claim(claim: str, evidence: List[Dict]) -> Tuple[str, float, List[Dict], str]:
    """
    Uses NLI classification to verify claim against evidence.
    Also extracts a concise explanation.
    Returns (Label, Confidence, Supporting Evidence, Explanation)
    """
    return _verifier_instance.verify(claim, evidence)
