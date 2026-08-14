import sys
import pandas as pd
from elasticsearch import helpers
from core.ingest import es
from core.model import bi_encoder

print("Loading and cleaning dataset...")
df = pd.read_csv('data/medicines_enriched.csv')

# Drop unnecessary URL columns to save space
df.drop(columns=["disease_url", "med_url", "img_urls"], inplace=True, errors="ignore")

# Replace missing value NaN with empty strings
df.fillna("", inplace=True)

# give the AI more context for embedding
df['combined_text'] = df['generic_name'] + " " + df["drug_content"]

print("Loading Transformer bi_encoder")



index_name = "medicines"
mapping = {
    "mappings": {
        "properties": {
            "med_name" : {"type": "text"},
            "disease_name": {"type": "keyword"},
            "drug_manufacturer": {"type": "keyword"},
            "generic_name": {"type": "text"},
            "drug_content": {"type": "text"},
            "clean_ingredients": {"type": "keyword"},
            "content_vector": {
                "type": "dense_vector",
                "dims": 384,
                "index": True,
                "similarity": "cosine"
            }
        }
    }
}

if es.indices.exists(index=index_name):
    count = es.count(index=index_name)['count']
    if count > 0:
        print(f"Index '{index_name}' already has {count} docs, skiping")
        sys.exit(0)
    else:
        print("Index exists but is empty - will re-index")
else:
    es.indices.create(index=index_name, body=mapping)
    print(f"Create index '{index_name}'")
    
# Delete index if it already exists for a fresh start, then create it
# try:
#     es.indices.create(index=index_name, body=mapping)
#     print(f"Created Elasticsearch index: '{index_name}'")
# except Exception: 
#     pass

def generate_actions(dataframe: pd.DataFrame):
    for index, row in dataframe.iterrows():
        text_to_embed = row['combined_text'] if row["combined_text"].strip() else row['med_name']
        vector = bi_encoder.encode(text_to_embed).tolist()
        ingredients_array = [ing.strip() for ing in row['clean_ingredients'].split(',')] if row['clean_ingredients'] else []

        yield {
            "_index": index_name,
            "_id": index,
            "_source": {
                "med_name": row['med_name'],
                "disease_name": row['disease_name'],
                "drug_manufacturer": row['drug_manufacturer'],
                "generic_name": row['generic_name'],
                "drug_content": row['drug_content'],
                "clean_ingredients": ingredients_array,
                "content_vector": vector
            }
        }

print(f"Generating vectors and indexing {len(df)} documents. This will take a few minutes...")
helpers.bulk(es, generate_actions(df))
print("Phase 1 Complete! Data is successfully indexed.")