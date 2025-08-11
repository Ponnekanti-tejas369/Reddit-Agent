import os
from pinecone import Pinecone, ServerlessSpec
from src.utils.logging import get_logger
from openai import OpenAI

logger = get_logger(__name__)

class PineconeManager:
    def __init__(self):
        self.api_key = os.getenv('PINECONE_API_KEY')
        self.index_name = os.getenv('PINECONE_INDEX_NAME')
        self.index_host = os.getenv('PINECONE_INDEX_HOST')
        self.namespace = os.getenv('PINECONE_NAMESPACE', '__default__')
        self.pc = Pinecone(api_key=self.api_key)
        self.openai_api_key = os.getenv('OPENAI_API_KEY')
        
        # Get embedding model from config
        from src.utils.config import get_config_value
        self.embedding_model = get_config_value('storage.embedding_model', 'text-embedding-3-small')
        self.embedding_dimension = get_config_value('storage.embedding_dimension', 1536)
        
        self._ensure_index()
        self.index = self.pc.Index(host=self.index_host)

    def _ensure_index(self):
        # Use a supported model for integrated embedding, or BYOV for OpenAI
        indexes = self.pc.list_indexes()
        idx_info = next((idx for idx in indexes if idx['name'] == self.index_name), None)
        needs_recreate = False
        if idx_info:
            self.index_host = idx_info['host']
        else:
            logger.info(f"Index '{self.index_name}' not found. Creating BYOV index for OpenAI embeddings.")
            self.pc.create_index(
                name=self.index_name,
                dimension=self.embedding_dimension,  # From config
                metric="cosine",
                spec=ServerlessSpec(cloud="aws", region="us-east-1")
            )
            idx_info = next((idx for idx in self.pc.list_indexes() if idx['name'] == self.index_name), None)
            if idx_info:
                self.index_host = idx_info['host']
            logger.info(f"Index '{self.index_name}' created and ready.")

    def upsert_text_records(self, records):
        # Use OpenAI to embed text, then upsert vectors
        try:
            logger.info(f"Embedding and upserting {len(records)} records to Pinecone index '{self.index_name}' (namespace: {self.namespace})")
            client = OpenAI(api_key=self.openai_api_key)
            vectors = []
            for rec in records:
                text = rec["chunk_text"]
                # Get OpenAI embedding
                response = client.embeddings.create(
                    input=text,
                    model=self.embedding_model
                )
                embedding = response.data[0].embedding
                vectors.append({
                    "id": rec["id"],
                    "values": embedding,
                    "metadata": rec.get("metadata", {})
                })
            self.index.upsert(vectors=vectors, namespace=self.namespace)
            logger.info("Upsert successful.")
        except Exception as e:
            logger.error(f"Pinecone upsert_vectors failed: {e}")
            raise

    def upsert_vectors(self, vectors):
        try:
            logger.info(f"Upserting {len(vectors)} vectors to Pinecone index '{self.index_name}' (namespace: {self.namespace})")
            self.index.upsert(vectors=vectors, namespace=self.namespace)
            logger.info("Upsert successful.")
        except Exception as e:
            logger.error(f"Pinecone upsert failed: {e}")
            raise

    def query(self, vector, top_k=5, filter=None):
        try:
            logger.info(f"Querying Pinecone index '{self.index_name}'")
            result = self.index.query(vector=vector, top_k=top_k, filter=filter, include_metadata=True)
            logger.info("Query successful.")
            return result
        except Exception as e:
            logger.error(f"Pinecone query failed: {e}")
            raise

    def delete(self, ids):
        try:
            logger.info(f"Deleting vectors from Pinecone index '{self.index_name}' with IDs: {ids}")
            self.index.delete(ids=ids)
            logger.info("Delete successful.")
        except Exception as e:
            logger.error(f"Pinecone delete failed: {e}")
            raise
