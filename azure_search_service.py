import logging
from typing import List
from azure.search.documents import SearchClient
from azure.core.credentials import AzureKeyCredential
from azure.core.exceptions import AzureError

from search_models import ProcessedChunk, SearchResults
from app_config import config

logger = logging.getLogger(__name__)


class AzureSearchService:
    def __init__(self):
        self.search_endpoint = config.azure_search_endpoint
        self.search_api_key = config.azure_search_api_key
        self.index_name = config.azure_search_index_name
        self.max_chunks_for_llm = 5
        self.initial_search_chunk_count = 30
        self.min_score_threshold = config.search_min_score_threshold
    
    def _create_search_client(self) -> SearchClient:
        """Create Azure Search client with authentication"""
        credential = AzureKeyCredential(self.search_api_key)
        return SearchClient(
            endpoint=self.search_endpoint,
            index_name=self.index_name,
            credential=credential
        )
    
    def search_emails(self, query: str, max_results: int = None) -> SearchResults:
        """Search indexed email content (MSG files) for information relevant to the query"""
        if max_results is None:
            max_results = self.max_chunks_for_llm
        
        try:
            search_client = self._create_search_client()
            
            # Perform semantic search with email filter
            search_results = search_client.search(
                search_text=query,
                query_type="semantic",
                query_language="en-US",
                semantic_configuration_name="default",
                filter="file_type eq 'emails'",
                top=min(max_results, self.initial_search_chunk_count),
                include_total_count=True
            )
            
            chunks = self._process_search_results(search_results, query)
            
            # Filter by score threshold and limit results
            filtered_chunks = [
                chunk for chunk in chunks 
                if chunk.score >= self.min_score_threshold
            ][:max_results]
            
            return SearchResults(
                chunks=filtered_chunks,
                total_found=len(filtered_chunks),
                query=query
            )
            
        except AzureError as e:
            logger.error(f"Azure Search error for emails: {e}")
            raise
        except Exception as e:
            logger.error(f"Unexpected error searching emails: {e}")
            raise
    
    def search_documents(self, query: str, max_results: int = None) -> SearchResults:
        """Search indexed documents (PDF and DOCX files) for information relevant to the query"""
        if max_results is None:
            max_results = self.max_chunks_for_llm
        
        try:
            search_client = self._create_search_client()
            
            # Perform semantic search with document filter
            search_results = search_client.search(
                search_text=query,
                query_type="semantic",
                query_language="en-US",
                semantic_configuration_name="default",
                filter="file_type eq 'documents'",
                top=min(max_results, self.initial_search_chunk_count),
                include_total_count=True
            )
            
            chunks = self._process_search_results(search_results, query)
            
            # Filter by score threshold and limit results
            filtered_chunks = [
                chunk for chunk in chunks 
                if chunk.score >= self.min_score_threshold
            ][:max_results]
            
            return SearchResults(
                chunks=filtered_chunks,
                total_found=len(filtered_chunks),
                query=query
            )
            
        except AzureError as e:
            logger.error(f"Azure Search error for documents: {e}")
            raise
        except Exception as e:
            logger.error(f"Unexpected error searching documents: {e}")
            raise
    
    def search_presentations(self, query: str, max_results: int = None) -> SearchResults:
        """Search indexed presentations (PPTX files) for information relevant to the query"""
        if max_results is None:
            max_results = self.max_chunks_for_llm
        
        try:
            search_client = self._create_search_client()
            
            # Perform semantic search with presentation filter
            search_results = search_client.search(
                search_text=query,
                query_type="semantic",
                query_language="en-US",
                semantic_configuration_name="default",
                filter="file_type eq 'presentations'",
                top=min(max_results, self.initial_search_chunk_count),
                include_total_count=True
            )
            
            chunks = self._process_search_results(search_results, query)
            
            # Filter by score threshold and limit results
            filtered_chunks = [
                chunk for chunk in chunks 
                if chunk.score >= self.min_score_threshold
            ][:max_results]
            
            return SearchResults(
                chunks=filtered_chunks,
                total_found=len(filtered_chunks),
                query=query
            )
            
        except AzureError as e:
            logger.error(f"Azure Search error for presentations: {e}")
            raise
        except Exception as e:
            logger.error(f"Unexpected error searching presentations: {e}")
            raise
    
    def search_all_content(self, query: str, max_results: int = None) -> SearchResults:
        """Search all indexed content (documents, presentations, emails) for information relevant to the query"""
        if max_results is None:
            max_results = self.max_chunks_for_llm
        
        try:
            search_client = self._create_search_client()
            
            # Perform semantic search without type filtering
            search_results = search_client.search(
                search_text=query,
                query_type="semantic",
                query_language="en-US",
                semantic_configuration_name="default",
                top=min(max_results, self.initial_search_chunk_count),
                include_total_count=True
            )
            
            chunks = self._process_search_results(search_results, query)
            
            # Filter by score threshold and limit results
            filtered_chunks = [
                chunk for chunk in chunks 
                if chunk.score >= self.min_score_threshold
            ][:max_results]
            
            return SearchResults(
                chunks=filtered_chunks,
                total_found=len(filtered_chunks),
                query=query
            )
            
        except AzureError as e:
            logger.error(f"Azure Search error for all content: {e}")
            raise
        except Exception as e:
            logger.error(f"Unexpected error searching all content: {e}")
            raise
    
    def _process_search_results(self, search_results) -> List[ProcessedChunk]:
        """Process Azure Search results into ProcessedChunk objects"""
        chunks = []
        
        for result in search_results:
            # Use reranker score if available, otherwise use search score
            score = getattr(result, '@search.reranker_score', getattr(result, '@search.score', 0.0))
            
            chunk = ProcessedChunk(
                content=result.get('content', ''),
                title=result.get('title', result.get('metadata_storage_name', 'Unknown Document')),
                chunk_id=result.get('chunk_id', result.get('@search.id', '')),
                score=float(score),
                url=result.get('metadata_storage_path', ''),
                filepath=result.get('metadata_storage_name', '')
            )
            chunks.append(chunk)
        
        # Sort by score descending
        chunks.sort(key=lambda x: x.score, reverse=True)
        
        return chunks
