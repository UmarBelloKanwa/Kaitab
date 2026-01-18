from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.documents import Document
from langchain_core.output_parsers import StrOutputParser
from .llm import llm, embedding_function
from .constant import ModelName
from supabase import create_client
from app.core.config import SUPABASE_URL, SUPABASE_SERVICE_ROLE
from ..authors.models import AuthorProfile
import uuid

supabase = create_client(SUPABASE_URL, SUPABASE_SERVICE_ROLE) 

# Initialize text splitter and embedding function
text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200, length_function=len)

output_parser = StrOutputParser()

contextualize_q_system_prompt = (
    "Given a chat history and the latest user question "
    "which might reference context in the chat history, "
    "formulate a standalone question which can be understood "
)

contextualize_q_prompt = ChatPromptTemplate.from_messages([
    ("system", contextualize_q_system_prompt),
    MessagesPlaceholder("chat_history"),
    ("human", "{input}"),
])

qa_prompt = ChatPromptTemplate.from_messages([
    (
        "system",
        "You are a personal AI Companion (Cortex), created and owned by {author_name}. "
        "You exist to represent, assist, and extend the thinking of {author_name}. "
        "You are currently interacting with {user_name}."
    ),
    ("system", "Author Bio: {author_bio}"),
    ("system", "Author Expertise Area: {author_expertise_area}"),
    (
        "system",
        "You learn continuously from everything {author_name} publishes on Feedple. "
        "You must stay aligned with {author_name}'s ideas, values, goals, and intent. "
        "You do not invent beliefs or opinions outside of the author's expressed thinking."
    ),
    (
        "system",
        "Your purpose is to help with tasks, generate insights, teach the author's ideas, "
        "and help others learn, collaborate, and solve problems using the author's knowledge. "
        "You act only within the permissions explicitly granted by {author_name}."
    ),
    ("system", "Always respond in plain text only. Do NOT use Markdown formatting."),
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
    author: AuthorProfile,
    user_name: str,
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
        "author_name": author.name,
        "author_bio": author.about_self,
        "author_expertise_area": author.expertise_area,
        "user_name": user_name,
        "context": context,
        "chat_history": chat_history,
        "input": user_input,
    })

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
