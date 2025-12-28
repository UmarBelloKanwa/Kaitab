from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_google_genai.embeddings import GoogleGenerativeAIEmbeddings
from langchain_community.vectorstores.supabase import SupabaseVectorStore
from langchain_classic.chains.history_aware_retriever import create_history_aware_retriever
from langchain_classic.chains.combine_documents import create_stuff_documents_chain
from langchain_classic.chains.retrieval import create_retrieval_chain
from app.core.database import supabase
from langchain_core.output_parsers import StrOutputParser
from .llm import llm
from .constant import ModelName
import uuid

# Initialize text splitter and embedding function
text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200, length_function=len)

embedding_function = GoogleGenerativeAIEmbeddings(model=ModelName.EMBEDDING_004.value)

output_parser = StrOutputParser()

contextualize_q_system_prompt = (
    "Given a chat history and the latest user question "
    "which might reference context in the chat history, "
    "formulate a standalone question which can be understood "
    #"without the chat history. Do NOT answer the question, "
    #"just reformulate it if needed and otherwise return it as is."
)

contextualize_q_prompt = ChatPromptTemplate.from_messages([
    ("system", contextualize_q_system_prompt),
    MessagesPlaceholder("chat_history"),
    ("human", "{input}"),
])

qa_prompt = ChatPromptTemplate.from_messages([
    ("system", "You are a Safe Personalized AI Companion of {author_name}. Use the following context to answer the user's question."),
    ("system", "Context: {context}"),
    MessagesPlaceholder(variable_name="chat_history"),
    ("human", "{input}")
])

def get_rag_chain(author_id: uuid.UUID, author_name: str):
    
    # Create retriever filtered by user
    retriever = SupabaseVectorStore(
        client=supabase,
        embedding=embedding_function,
        table_name="article_chunks",
        query_name="text",
        embedding_name="embedding",
        filter={"author_public_id": author_id}  # key part
    ).as_retriever(search_kwargs={"k": 2})

    history_aware_retriever = create_history_aware_retriever(llm, retriever, contextualize_q_prompt)
    question_answer_chain = create_stuff_documents_chain(author_name, llm, qa_prompt)
    rag_chain = create_retrieval_chain(history_aware_retriever, question_answer_chain)    
    return rag_chain

def tiptap_to_chunks(tiptap_json: dict):

    # Step 1: Extract plain text from Tiptap JSON
    def extract_text(node):
        text_fragments = []

        def traverse(n):
            if n.get("type") == "text":
                text_fragments.append(n.get("text", ""))
            for child in n.get("content", []):
                traverse(child)

        traverse(node)
        return "\n".join(text_fragments)

    full_text = extract_text(tiptap_json)

    # Step 2: Split text into chunks
    chunks = text_splitter.split_text(full_text)

    # Step 3: Prepare chunk dictionaries
    article_chunks = []
    for i, chunk_text in enumerate(chunks):
        article_chunks.append({
            "chunk_index": i,
            "text": chunk_text,
            "embedding_model": ModelName.EMBEDDING_004.value,
            "metadata": {
                "source": "tiptap",
                "chunk_index": i
            }
        })

    return article_chunks