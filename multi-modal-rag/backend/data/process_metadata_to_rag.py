import json

def create_rag_entries_from_english_json(english_file: str, output_file: str):
    """Simple RAG creation from English-only JSON - preserve all values"""
    
    rag_entries = []
    
    with open(english_file, 'r', encoding='utf-8') as f:
        for line in f:
            try:
                product = json.loads(line.strip())
                
                # Extract ALL English values from each field
                def get_all_values(field):
                    if not field:
                        return []
                    return [item.get('value', '') for item in field if item.get('value')]
                
                # Get all English content
                brands = get_all_values(product.get('brand', []))
                names = get_all_values(product.get('item_name', []))
                bullets = get_all_values(product.get('bullet_point', []))
                keywords = get_all_values(product.get('item_keywords', []))
                materials = get_all_values(product.get('material', []))
                
                # Color handling
                colors = []
                color_data = product.get('color', [])
                for c in color_data:
                    val = c.get('value', '')
                    std = c.get('standardized_values', [])
                    if val:
                        colors.append(f"{val} {' '.join(std)}" if std else val)
                
                # Product type
                pt = product.get('product_type', '')
                product_type = pt if isinstance(pt, str) else get_all_values(pt)
                
                # Build combined text with ALL values
                parts = []
                if brands: parts.append(f"Brand: {' | '.join(brands)}")
                if names: parts.append(f"Product: {' | '.join(names)}")
                if colors: parts.append(f"Color: {' | '.join(colors)}")
                if materials: parts.append(f"Material: {' | '.join(materials)}")
                if product_type: parts.append(f"Category: {' | '.join([str(pt)] if isinstance(product_type, str) else product_type)}")
                if bullets: parts.append(f"Features: {' | '.join(bullets[:8])}")  # Limit bullets
                if keywords: parts.append(f"Keywords: {' | '.join(keywords[:12])}")  # More keywords for semantics
                
                combined_text = ". ".join(parts)
                
                # Skip if too little content
                if len(combined_text) < 50:
                    continue
                
                # Limit length
                if len(combined_text) > 2000:
                    combined_text = combined_text[:2000] + "..."
                
                item_id = product.get('item_id', '')
                marketplace = product.get('marketplace', '')
                
                # Main image
                main_id = product.get('main_image_id')
                if main_id:
                    rag_entries.append({
                        "image_id": main_id,
                        "image_type": "main",
                        "item_id": item_id,
                        "combined_text": combined_text,
                        "marketplace": marketplace
                    })
                
                # Other images
                other_ids = product.get('other_image_id', [])
                for img_id in other_ids:
                    if img_id:
                        rag_entries.append({
                            "image_id": img_id,
                            "image_type": "additional",
                            "item_id": item_id,
                            "combined_text": combined_text,
                            "marketplace": marketplace
                        })
                        
            except json.JSONDecodeError:
                continue
    
    # Save RAG entries
    with open(output_file, 'w', encoding='utf-8') as f:
        for entry in rag_entries:
            f.write(json.dumps(entry, ensure_ascii=False) + '\n')
    
    print(f"Created {len(rag_entries)} RAG entries")
    print(f"Main images: {sum(1 for e in rag_entries if e['image_type'] == 'main')}")
    print(f"Additional images: {sum(1 for e in rag_entries if e['image_type'] == 'additional')}")
    
    return rag_entries
create_rag_entries_from_english_json('data/english_only_products.jsonl','data/english_rag_output_no_imag_path.jsonl')