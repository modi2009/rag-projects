import csv
import os
import json
# Define paths (adjust these to your actual directory structure)
images_csv = 'data/metadata/images.csv'  # Path to the CSV file with image_id and path
output_json = 'combined_listings_with_paths.jsonl'  # Output file path

# Step 1: Load the image_id to path mapping from the CSV
print("Loading image mapping from CSV...")
image_map = {}
with open(images_csv, 'r', encoding='utf-8') as csvfile:
    reader = csv.DictReader(csvfile)
    for row in reader:
        image_map[row['image_id']] = row['path']
print(f"Loaded {len(image_map)} images")

# Step 2: Process listings and create combined data (but only print one example)
print("Processing listings...")




products = []
filepath = os.path.join('data/english_rag_output_no_imag_path.jsonl')
with open(filepath, 'r', encoding='utf-8') as jsonfile:
    for line in jsonfile:
      if line.strip():
          product = json.loads(line)
          
          # Add main image path if exists
          if 'image_id' in product :
              product['image_path'] = 'data/small/' + image_map.get(product['image_id'], None)

          

          
              products.append(product)

print(len(products))
print("lengs of records:" +str(len(products)))
with open('rag_processed_with_images.jsonl', 'w', encoding='utf-8') as f:
    for product in products:
        f.write(json.dumps(product, ensure_ascii=False) + '\n')



