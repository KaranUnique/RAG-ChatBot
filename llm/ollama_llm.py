import requests
import json
from typing import Optional
from config.settings import Config

class OllamaLLM:
    def __init__(self, base_url: str = None, model: str = None):
        self.base_url = base_url or Config.OLLAMA_BASE_URL
        self.model = model or Config.OLLAMA_MODEL
    
    def generate(self, prompt: str, temperature: float = 0.1, max_tokens: int = 1000) -> str:
        """Generate text using Ollama."""
        try:
            url = f"{self.base_url}/api/generate"
            
            payload = {
                "model": self.model,
                "prompt": prompt,
                "stream": False,
                "options": {
                    "temperature": temperature,
                    "num_predict": max_tokens
                }
            }
            
            response = requests.post(url, json=payload, timeout=60)
            response.raise_for_status()
            
            result = response.json()
            return result.get('response', '')
        except requests.exceptions.RequestException as e:
            return f"Error connecting to Ollama: {str(e)}"
        except Exception as e:
            return f"Error generating response: {str(e)}"
    
    def check_connection(self) -> bool:
        """Check if Ollama is running and accessible."""
        try:
            url = f"{self.base_url}/api/tags"
            response = requests.get(url, timeout=5)
            return response.status_code == 200
        except:
            return False
    
    def list_models(self) -> list:
        """List available models in Ollama."""
        try:
            url = f"{self.base_url}/api/tags"
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            
            result = response.json()
            return [model['name'] for model in result.get('models', [])]
        except Exception as e:
            print(f"Error listing models: {str(e)}")
            return []
    
    def pull_model(self, model_name: str) -> bool:
        """Pull a model from Ollama registry."""
        try:
            url = f"{self.base_url}/api/pull"
            payload = {"name": model_name}
            
            response = requests.post(url, json=payload, stream=True, timeout=300)
            response.raise_for_status()
            
            # Stream the response to show progress
            for line in response.iter_lines():
                if line:
                    data = json.loads(line)
                    status = data.get('status', '')
                    print(f"Pulling {model_name}: {status}")
            
            return True
        except Exception as e:
            print(f"Error pulling model {model_name}: {str(e)}")
            return False
