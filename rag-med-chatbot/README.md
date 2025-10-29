# MedGuide RAG Chatbot

MedGuide is a Retrieval-Augmented Generation (RAG) chatbot designed to explore medical guidelines, such as the 2025 AHA/ACC hypertension guideline. It combines vector search with generative AI to provide clear, contextual answers through a simple chat interface.

**Disclaimer**: This project is for educational purposes only. It is not a medical device and should not replace professional medical advice.

---
## Features

- Extracts and cleans text from medical guideline PDFs

- Stores embeddings in a FAISS vector database

- Retrieves relevant sections when you ask a question

- Uses Gemini API to generate human-like responses

- Provides a simple chat interface via Flask

---

## Getting Started

- Clone this repository to your computer

- Install dependencies using: pip install -r requirements.txt

- Create a .env file in the project root and add your Gemini API key:

- GOOGLE_API_KEY=your_api_key_here

- Make sure .env is in .gitignore so you don’t share your key publicly

---

## Preparing the Data

- Place your guideline PDF files inside: data/raw_extracted/

- Run the main pipeline script: python scripts/process_all.py

- This will:

- Extract text from the PDFs

- Clean the formatting

- Generate embeddings

- Build a FAISS vector store in data/vector_store/

---

## Running the Chatbot

- Start the backend server with: python run.py inside the backend folder

- Open your browser and go to: http://127.0.0.1:5000
-  to use the chat interface

---

## How It Works

- You ask a question in the chat

- The system searches FAISS for the most relevant guideline chunks

- It combines those chunks with your question

- The Gemini API generates a clear, human-like answer

---

## Customization

- Replace Gemini with another LLM by editing generator.py

- Add new guidelines by placing PDFs into data/raw_extracted/ and re-running the pipeline

- Adjust retrieval settings (like top_k) for accuracy tuning

---

***Disclaimer***

- This chatbot is a proof-of-concept project. It has not been validated by medical professionals.
- Do not rely on it for medical advice or clinical decision-making.

---

## Contributing

- Contributions are welcome. Fork this repository, open an issue, or submit a pull request with - - - improvements.

---

## License

- This project is released under the MIT License.

