"""
CodeBERT embedder for generating vector representations of code and rubrics.
"""
from typing import List, Union
import torch
from transformers import AutoTokenizer, AutoModel

class CodeBERTEmbedder:
    """Wrapper around CodeBERT to generate embeddings."""
    
    def __init__(self, model_name: str = "microsoft/codebert-base"):
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        self.tokenizer = AutoTokenizer.from_pretrained(model_name)
        self.model = AutoModel.from_pretrained(model_name).to(self.device)
        self.model.eval()

    def generate_embeddings(self, texts: Union[str, List[str]]) -> List[List[float]]:
        """
        Generate vector embeddings for a list of texts (or a single text).
        """
        if isinstance(texts, str):
            texts = [texts]

        # Tokenize inputs
        inputs = self.tokenizer(texts, padding=True, truncation=True, return_tensors="pt", max_length=512)
        inputs = {k: v.to(self.device) for k, v in inputs.items()}

        with torch.no_grad():
            outputs = self.model(**inputs)
            # Use the CLS token representation as the embedding
            cls_embeddings = outputs.last_hidden_state[:, 0, :]
            
        return cls_embeddings.cpu().numpy().tolist()
