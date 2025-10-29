import json
from typing import Dict, Any, List, Union
import os
import csv
def is_english_language_tag(lang_tag: str) -> bool:
    """Check if language tag contains English"""
    if not lang_tag:
        return False
    return lang_tag.startswith('en_') or lang_tag == 'en'

def filter_metadata_to_english_only(metadata_list: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Filter metadata to keep ONLY English entries, remove non-English completely"""
    if not metadata_list:
        return []
    
    english_entries = []
    for item in metadata_list:
        lang_tag = item.get('language_tag')
        
        # Keep ONLY if it's English
        if is_english_language_tag(lang_tag):
            # Only keep if it has meaningful value
            value = item.get('value', '')
            if value and str(value).strip():  # Skip empty values
                english_entries.append(item)
    
    return english_entries

def filter_product_to_english_strict(product: Dict[str, Any]) -> Dict[str, Any]:
    """Strict filtering: remove fields without English content entirely"""
    english_product = {}
    
    # Fields that contain language-tagged metadata
    language_fields = [
        'brand', 'bullet_point', 'item_name', 'item_keywords', 
        'material', 'model_name', 'model_number', 'model_year',
        'fabric_type', 'finish_type', 'item_shape', 'style', 'pattern',
        'product_description'
    ]
    
    # Copy non-language fields first
    non_language_fields = [
        'item_id', 'country', 'domain_name', 'item_dimensions', 
        'item_weight', 'main_image_id', 'other_image_id', 'marketplace',
        'product_type', 'spin_id', '3dmodel_id', 'color_code', 'node'
    ]
    
    for field in non_language_fields:
        if field in product:
            english_product[field] = product[field]
        # Ensure essential fields exist
        if field == 'other_image_id':
            english_product[field] = english_product.get(field, [])
        elif field in ['main_image_id', 'spin_id', '3dmodel_id']:
            english_product[field] = english_product.get(field, '')
    
    # Filter language fields - only keep if English content exists
    for field in language_fields:
        if field in product:
            filtered_data = filter_metadata_to_english_only(product[field])
            # Only keep field if it has English entries
            if filtered_data:
                english_product[field] = filtered_data
    
    # Special handling for 'color' field
    if 'color' in product:
        color_data = product['color']
        english_colors = []
        for color_item in color_data:
            lang_tag = color_item.get('language_tag', '')
            if is_english_language_tag(lang_tag):
                value = color_item.get('value', '')
                if value and str(value).strip():
                    english_colors.append(color_item)
        if english_colors:
            english_product['color'] = english_colors
    
    # Handle product_type if it's language-tagged
    if 'product_type' in product and isinstance(product['product_type'], list):
        pt_filtered = filter_metadata_to_english_only(product['product_type'])
        if pt_filtered:
            english_product['product_type'] = pt_filtered
        else:
            english_product['product_type'] = ''  # Keep as empty string if no English
    
    return english_product

def has_meaningful_english_content(product: Dict[str, Any]) -> bool:
    """Check if product has essential English content for RAG"""
    essential_fields = ['item_name', 'brand', 'bullet_point', 'item_keywords']
    
    # Must have at least one essential field with English content OR main image
    has_essential = False
    for field in essential_fields:
        if field in product and product[field]:  # Field exists and has content
            has_essential = True
            break
    
    # Must have main image or other images
    has_images = bool(product.get('main_image_id') or product.get('other_image_id', []))
    
    return has_essential and has_images

def create_english_only_json_strict(input_files: str, output_file: str):
    """Create English-only JSON: remove all non-English metadata completely"""
    
    english_products = []
    total_products = 0
    english_products_count = 0
    skipped_no_english = 0
    skipped_no_images = 0
    for filename in os.listdir(input_files):
      if filename.endswith('.json'):  
        filename = os.path.join(input_files, filename)
        with open(filename, 'r', encoding='utf-8') as f:
            for line_num, line in enumerate(f, 1):
                line = line.strip()
                if not line:
                    continue
                    
                total_products += 1
                try:
                    product = json.loads(line)
                    english_product = filter_product_to_english_strict(product)
                    
                    # Only keep if has meaningful English content AND images
                    if has_meaningful_english_content(english_product):
                        english_products.append(english_product)
                        english_products_count += 1
                    else:
                        if not has_meaningful_english_content(english_product):
                            if not (english_product.get('main_image_id') or english_product.get('other_image_id', [])):
                                skipped_no_images += 1
                            else:
                                skipped_no_english += 1
                                
                except json.JSONDecodeError as e:
                    print(f"Error parsing line {line_num}: {e}")
                    continue
    
    # Save only products with English content
    with open(output_file, 'w', encoding='utf-8') as f:
        for product in english_products:
            f.write(json.dumps(product, ensure_ascii=False) + '\n')
    
    print(f"Total products processed: {total_products}")
    print(f"English products saved: {english_products_count}")
    print(f"Skipped (no English content): {skipped_no_english}")
    print(f"Skipped (no images): {skipped_no_images}")
    print(f"English-only JSON saved to: {output_file}")
    
    # Debug: show sample structure
    if english_products:
        print("\nSample English-only product structure:")
        sample = english_products[0]
        print(f"Fields with English content: {list(sample.keys())}")
        for field in ['brand', 'item_name', 'bullet_point']:
            if field in sample and sample[field]:
                print(f"  {field}: {len(sample[field])} English entries")
    
    return english_products

create_english_only_json_strict('data/listings/metadata', 'english_only_products.jsonl')

