import json
import os
from typing import Tuple, List, Dict
import numpy as np
import logging

try:
    from sentence_transformers import SentenceTransformer
    import chromadb
    import wikipedia
except ImportError:
    SentenceTransformer = None
    chromadb = None
    wikipedia = None

# Configure basic logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class HybridRetriever:
    def __init__(self):
        self.encoder = None
        self.chroma_client = None
        self.collection = None
        self._initialized = False

    def initialize(self):
        if self._initialized or SentenceTransformer is None:
            return
            
        # 1. Load Embedding Model
        self.encoder = SentenceTransformer('all-MiniLM-L6-v2')
        
        # 2. Setup ChromaDB (Persistent)
        # We will store the vector database in the 'data/chroma_db' directory
        db_path = os.path.join(os.path.dirname(__file__), "data", "chroma_db")
        os.makedirs(db_path, exist_ok=True)
        self.chroma_client = chromadb.PersistentClient(path=db_path)
        
        # 3. Get or Create Collection
        # ChromaDB by default uses L2 distance or Cosine based on config
        self.collection = self.chroma_client.get_or_create_collection(name="veritas_knowledge_base")
        
        self._initialized = True

    def _fetch_from_wikipedia(self, query: str) -> List[Dict]:
        """Fetches summaries from Wikipedia based on the query."""
        results = []
        try:
            # Simple heuristic: we search for the top 2 articles related to the query
            search_results = wikipedia.search(query, results=2)
            if not search_results:
                return results
                
            for title in search_results:
                try:
                    # Fetching the summary
                    summary = wikipedia.summary(title, sentences=5, auto_suggest=False)
                    results.append({
                        "id": title.replace(" ", "_"),
                        "text": summary,
                        "source": f"Wikipedia: {title}",
                        "url": f"https://en.wikipedia.org/wiki/{title.replace(' ', '_')}"
                    })
                except wikipedia.exceptions.DisambiguationError as e:
                    # Just pick the first option if disambiguation is needed
                    try:
                        first_option = e.options[0]
                        summary = wikipedia.summary(first_option, sentences=5, auto_suggest=False)
                        results.append({
                            "id": first_option.replace(" ", "_"),
                            "text": summary,
                            "source": f"Wikipedia: {first_option}",
                            "url": f"https://en.wikipedia.org/wiki/{first_option.replace(' ', '_')}"
                        })
                    except Exception:
                        continue
                except wikipedia.exceptions.PageError:
                    continue
                except Exception as e:
                    logger.warning(f"Error fetching Wikipedia page {title}: {e}")
                    continue
                    
        except Exception as e:
            logger.error(f"Error during Wikipedia search: {e}")
            
        return results

    def _add_to_chroma(self, documents: List[Dict]):
        """Indexes new documents into ChromaDB"""
        if not documents or not self.collection:
            return
            
        docs = []
        metadatas = []
        ids = []
        embeddings = []
        
        for doc in documents:
            # Avoid re-adding existing documents
            try:
                res = self.collection.get(ids=[doc["id"]])
                if res and res["ids"]:
                    continue
            except Exception:
                pass

            docs.append(doc["text"])
            metadatas.append({"source": doc["source"], "url": doc.get("url", "")})
            ids.append(doc["id"])
            # Generate embedding
            emb = self.encoder.encode(doc["text"], convert_to_numpy=True)
            embeddings.append(emb.tolist())
            
        if docs:
            logger.info(f"Adding {len(docs)} new documents to ChromaDB.")
            self.collection.add(
                documents=docs,
                embeddings=embeddings,
                metadatas=metadatas,
                ids=ids
            )

    def retrieve(self, query: str, top_k: int = 3) -> Tuple[List[Dict[str, float]], float]:
        if not self._initialized:
            self.initialize()
            
        if self.collection is None:
             return [], 0.0

        # 1. Fetch live data from Wikipedia
        logger.info(f"Fetching Wikipedia articles for query: {query}")
        wiki_docs = self._fetch_from_wikipedia(query)
        
        # 2. Add to ChromaDB (Persistent Indexing)
        self._add_to_chroma(wiki_docs)
        
        # 3. Retrieve from ChromaDB using Vector Search (FAISS equivalent)
        # We always retrieve from the DB, ensuring we search over accumulated knowledge
        query_embedding = self.encoder.encode(query, convert_to_numpy=True).tolist()
        
        results = []
        confidence = 0.0
        
        try:
            # We query for more items (top_k * 2) and filter to top_k
            db_results = self.collection.query(
                query_embeddings=[query_embedding],
                n_results=top_k,
                include=["documents", "metadatas", "distances"]
            )
            
            if db_results and db_results["documents"] and len(db_results["documents"][0]) > 0:
                docs = db_results["documents"][0]
                metas = db_results["metadatas"][0]
                dists = db_results["distances"][0]
                
                for i in range(len(docs)):
                    doc_text = docs[i]
                    meta = metas[i]
                    dist = dists[i]
                    
                    # Convert L2 distance to a similarity-like score
                    score = 1.0 / (1.0 + dist)
                    
                    results.append({
                        "text": doc_text,
                        "source": meta["source"],
                        "url": meta.get("url", ""),
                        "similarity_score": float(score)
                    })
                    
                confidence = max([r["similarity_score"] for r in results]) if results else 0.0
                
        except Exception as e:
            logger.error(f"Error querying ChromaDB: {e}")

        return results, confidence

# Global instance
_retriever_instance = HybridRetriever()

def retrieve_evidence(claim: str) -> Tuple[List[Dict[str, float]], float]:
    """
    Retrieves top-k passages from indexed database using Hybrid Retrieval.
    Dynamically fetches missing knowledge from Wikipedia.
    Returns (evidence_list, confidence_score)
    """
    return _retriever_instance.retrieve(claim, top_k=3)

