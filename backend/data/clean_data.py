import pandas as pd
import re


# TO DO: FIX IT FOR MORE ROBUST HANDLE EDGE CASES
def extract_ingredients(raw_text):
    if not isinstance(raw_text, str) or not raw_text.strip():
        return []

    # 1. Remove the redundant "Generic Name " prefix
    text = re.sub(r'^Generic Name\s+', '', raw_text, flags=re.IGNORECASE)
    
    # 2. Split combination drugs by the '+' symbol
    components = text.split('+')
    
    cleaned_ingredients = []
    for component in components:
        # FIX: Added \s* at the beginning of the regex to catch the space before the number
        clean_name = re.sub(r'\s*[\d\.]+\s*(mg|%|ml|gm|mcg|FIP|IU).*$', '', component, flags=re.IGNORECASE)
        
        clean_name = clean_name.strip().lower()
        
        if clean_name and clean_name != "skin care":
            cleaned_ingredients.append(clean_name)
            
    # FIX: Join the list into a clean, comma-separated string for the CSV
    return ", ".join(cleaned_ingredients)

print("Loading raw dataset...")
df = pd.read_csv("data/medicines.csv")

print("Extracting and standardizing generic ingredients...")
# Apply the function to create a new column containing a clean list of ingredients
df['clean_ingredients'] = df['generic_name'].apply(extract_ingredients)

# Save the enriched data to a new file
output_file = "medicines_enriched.csv"
df.to_csv(output_file, index=False)
print(f"Data enrichment complete! Saved to {output_file}")

# Print a sample to verify it worked
print("\nSample Output:")
print(df[['generic_name', 'clean_ingredients']].head(10))