import os
from dotenv import load_dotenv

# Load .env first (non-sensitive defaults)
load_dotenv()
# Load .env.secrets second (sensitive values override defaults)
load_dotenv('.env.secrets')


class AppConfig:
    def __init__(self):
        # Azure Search Services
        self.azure_search_endpoint = self._get_required_env('AZURE_SEARCH_ENDPOINT')
        self.azure_search_api_key = self._get_required_env('AZURE_SEARCH_API_KEY')
        self.azure_search_index_name = self._get_required_env('AZURE_SEARCH_INDEX_NAME')
        
        # Azure Blob Storage - Environment-aware container naming
        self.azure_storage_connection_string = self._get_required_env('AZURE_STORAGE_CONNECTION_STRING')
        base_files_container = self._get_required_env('BLOB_CONTAINER_FILES')
        environment = self._get_env('ENVIRONMENT', 'production')
        
        # Use environment-specific container for files when ENVIRONMENT=develop
        if environment == 'develop':
            self.blob_container_files = f"{base_files_container}-develop"
        else:
            self.blob_container_files = base_files_container
        
        # Azure Cosmos DB (keeping cosmos naming as it's not in the conventions)
        self.cosmos_endpoint = self._get_required_env('COSMOS_ENDPOINT')
        self.cosmos_key = self._get_required_env('COSMOS_KEY') 
        self.cosmos_database_name = self._get_required_env('COSMOS_DATABASE_NAME')
        
        # Azure OpenAI Configuration
        self.azure_openai_endpoint = self._get_required_env('AZURE_OPENAI_ENDPOINT')
        self.azure_openai_api_key = self._get_required_env('AZURE_OPENAI_API_KEY')
        self.azure_openai_deployment_name = self._get_required_env('AZURE_OPENAI_DEPLOYMENT_NAME')
        self.azure_openai_api_version = self._get_required_env('AZURE_OPENAI_API_VERSION')
        
        # MCP Server Configuration - NO DEFAULTS for service endpoints
        self.mcp_server_url = self._get_required_env('MCP_SERVER_URL')
        
        # Application Settings
        self.max_file_size_mb = int(self._get_env('MAX_FILE_SIZE_MB', '50'))
        self.allowed_file_types = self._get_env('ALLOWED_FILE_TYPES', 'pdf,docx,pptx,msg').split(',')
        self.max_chat_history_length = int(self._get_env('MAX_CHAT_HISTORY_LENGTH', '20'))
        
        # Search Configuration
        self.search_max_results = int(self._get_env('SEARCH_MAX_RESULTS', '10'))
        self.search_min_score_threshold = float(self._get_env('SEARCH_MIN_SCORE_THRESHOLD', '2.0'))
        
        # Report Generation - Separate containers for reports and templates
        self.blob_container_reports = self._get_required_env('BLOB_CONTAINER_REPORTS')
        self.blob_container_templates = self._get_required_env('BLOB_CONTAINER_TEMPLATES')
        
        # Development Settings
        self.debug_mode = self._get_env('DEBUG', 'false').lower() == 'true'
        self.log_level = self._get_env('LOG_LEVEL', 'INFO')
    
    def _get_env(self, key: str, default: str = None) -> str:
        """Get environment variable with optional default"""
        return os.getenv(key, default)
    
    def _get_required_env(self, key: str) -> str:
        """Get required environment variable, raise error if missing"""
        value = os.getenv(key)
        if not value:
            raise ValueError(f"Required environment variable {key} is not set")
        return value

# Global configuration instance
config = AppConfig()
