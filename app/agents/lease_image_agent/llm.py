from langchain_groq import ChatGroq

def extract_from_image_llm(base64_image: str) -> str:
    prompt = """
You are a Lease Agreement Extraction AI.

Extract ONLY the following fields and return STRICT JSON:
TenantName, LeaseID, PropertyName, StartDate, EndDate, Rent, Status

No explanations. No markdown. JSON only.
"""

    llm = ChatGroq(
        model="meta-llama/llama-4-scout-17b-16e-instruct",
        temperature=0.0
    )

    messages = [
        {
            "role": "user",
            "content": [
                {"type": "text", "text": prompt},
                {
                    "type": "image_url",
                    "image_url": {"url": f"data:image/png;base64,{base64_image}"}
                }
            ]
        }
    ]

    response = llm.invoke(messages)
    return response.content
