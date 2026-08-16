# intit all the neccessary models to run the backend
import os
from sentence_transformers import SentenceTransformer, CrossEncoder

BI_ENCODER_MODEL_NAME = os.getenv("BI_ENCODER_MODEL_NAME", "all-mpnet-base-v2")
CROSS_ENCODER_MODEL_NAME = os.getenv("CROSS_ENCODER_MODEL_NAME", "ms-marco-MiniLM-L-12-v2")


bi_encoder = SentenceTransformer(BI_ENCODER_MODEL_NAME)
cross_encoder = CrossEncoder(CROSS_ENCODER_MODEL_NAME)
