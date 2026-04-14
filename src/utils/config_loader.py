import yaml
import os
from dotenv import load_dotenv

load_dotenv()

def load_config(config_path='config/config.yaml'):
    """Load configuration from YAML file."""
    with open(config_path, 'r') as f:
        config = yaml.safe_load(f)
    return config

def get_mt5_credentials():
    """Get MT5 credentials from environment."""
    login_str = os.getenv('MT5_LOGIN', '0')
    try:
        login = int(login_str)
    except ValueError:
        # If conversion fails (e.g., placeholder text), use 0 for paper mode
        login = 0
    
    return {
        'login': login,
        'password': os.getenv('MT5_PASSWORD', ''),
        'server': os.getenv('MT5_SERVER', '')
    }

def get_deriv_credentials():
    """Get Deriv credentials from environment."""
    return {
        'app_id': os.getenv('DERIV_APP_ID', ''),
        'api_token': os.getenv('DERIV_API_TOKEN', '')
    }
