import re
from rank_bm25 import BM25Okapi
import nltk
from nltk.tokenize import word_tokenize

# Download necessary NLTK data
try:
    nltk.data.find('tokenizers/punkt')
    nltk.data.find('tokenizers/punkt_tab')
except LookupError:
    nltk.download('punkt')
    nltk.download('punkt_tab')

class LexicalEngine:
    def __init__(self):
        self.bm25 = None
        self.chunks = []
        self.chunk_ids = []

    def preprocess(self, text):
        # Basic cleaning and tokenization
        text = text.lower()
        text = re.sub(r'[^\w\s]', '', text)
        return word_tokenize(text)

    def create_chunks(self, text, chunk_size=500, overlap=50):
        words = text.split()
        chunks = []
        for i in range(0, len(words), chunk_size - overlap):
            chunk = " ".join(words[i:i + chunk_size])
            chunks.append(chunk)
        return chunks

    def index_documents(self, documents):
        """
        documents: list of dicts with {"id": str, "text": str}
        """
        self.chunks = []
        self.chunk_ids = []
        tokenized_corpus = []

        for doc in documents:
            doc_chunks = self.create_chunks(doc["text"])
            for idx, chunk_text in enumerate(doc_chunks):
                chunk_id = f"{doc['id']}_chunk_{idx+1}"
                self.chunks.append(chunk_text)
                self.chunk_ids.append(chunk_id)
                tokenized_corpus.append(self.preprocess(chunk_text))

        if tokenized_corpus:
            self.bm25 = BM25Okapi(tokenized_corpus)

    def retrieve_context(self, query, top_k=3):
        if not self.bm25:
            return [], []

        tokenized_query = self.preprocess(query)
        # Get scores for all chunks
        scores = self.bm25.get_scores(tokenized_query)
        
        # Sort by score and get top_k
        top_indices = sorted(range(len(scores)), key=lambda i: scores[i], reverse=True)[:top_k]
        
        results = []
        metadata = []
        for i in top_indices:
            if scores[i] > 0:
                results.append(self.chunks[i])
                metadata.append({
                    "id": self.chunk_ids[i],
                    "score": round(scores[i], 4)
                })
        
        return results, metadata
