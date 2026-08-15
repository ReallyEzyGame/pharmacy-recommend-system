# intit all the neccessary models to run the backend
from sentence_transformers import SentenceTransformer, CrossEncoder

bi_encoder = SentenceTransformer("BAAI/bge-base-en-v1.5")
cross_encoder = CrossEncoder("BAAI/bge-reranker-base")
