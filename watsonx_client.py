"""
IBM watsonx.ai client for medical triage system.
"""

import os
import json
from typing import Dict, Any
from dotenv import load_dotenv
from ibm_watsonx_ai import APIClient
from ibm_watsonx_ai import Credentials
from ibm_watsonx_ai.foundation_models import ModelInference

# Load environment variables
load_dotenv()


class WatsonxClient:
    """Client for interacting with IBM watsonx.ai"""
    
    def __init__(self):
        """Initialize the watsonx client with credentials from environment."""
        self.api_key = os.getenv("WATSONX_API_KEY")
        self.project_id = os.getenv("WATSONX_PROJECT_ID")
        self.url = os.getenv("WATSONX_URL", "https://us-south.ml.cloud.ibm.com")
        
        if not self.api_key or not self.project_id:
            raise ValueError("WATSONX_API_KEY and WATSONX_PROJECT_ID must be set in .env file")
        
        # Initialize credentials
        self.credentials = Credentials(
            url=self.url,
            api_key=self.api_key
        )
        
        # Initialize API client
        self.client = APIClient(self.credentials)
        
        # Model parameters - Using Llama 3.3 70B (supported in your environment)
        self.model_id = "meta-llama/llama-3-3-70b-instruct"
        self.parameters = {
            "decoding_method": "greedy",
            "max_new_tokens": 1500,
            "temperature": 0.3,
            "top_p": 0.9,
            "repetition_penalty": 1.1
        }
    
    def analyze_symptoms(self, prompt: str, system_prompt: str | None = None) -> Dict[str, Any]:
        """
        Send symptom analysis prompt to watsonx and return parsed JSON response.
        
        Args:
            prompt: The user prompt with patient information
            system_prompt: Optional system prompt for the model
        
        Returns:
            Dictionary containing the parsed JSON response
        
        Raises:
            ValueError: If response cannot be parsed as JSON
            Exception: If API call fails
        """
        try:
            # Initialize model
            model = ModelInference(
                model_id=self.model_id,
                params=self.parameters,
                credentials=self.credentials,
                project_id=self.project_id
            )
            
            # Prepare the full prompt
            if system_prompt:
                full_prompt = f"{system_prompt}\n\n{prompt}"
            else:
                full_prompt = prompt
            
            # Generate response
            response = model.generate_text(prompt=full_prompt)
            
            # Parse JSON from response
            parsed_response = self._parse_json_response(response)
            
            return parsed_response
            
        except Exception as e:
            # Log the technical error but show user-friendly message
            print(f"[ERROR] watsonx API call failed: {str(e)}")
            raise Exception("We're experiencing technical difficulties. Please try again in a moment.")
    
    def _parse_json_response(self, response: str) -> Dict[str, Any]:
        """
        Parse JSON from the model response, handling various formats.
        
        Args:
            response: Raw response string from the model
        
        Returns:
            Parsed JSON as dictionary
        
        Raises:
            ValueError: If JSON cannot be parsed
        """
        try:
            # Try to parse the entire response as JSON
            return json.loads(response)
        except json.JSONDecodeError:
            # Try to extract JSON from markdown code blocks
            if "```json" in response:
                json_start = response.find("```json") + 7
                json_end = response.find("```", json_start)
                json_str = response[json_start:json_end].strip()
                return json.loads(json_str)
            elif "```" in response:
                json_start = response.find("```") + 3
                json_end = response.find("```", json_start)
                json_str = response[json_start:json_end].strip()
                return json.loads(json_str)
            else:
                # Try to find JSON object in the response
                start_idx = response.find("{")
                end_idx = response.rfind("}") + 1
                if start_idx != -1 and end_idx > start_idx:
                    json_str = response[start_idx:end_idx]
                    return json.loads(json_str)
                else:
                    raise ValueError(f"Could not extract valid JSON from response: {response}")
    
    def test_connection(self) -> bool:
        """
        Test the connection to watsonx.ai
        
        Returns:
            True if connection is successful, False otherwise
        """
        try:
            model = ModelInference(
                model_id=self.model_id,
                params={"max_new_tokens": 10},
                credentials=self.credentials,
                project_id=self.project_id
            )
            model.generate_text(prompt="Hello")
            return True
        except Exception as e:
            print(f"Connection test failed: {str(e)}")
            return False


def get_triage_analysis(name: str, age: int, symptoms: str, duration: str) -> Dict[str, Any]:
    """
    Convenience function to get triage analysis for a patient.
    
    Args:
        name: Patient name
        age: Patient age
        symptoms: Description of symptoms
        duration: How long symptoms have been present
    
    Returns:
        Dictionary containing triage analysis
    """
    from prompts import get_triage_prompt, get_system_prompt
    
    client = WatsonxClient()
    prompt = get_triage_prompt(name, age, symptoms, duration)
    system_prompt = get_system_prompt()
    
    return client.analyze_symptoms(prompt, system_prompt)
