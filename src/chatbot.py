import os

from langchain_openai import ChatOpenAI
from langchain.prompts import ChatPromptTemplate
from langchain.memory import ConversationBufferMemory
from langchain.chains import LLMChain

from langchain_community.vectorstores import FAISS
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.document_loaders import TextLoader

from langchain.text_splitter import RecursiveCharacterTextSplitter


class SupportChatbot:
    def __init__(self, knowledge_base_path):

        # Embeddings
        self.embeddings = HuggingFaceEmbeddings(
            model_name="sentence-transformers/all-MiniLM-L6-v2"
        )

        # Memory
        self.memory = ConversationBufferMemory(
            memory_key="chat_history",
            return_messages=True
        )

        # LLM
        self.llm = ChatOpenAI(
            model="gpt-4o-mini",
            temperature=0.7
        )

        # Load knowledge base
        self.vector_store = self._load_knowledge_base(knowledge_base_path)

        # Setup chain
        self.chain = self._setup_chain()

    def _load_knowledge_base(self, path):
        documents = []

        if not os.path.exists(path):
            raise ValueError(f"Knowledge base folder not found: {path}")

        for file in os.listdir(path):
            if file.endswith(".txt"):
                loader = TextLoader(os.path.join(path, file), encoding="utf-8")
                documents.extend(loader.load())

        if not documents:
            raise ValueError("No .txt files found in knowledge base")

        splitter = RecursiveCharacterTextSplitter(
            chunk_size=500,
            chunk_overlap=100
        )

        chunks = splitter.split_documents(documents)

        return FAISS.from_documents(chunks, self.embeddings)

    def _setup_chain(self):
        template = """You are a helpful customer support assistant.

Context:
{context}

Chat history:
{chat_history}

User: {question}
Assistant:"""

        prompt = ChatPromptTemplate.from_template(template)

        return LLMChain(
            llm=self.llm,
            prompt=prompt,
            memory=self.memory
        )

    def respond(self, question):
        docs = self.vector_store.similarity_search(question, k=3)
        context = "\n".join([doc.page_content for doc in docs])

        try:
            response = self.chain.run(
                question=question,
                context=context
            )
            return response

        except Exception:
            return "⚠️ OpenAI API quota exceeded. Please check your billing or use a free model."
