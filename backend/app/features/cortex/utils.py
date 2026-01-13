from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
# from langchain_community.vectorstores.supabase import SupabaseVectorStore
# from langchain_classic.chains.history_aware_retriever import create_history_aware_retriever
# from langchain_classic.chains.combine_documents import create_stuff_documents_chain
# from langchain_classic.chains.retrieval import create_retrieval_chain
from langchain_core.documents import Document
from langchain_core.output_parsers import StrOutputParser
from .llm import llm, embedding_function
from .constant import ModelName
from supabase import create_client
from app.core.config import SUPABASE_URL, SUPABASE_SERVICE_ROLE
import uuid

supabase = create_client(SUPABASE_URL, SUPABASE_SERVICE_ROLE) 

# Initialize text splitter and embedding function
text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200, length_function=len)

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

def similarity_search(
    embedding: list[float],
    author_id: str,
    k: int = 2,
):
    res = supabase.rpc(
        "articlechunk",
        {
            "query_embedding": embedding,
            "match_count": k,
            "author_public_id": author_id,
        },
    ).execute()

    return [
        Document(
            page_content=row["text"],
            metadata={"score": row.get("similarity")}
        )
        for row in res.data
    ]

def contextualize_question(
    chat_history: list,
    user_input: str,
) -> str:
    chain = contextualize_q_prompt | llm | output_parser

    return chain.invoke({
        "chat_history": chat_history,
        "input": user_input,
    })
def get_answer_chain():
    return qa_prompt | llm | output_parser

def get_rag_chain(
    *,
    author_id: uuid.UUID,
    author_name: str,
    chat_history: list,
    user_input: str,
) -> str:

    # 1. Rewrite question using history
    standalone_question = contextualize_question(
        chat_history=chat_history,
        user_input=user_input,
    )

    # 2. Embed rewritten question
    embedding = embedding_function.embed_query(standalone_question)

    # 3. Retrieve relevant documents
    documents = similarity_search(
        embedding=embedding,
        author_id=str(author_id),
        k=2,
    )

    # 4. Prepare context
    context = "\n\n".join(doc.page_content for doc in documents)

    # 5. Generate answer
    answer_chain = get_answer_chain()

    return answer_chain.invoke({
        "author_name": author_name,
        "context": context,
        "chat_history": chat_history,
        "input": user_input,
    })


# def get_rag_chain(author_id: uuid.UUID, author_name: str):
    
#     # Create retriever filtered by user
#     # retriever = SupabaseVectorStore(
#     #     client=supabase,
#     #     embedding=embedding_function,
#     #     table_name="article_chunks",
#     #     query_name="text",
#     #     # filter={"author_public_id": author_id}  # key part
#     # )

  

#     history_aware_retriever = create_history_aware_retriever(llm, retriever, contextualize_q_prompt)
#     question_answer_chain = create_stuff_documents_chain(author_name, llm, qa_prompt)
#     rag_chain = create_retrieval_chain(history_aware_retriever, question_answer_chain)    
#     return rag_chain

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

    # Step 3: Filter out empty chunks
    valid_chunks = [chunk for chunk in chunks if chunk.strip()]
    
    # Step 4: Generate embeddings in batch
    embeddings = embedding_function.embed_documents(valid_chunks)

    # Step 5: Prepare chunk dictionaries with embeddings
    article_chunks = []
    for i, (chunk_text, embedding) in enumerate(zip(valid_chunks, embeddings)):
        article_chunks.append({
            "chunk_index": i,
            "text": chunk_text,
            "embedding": embedding,  # <- embedding included here
            "embedding_model": ModelName.EMBEDDING_004.value,
            "metadata": {
                "source": "tiptap",
                "chunk_index": i
            }
        })

    return article_chunks
