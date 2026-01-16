import google.generativeai as genai
import json
import logging
from typing import Dict, Any

logger = logging.getLogger(__name__)

# Define the schema for CV parsing
CV_PARSING_SCHEMA = {
    "type": "object",
    "properties": {
        "personal_info": {
            "type": "object",
            "properties": {
                "full_name": {"type": "string"},
                "email": {"type": "string"},
                "phone": {"type": "string"},
                "location": {"type": "string"},
                "linkedin": {"type": "string"},
                "github": {"type": "string"},
                "portfolio": {"type": "string"}
            },
            "required": ["full_name"]
        },
        "professional_summary": {
            "type": "object",
            "properties": {
                "headline": {"type": "string"},
                "summary": {"type": "string"}
            }
        },
        "education": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "institution": {"type": "string"},
                    "degree": {"type": "string"},
                    "field_of_study": {"type": "string"},
                    "start_date": {"type": "string"},
                    "end_date": {"type": "string"},
                    "gpa": {"type": "string"},
                    "description": {"type": "string"}
                }
            }
        },
        "work_experience": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "company": {"type": "string"},
                    "job_title": {"type": "string"},
                    "employment_type": {"type": "string"},
                    "location": {"type": "string"},
                    "start_date": {"type": "string"},
                    "end_date": {"type": "string"},
                    "is_current": {"type": "boolean"},
                    "description": {"type": "string"},
                    "key_achievements": {
                        "type": "array",
                        "items": {"type": "string"}
                    }
                }
            }
        },
        "skills": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "skill_name": {"type": "string"},
                    "proficiency_level": {"type": "string"},
                    "years_of_experience": {"type": "number"}
                }
            }
        },
        "certifications": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "certification_name": {"type": "string"},
                    "issuing_organization": {"type": "string"},
                    "issue_date": {"type": "string"},
                    "expiration_date": {"type": "string"},
                    "credential_id": {"type": "string"}
                }
            }
        },
        "projects": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "project_name": {"type": "string"},
                    "description": {"type": "string"},
                    "technologies": {
                        "type": "array",
                        "items": {"type": "string"}
                    },
                    "link": {"type": "string"},
                    "start_date": {"type": "string"},
                    "end_date": {"type": "string"}
                }
            }
        },
        "languages": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "language": {"type": "string"},
                    "proficiency": {"type": "string"}
                }
            }
        }
    },
    "required": ["personal_info", "education", "work_experience", "skills"]
}

class CVParser:
    def __init__(self, api_key: str):
        """Initialize the CV parser with Gemini API key."""
        genai.configure(api_key=api_key)
        self.model_name = "gemini-2.0-flash"
        
    def parse_cv_from_text(self, cv_text: str) -> Dict[str, Any]:
        """
        Parse CV text using Gemini API with structured output.
        
        Args:
            cv_text: The text content of the CV
            
        Returns:
            Dictionary containing parsed CV data in JSON format
        """
        try:
            logger.info("Starting CV parsing with Gemini API")
            
            model = genai.GenerativeModel(self.model_name)
            
            # Create the prompt for CV parsing
            prompt = f"""
            Please extract and structure the following CV information in JSON format according to the provided schema.
            
            CV Content:
            {cv_text}
            
            Instructions:
            1. Extract all relevant information from the CV
            2. Ensure all extracted data strictly follows the JSON schema structure
            3. For empty or missing fields, use null
            4. For arrays, use empty arrays if no data is available
            5. Dates should be in YYYY-MM-DD format when possible
            6. Ensure the JSON is valid and well-formed
            7. Only return the JSON object, no additional text
            
            Please ensure the response is valid JSON that matches the schema exactly.
            """
            
            # Generate content with structured output
            response = model.generate_content(
                prompt,
                generation_config=genai.types.GenerationConfig(
                    temperature=0.1  # Low temperature for consistent output
                )
            )
            
            # Parse the response
            if response.text:
                try:
                    parsed_data = json.loads(response.text)
                    logger.info("CV parsing completed successfully")
                    return parsed_data
                except json.JSONDecodeError as e:
                    logger.error(f"Failed to parse JSON response: {e}")
                    raise ValueError(f"Invalid JSON in API response: {e}")
            else:
                logger.error("Empty response from API")
                raise ValueError("Empty response from API")
                
        except Exception as e:
            logger.error(f"Error parsing CV: {str(e)}")
            raise
    
    def validate_parsed_data(self, data: Dict[str, Any]) -> bool:
        """
        Validate that parsed data matches the required schema.
        
        Args:
            data: The parsed data to validate
            
        Returns:
            True if valid, False otherwise
        """
        try:
            # Check required fields
            required_fields = ['personal_info', 'education', 'work_experience', 'skills']
            for field in required_fields:
                if field not in data:
                    logger.warning(f"Missing required field: {field}")
                    return False
            
            # Check personal_info structure
            if not isinstance(data['personal_info'], dict):
                logger.warning("personal_info must be a dictionary")
                return False
            
            if 'full_name' not in data['personal_info']:
                logger.warning("personal_info must contain full_name")
                return False
            
            # Check array fields
            for field in ['education', 'work_experience', 'skills', 'certifications', 'projects', 'languages']:
                if field in data and not isinstance(data[field], list):
                    logger.warning(f"{field} must be an array")
                    return False
            
            return True
            
        except Exception as e:
            logger.error(f"Error validating parsed data: {str(e)}")
            return False
