"""The same search, run by AWS. Amazon S3 Vectors does keyword search (BM25), vector search and rank fusion inside the service.

You built all three by hand in index.py, so nothing in this file is magic to you.
"""
from __future__ import annotations

from .config import Settings
from .documents import Chunk, version
from .index import Hit


class S3VectorsIndex:
    def __init__(self, arn: str, embedder, client, chunks: list[Chunk]) -> None:
        self.arn, self.embedder, self.client, self.chunks = arn, embedder, client, chunks
        self.version = version(chunks)

    @classmethod
    def open(cls, settings: Settings, embedder, client=None) -> S3VectorsIndex:
        if client is None:
            import boto3
            client = boto3.client("s3vectors", region_name=settings.region)
        chunks = [cls._chunk(v["key"], v["metadata"]) for v in cls._stored(client, settings.vector_index)]
        return cls(settings.vector_index, embedder, client, sorted(chunks, key=lambda c: c.id))

    @staticmethod
    def _stored(client, arn: str):
        token: dict = {}
        while True:
            page = client.list_vectors(indexArn=arn, returnMetadata=True, maxResults=500, **token)
            yield from page["vectors"]
            if not page.get("nextToken"):
                return
            token = {"nextToken": page["nextToken"]}

    @staticmethod
    def _chunk(key: str, m: dict) -> Chunk:
        return Chunk(key, m["doc"], m["title"], m["label"], m["heading"], m["clause"], tuple(m["audience"]), tuple(m["covers"]))

    def replace(self, chunks: list[Chunk]) -> tuple[int, int]:
        """Write the new clauses first, then delete those that are gone. At no moment is the index empty."""
        vectors = self.embedder.many([c.searchable for c in chunks])
        rows = [{"key": c.id, "data": {"float32": v}, "metadata": {
            "doc": c.doc, "title": c.title, "label": c.label, "heading": c.heading, "audience": list(c.audience),
            "covers": list(c.covers), "clause": c.text, "searchable": c.searchable}} for c, v in zip(chunks, vectors, strict=True)]
        for start in range(0, len(rows), 100):
            self.client.put_vectors(indexArn=self.arn, vectors=rows[start:start + 100])
        gone = [c.id for c in self.chunks if c.id not in {n.id for n in chunks}]
        for start in range(0, len(gone), 100):
            self.client.delete_vectors(indexArn=self.arn, keys=gone[start:start + 100])
        self.chunks, self.version = chunks, version(chunks)
        return len(rows), len(gone)

    def search(self, question: str, role: str, k: int = 4, mode: str = "hybrid") -> list[Hit]:
        query: dict = {}
        if mode in ("vector", "hybrid"):
            query["queryVector"] = {"float32": self.embedder.one(question)}
        if mode in ("keyword", "hybrid"):
            query["queryTexts"] = [{"metadataKey": "searchable", "text": question}]
        found = self.client.query_vectors(indexArn=self.arn, topK=k, filter={"audience": {"$eq": role}},  # role filter first, as before
                                          returnMetadata=True, returnDistance=True, returnScores=True, **query)
        hits = []
        for position, v in enumerate(found["vectors"], start=1):
            distance = v.get("scores", {}).get("vectorDistance", v.get("distance"))
            evidence = 1 - distance if distance is not None else 0.0  # found only by its keywords: no distance to report
            hits.append(Hit(self._chunk(v["key"], v["metadata"]), 1 / (60 + position), round(evidence, 3)))
        return hits
