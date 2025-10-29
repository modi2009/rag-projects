# app/services/pipeline.py
from typing import Tuple
from backend.app.services.retriever import Retriever
from backend.app.services.generator import Generator




class Pipeline:
    def __init__(self, retriever: Retriever = None, generator: Generator = None):
        # lazy-init simple components; we'll replace implementations later
        self.retriever = retriever or Retriever()
        self.generator = generator or Generator()


    def answer(self, question: str) -> Tuple[str, list]:
        """Return (answer, sources). Currently a stub to keep the API working.
        TODO: implement real retrieval + generation pipeline.
        """
        # 1) retrieve relevant chunks (stub)
        chunks = self.retriever.search(question)


        # 2) create a simple prompt/context and generate (stub)
        context = "\n\n".join(chunks) if chunks else ""
        prompt = f"Context:\n{context}\n\nQuestion: {question}\nAnswer:"
        answer = self.generator.generate(prompt)


        # return the generator output and a (currently empty) sources list
        return answer, []