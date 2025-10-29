from core.retriever import MultimodalRetriever

retriever = MultimodalRetriever(device="cpu")

# Test text-based search
results = retriever.search_text("black leather shoes for men", top_k=1)
for r in results:
    print(r["image_path"], r["combined_text"])


print("****************************************")
print("\n")
# Test image-based search
results = retriever.search_image("data/small/85/85321b64.jpg", top_k=1)
for r in results:
    print(r["image_path"], r["combined_text"])
