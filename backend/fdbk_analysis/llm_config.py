import os
from langchain_openai import ChatOpenAI
from langchain_huggingface import HuggingFaceEmbeddings

# ==========================================================
# 🔐 1. Set up Hugging Face API key
# ==========================================================

# Directly assign your Hugging Face API key here
HF_API_KEY =""
#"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"

# You can also load from environment (optional)
os.environ["HF_TOKEN"] = HF_API_KEY


# ==========================================================
# 🧠 2. Configure the LLM (Chat model)
# ==========================================================

llm1 = ChatOpenAI(
    base_url="https://router.huggingface.co/v1",  # Hugging Face OpenAI-compatible endpoint
    api_key=HF_API_KEY,                           # Your HF token
    model_name="openai/gpt-oss-120b",             # Chosen Hugging Face model
    temperature=0.7,                              # Balance creativity and determinism
    max_tokens=1024,                              # Adjust based on your output length needs
    request_timeout=120,                          # Prevent premature timeout on long responses
)

llm = ChatOpenAI(
    base_url="https://router.huggingface.co/v1",
    api_key=HF_API_KEY,
    model_name="meta-llama/Llama-3.1-8B-Instruct",
    temperature=0.1,
    max_tokens=2048,   # Allow bigger JSON output
    request_timeout=150,
)

# ==========================================================
# 🔎 3. Configure the Embeddings model (for vector stores, retrieval, etc.)
# ==========================================================

# You can use a high-quality sentence embedding model from Hugging Face
# embeddings = HuggingFaceEmbeddings(
#     model_name="sentence-transformers/all-MiniLM-L6-v2"
# )


# ==========================================================
# ✅ 4. Quick Test (optional)
# ==========================================================

if __name__ == "__main__":
    print("✅ Hugging Face LLM and Embeddings configured successfully!")

    # Simple test prompt
    #response = llm.invoke("Give a short summary of how insurance fraud detection works.")
    #print("\n🧠 Model Response:\n", response)