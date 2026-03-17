import requests

OPENAI_KEY = "your-openai-key-here"
SUPABASE_URL = "https://wrdbbqvjrcqphjkmpift.supabase.co"
SUPABASE_KEY = "your-supabase-key-here"

print("Fetching providers...")
response = requests.get(
    f"{SUPABASE_URL}/rest/v1/providers?select=id,description",
    headers={
        "apikey": SUPABASE_KEY,
        "Authorization": f"Bearer {SUPABASE_KEY}"
    }
)
providers = response.json()
print(f"Found {len(providers)} providers\n")

for provider in providers:
    pid = provider["id"]
    desc = provider["description"]

    if not desc:
        print(f"  Skipping provider {pid} — no description")
        continue

    embed_response = requests.post(
        "https://api.openai.com/v1/embeddings",
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {OPENAI_KEY}"
        },
        json={
            "input": desc,
            "model": "text-embedding-3-small"
        }
    )

    embedding = embed_response.json()["data"][0]["embedding"]

    embedding_str = "[" + ",".join(str(x) for x in embedding) + "]"

    update_response = requests.post(
        f"{SUPABASE_URL}/rest/v1/rpc/update_provider_embedding",
        headers={
            "apikey": SUPABASE_KEY,
            "Authorization": f"Bearer {SUPABASE_KEY}",
            "Content-Type": "application/json"
        },
        json={
            "provider_id": pid,
            "embedding_text": embedding_str
        }
    )

    print(f"  Provider {pid}: status {update_response.status_code} — response: {update_response.text}")

print("\nDone!")
