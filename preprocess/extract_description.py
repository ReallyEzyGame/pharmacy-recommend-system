# Medicine description field cannot be used to feed a RAG without getting a poor output
# Extract main item and data so it can be feed into a RAG

import pandas as pd
from pydantic import BaseModel, Field
from typing import List
from ollama import chat

class DrugDetails(BaseModel):
    indications: List[str] = Field(description="The medical conditions this drug actually treats.")
    side_effects: List[str] = Field(description="The negative side effects caused by the drug.")
    contraindications: List[str] = Field(description="Warnings, precautions, or who should not take the drug.")
    mechanism: str = Field(description="A brief summary of how the drug works.")

def process_medical_dataset(csv_path: str, output_path: str):
    df = pd.read_csv(csv_path)
    extracted_records = []

    for index, row in df.iterrows():
        raw_text = row.get('drug_content', '')
        if not isinstance(raw_text, str) or not raw_text.strip():
            continue

        try:
            response = chat(
                model="medgemma:4b",
                messages=[
                    {
                        'role': 'system',
                        'content': 'You are a precise medical extraction system. You must extract the exact clinical details from the provided text.'
                    },
                    {
                        'role': 'user',
                        'content': f"Extract the medical details from this product description:\n\n{raw_text}"
                    }
                ],
                format=DrugDetails.model_json_schema(), # force json
                options={'temperature': 0.0}        # extraction
            )

            parsed_data = DrugDetails.model_validate_json(response.message.content)
            clean_record = {
                "med_name": row.get('med_name'),
                "generic_name": row.get("generic_name"),
                "indications": ", ".join(parsed_data.indications),
                "side_effects": ", ".join(parsed_data.side_effects),
                "contraindications": ",".join(parsed_data.contraindications),
                "mechanism": parsed_data.mechanism,
                "clean_ingredients": row.get("clean_ingredients")
            }
            extracted_records.append(clean_record)
            print(f"Successfully extracted: {row.get('med_name')}")
        except Exception as e:
            print(f"Failed to extract {row.get('med_name')}: {e}")

    clean_df = pd.DataFrame(extracted_records)
    clean_df.to_csv(output_path, index=False)
    print(f"\nExtraction complete! Saved to {output_path}")


if __name__ == "__main__":
    process_medical_dataset("data/medicines_enriched.csv", "data/structured_medicines.csv")