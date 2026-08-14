# intit all the neccessary models to run the backend
from sentence_transformers import SentenceTransformer, CrossEncoder

bi_encoder = SentenceTransformer("all-MiniLM-L6-v2")
cross_encoder = CrossEncoder("cross-encoder/ms-marco-MiniLM-L-6-v2")
