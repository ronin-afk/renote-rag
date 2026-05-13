import os
from langchain_community.document_loaders import PyPDFLoader, TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_openai import OpenAIEmbeddings, ChatOpenAI
from langchain_community.vectorstores import Chroma
from langchain_classic.chains import create_retrieval_chain
from langchain_classic.chains.combine_documents import create_stuff_documents_chain
from langchain_core.prompts import ChatPromptTemplate
from dotenv import load_dotenv

load_dotenv()

# We store the ChromaDB database in a local folder
persist_directory = "./data/chroma"
embeddings = OpenAIEmbeddings(model="text-embedding-3-small")
vectorstore = Chroma(persist_directory=persist_directory, embedding_function=embeddings)

def process_and_store_document(file_path: str, filename: str, user_id: int):
    # 1. Load Document
    if filename.endswith(".pdf"):
        loader = PyPDFLoader(file_path)
    else:
        loader = TextLoader(file_path)
    
    docs = loader.load()

    # 2. Chunk Document
    # We break text into 1000 character pieces, with 200 characters of overlap to maintain context
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
    splits = text_splitter.split_documents(docs)

    # 3. Inject User Metadata
    # This is how we ensure users only search their own files
    for split in splits:
        split.metadata["user_id"] = user_id
        split.metadata["source"] = filename

    # 4. Embed and Store in Vector DB
    vectorstore.add_documents(documents=splits)

def query_documents(question: str, user_id: int):
    # 1. Setup LLM
    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)

    # 2. Define System Prompt
    system_prompt = (
        "You are an assistant for question-answering tasks. "
        "Use the following pieces of retrieved context to answer the question. "
        "If you don't know the answer or if the answer is not in the context, "
        "say 'I cannot find the answer to this in your uploaded documents.'\n\n"
        "Context: {context}"
    )
    prompt = ChatPromptTemplate.from_messages([
        ("system", system_prompt),
        ("human", "{input}"),
    ])

    # 3. Create Retriever Scoped to User ID
    # The filter ensures the search ONLY looks at vectors with the current user's ID
    retriever = vectorstore.as_retriever(
        search_kwargs={'filter': {'user_id': user_id}}
    )

    # 4. Execute Chain
    question_answer_chain = create_stuff_documents_chain(llm, prompt)
    rag_chain = create_retrieval_chain(retriever, question_answer_chain)
    
    response = rag_chain.invoke({"input": question})
    return response["answer"]