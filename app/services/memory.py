import json, time, hashlib
from functools import lru_cache
from app.config import settings

DIM=1024

@lru_cache
def client():
    from pinecone import Pinecone


    if not settings.pinecone_api_key:
        raise RuntimeError("PINECONE_API_MISSING")
    return Pinecone(api_key=settings.pinecone_api_key)

def ensure_index():
    from pinecone import ServerlessSpec 

    pc = client()
    if settings.pinecone_index not in pc.list_indexes().name():
        pc.create_index(
                name=settings.pinecone_index,
                dimension=DIM,
                metric="cosine",
                spec=ServerlessSpec(cloud=settings.pinecone_cloud,region=settings.pinecone_region)
        )

    for _ in range(60):
        info =pc.describe_index(settings.pinecone_index)
        if info.dimension != DIM:
            raise RuntimeError(f"pinecone index has dimension{info.dimension}:expected{DIM}")
        if info.status.get('ready'):
            return pc.Index(settings.pinecone_index)
        time.sleep(2)
    raise RuntimeError("pinecone index not ready within 120 seconds")


@lru_cache(maxsize=1)

def index():
    return ensure_index()

def embedding(text):
    from app.services.aws_client import bedrock_runtime_client
    body=json.dump({
        "inputText":text,
        "dimension":DIM,
        "normalize":True,})
    r=bedrock_runtime_client().invoke_model(
                            modelID=settings.bedrock_embed_model,
                            body=body,
                            contentType='application/json',
                            accept="application/json")
    vector=json.loads(r['body'].read())['embedding']

    if len(vector)!=DIM:
        raise RuntimeError("embedding dimension mismatched")
    return vector

def seed_policies(docs):
    idx = index()
    for doc in docs:
        content = f"{doc['title']}\n{doc['body']}"
        idx.upsert(vectors=[{'id': str(doc['id']), 'values': embedding(content),
                             'metadata': {'text': content, 'title': doc['title']}}], namespace='company-policy')
    return {'indexed': len(docs), 'namespace': 'company-policy'}