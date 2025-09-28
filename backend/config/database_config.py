"""
Database configuration module for PostgreSQL integration
"""
import os
import json
import logging
from typing import Dict, Any, Optional
from dataclasses import dataclass

logger = logging.getLogger(__name__)

@dataclass
class DatabaseConfig:
    """Database configuration class"""
    type: str
    host: str
    port: int
    database: str
    user: str
    password: str
    ssl_mode: str = "prefer"
    min_connections: int = 5
    max_connections: int = 20
    connection_timeout: int = 30

class DatabaseConfigManager:
    """Manages database configuration"""
    
    def __init__(self, config_file: str = "db_config.json"):
        self.config_file = config_file
        self._config = None
        self.load_config()
    
    def load_config(self) -> DatabaseConfig:
        """Load database configuration from file"""
        try:
            config_path = os.path.join(os.path.dirname(__file__), '..', self.config_file)
            
            with open(config_path, 'r') as f:
                config_data = json.load(f)
            
            # Override with environment variables if available
            config_data.update({
                'host': os.getenv('DB_HOST', config_data.get('host')),
                'port': int(os.getenv('DB_PORT', config_data.get('port', 5432))),
                'database': os.getenv('DB_NAME', config_data.get('database')),
                'user': os.getenv('DB_USER', config_data.get('user')),
                'password': os.getenv('DB_PASSWORD', config_data.get('password')),
                'ssl_mode': os.getenv('DB_SSL_MODE', config_data.get('ssl_mode', 'prefer'))
            })
            
            # Extract connection pool settings
            pool_config = config_data.get('connection_pool', {})
            
            self._config = DatabaseConfig(
                type=config_data['type'],
                host=config_data['host'],
                port=config_data['port'],
                database=config_data['database'],
                user=config_data['user'],
                password=config_data['password'],
                ssl_mode=config_data['ssl_mode'],
                min_connections=pool_config.get('min_connections', 5),
                max_connections=pool_config.get('max_connections', 20),
                connection_timeout=pool_config.get('connection_timeout', 30)
            )
            
            logger.info(f"Database configuration loaded: {self._config.type} at {self._config.host}:{self._config.port}")
            return self._config
            
        except FileNotFoundError:
            logger.error(f"Database configuration file {self.config_file} not found")
            raise
        except json.JSONDecodeError as e:
            logger.error(f"Invalid JSON in configuration file: {e}")
            raise
        except Exception as e:
            logger.error(f"Error loading database configuration: {e}")
            raise
    
    @property
    def config(self) -> DatabaseConfig:
        """Get current database configuration"""
        if self._config is None:
            self.load_config()
        return self._config
    
    def get_connection_string(self) -> str:
        """Get PostgreSQL connection string"""
        config = self.config
        if config.password:
            return (
                f"postgresql://{config.user}:{config.password}@"
                f"{config.host}:{config.port}/{config.database}"
                f"?sslmode={config.ssl_mode}"
            )
        else:
            return (
                f"postgresql://{config.user}@"
                f"{config.host}:{config.port}/{config.database}"
                f"?sslmode={config.ssl_mode}"
            )
    
    def get_connection_params(self) -> Dict[str, Any]:
        """Get connection parameters as dictionary"""
        config = self.config
        params = {
            'host': config.host,
            'port': config.port,
            'database': config.database,
            'user': config.user,
            'sslmode': config.ssl_mode,
            'connect_timeout': config.connection_timeout
        }
        if config.password:
            params['password'] = config.password
        return params

# Global configuration manager instance
db_config_manager = DatabaseConfigManager()

def get_db_config() -> DatabaseConfig:
    """Get database configuration"""
    return db_config_manager.config

def get_connection_string() -> str:
    """Get database connection string"""
    return db_config_manager.get_connection_string()

def get_connection_params() -> Dict[str, Any]:
    """Get database connection parameters"""
    return db_config_manager.get_connection_params()