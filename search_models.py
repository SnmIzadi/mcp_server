from dataclasses import dataclass
from typing import List, Dict, Any, Optional


@dataclass
class ProcessedChunk:
    content: str
    title: str
    chunk_id: str
    score: float
    url: Optional[str] = None
    filepath: Optional[str] = None
    
    def to_dict(self) -> Dict:
        return {
            "content": self.content,
            "title": self.title,
            "chunk_id": self.chunk_id,
            "score": self.score,
            "url": self.url,
            "filepath": self.filepath
        }


@dataclass
class SearchResults:
    chunks: List[ProcessedChunk]
    total_found: int
    query: str
    
    def to_dict(self) -> Dict:
        return {
            "chunks": [chunk.to_dict() for chunk in self.chunks],
            "total_found": self.total_found,
            "query": self.query
        }


@dataclass
class MCPQueryResponse:
    results: List[Dict[str, Any]]
    search_metadata: Dict[str, Any]
    
    @classmethod
    def from_search_results(cls, search_results: SearchResults) -> 'MCPQueryResponse':
        return cls(
            results=[chunk.to_dict() for chunk in search_results.chunks],
            search_metadata={
                "query": search_results.query,
                "total_found": search_results.total_found
            }
        )
    
    def to_dict(self) -> Dict:
        return {
            "results": self.results,
            "search_metadata": self.search_metadata
        }
