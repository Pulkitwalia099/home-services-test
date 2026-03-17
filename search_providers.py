import requests

OPENAI_KEY = "your-openai-key-here"
ANTHROPIC_KEY = "your-anthropic-key-here"
SUPABASE_URL = "https://wrdbbqvjrcqphjkmpift.supabase.co"
SUPABASE_KEY = "your-supabase-key-here"

query = "Water is pooling under my water heater and I smell gas"

# Step 1: Embed the query
print(f"User query: {query}\n")
embed_response = requests.post(
    "https://api.openai.com/v1/embeddings",
    headers={
        "Content-Type": "application/json",
        "Authorization": f"Bearer {OPENAI_KEY}"
    },
    json={"input": query, "model": "text-embedding-3-small"}
)
query_embedding = embed_response.json()["data"][0]["embedding"]

# Step 2: Hybrid search — filter by trade and zip, then semantic match
search_response = requests.post(
    f"{SUPABASE_URL}/rest/v1/rpc/match_providers_hybrid",
    headers={
        "apikey": SUPABASE_KEY,
        "Authorization": f"Bearer {SUPABASE_KEY}",
        "Content-Type": "application/json"
    },
    json={
        "query_embedding": query_embedding,
        "filter_trade": None,
        "filter_zip": None,
        "match_count": 3
    }
)
results = search_response.json()

# Step 3: Build context from retrieved providers
provider_context = ""
for r in results:
    provider_context += f"- {r['name']} ({r['trade']}, {r['zip_code']}): {r['description']}\n"

print("Retrieved providers:")
print(provider_context)

# Step 4: Send to Claude with retrieved context (Augment + Generate)
claude_response = requests.post(
    "https://api.anthropic.com/v1/messages",
    headers={
        "Content-Type": "application/json",
        "x-api-key": ANTHROPIC_KEY,
        "anthropic-version": "2023-06-01"
    },
    json={
        "model": "claude-sonnet-4-20250514",
        "max_tokens": 500,
        "system": """You are a home services assistant. A homeowner has described their problem. 
Based ONLY on the provider profiles retrieved from our database, recommend the best match. 
Explain why this provider fits the problem. If no provider is a good match, say so honestly. 
Never invent provider details — only use what is provided below.""",
        "messages": [
            {
                "role": "user",
                "content": f"Homeowner's problem: {query}\n\nAvailable providers:\n{provider_context}\n\nWho is the best match and why?"
            }
        ]
    }
)

answer = claude_response.json()["content"][0]["text"]
print("Recommendation:\n")
print(answer)
