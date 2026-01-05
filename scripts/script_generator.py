import os
import json
import requests
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class ScriptGenerator:
    def __init__(self):
        # Initialize Groq API configuration
        self.api_key = os.getenv('GROQ_API_KEY')
        self.api_url = "https://api.groq.com/openai/v1/chat/completions"
        self.model = "llama-3.3-70b-versatile"
        
        # Load style profile
        with open('config/style_profile.json', 'r') as f:
            self.style_profile = json.load(f)
    
    def generate_script(self, topic):
        """
        Takes a topic and generates a complete script using Groq AI
        
        Args:
            topic (str): The topic to create a video about
            
        Returns:
            dict: Complete script with scenes, narration, and visuals
        """
        
        # Extract key style information
        viz_style = self.style_profile['visualization_style']
        colors = self.style_profile['color_palette']
        animation = self.style_profile['animation_characteristics']
        diagrams = self.style_profile['diagram_types']
        
        # Create the prompt for Groq AI
        prompt = f"""
        Create a detailed educational video script about: {topic}
        
        STYLE REQUIREMENTS (MUST FOLLOW):
        - Visual Style: {viz_style['primary_style']} - {viz_style['description']}
        - Use these diagram types: {', '.join([k for k, v in diagrams.items() if v.get('enabled', False)])}
        - Color Palette: Dark background ({colors['background']['primary']}), bright highlights ({colors['primary_colors']['blue']}, {colors['primary_colors']['cyan']})
        - Animation: {animation['primary_animation_type']} with {animation['transition_speed']} pace
        - Target length: 2-3 minutes (approximately 300-450 words of narration)
        
        CONTENT STRUCTURE:
        - Start with a clear title introduction
        - Build concepts step-by-step using client-server diagrams
        - Use technical visualizations (flowcharts, protocol diagrams)
        - Highlight key terms in yellow/orange
        - End with a summary
        
        OUTPUT FORMAT (JSON ONLY, NO OTHER TEXT):
        {{
            "title": "Clear, engaging title for the video",
            "total_duration": "120-180",
            "scenes": [
                {{
                    "scene_number": 1,
                    "duration": "10-15",
                    "narration": "Complete voice-over text for this scene (2-4 sentences)",
                    "visual_description": "Detailed description of what appears on screen",
                    "visual_elements": ["client box", "server box", "arrows", "labels"],
                    "diagram_type": "client_server_interaction or process_flow or data_structure",
                    "animation_notes": "How elements should animate in (fade_in, slide_in, draw_on)",
                    "text_overlays": ["Main concept title", "Key term to highlight"],
                    "highlighted_terms": ["technical terms to emphasize in yellow/orange"]
                }}
            ]
        }}
        
        REQUIREMENTS:
        - Create 6-10 scenes that progressively build understanding
        - Each scene should be 10-20 seconds long
        - Narration should be natural and educational
        - Visual elements should match the technical nature of the topic
        - Include specific diagram types appropriate for the concept
        - Return ONLY valid JSON, no markdown formatting or extra text
        """
        
        # Prepare headers
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.api_key}"
        }
        
        # Prepare request payload
        payload = {
            "model": self.model,
            "messages": [
                {
                    "role": "system",
                    "content": "You are an expert educational video scriptwriter specializing in technical content. You create clear, progressive explanations with specific visual instructions. You ALWAYS respond with valid JSON only, no markdown formatting or explanatory text before or after."
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            "temperature": 0.7,
            "max_tokens": 4000
        }
        
        try:
            # Call Groq API
            print(f"Generating script for: {topic}")
            print("Calling Groq API...")
            response = requests.post(self.api_url, headers=headers, json=payload, timeout=60)
            response.raise_for_status()
            
            # Parse response
            response_data = response.json()
            
            # Extract the content
            content = response_data['choices'][0]['message']['content']
            
            # Clean up the response
            content = content.strip()
            
            # Remove markdown code blocks if present
            if content.startswith('```json'):
                content = content[7:]
            if content.startswith('```'):
                content = content[3:]
            if content.endswith('```'):
                content = content[:-3]
            content = content.strip()
            
            # Parse the JSON
            script = json.loads(content)
            
            # Validate script structure
            if 'scenes' not in script or not isinstance(script['scenes'], list):
                raise ValueError("Generated script missing 'scenes' array")
            
            # Save the script
            output_file = f"outputs/script_{topic.replace(' ', '_')}.json"
            
            # Create outputs directory if it doesn't exist
            os.makedirs('outputs', exist_ok=True)
            
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(script, f, indent=2)
            
            print(f"✓ Script generated and saved to {output_file}")
            return script
            
        except requests.exceptions.RequestException as e:
            print(f"❌ API Request Error: {e}")
            if 'response' in locals():
                print(f"Response content: {response.text[:500]}")
            raise
        except json.JSONDecodeError as e:
            print(f"❌ JSON Parsing Error: {e}")
            print(f"Received content (first 500 chars): {content[:500]}")
            raise
        except KeyError as e:
            print(f"❌ Unexpected response structure: {e}")
            print(f"Response data: {response_data}")
            raise
        except Exception as e:
            print(f"❌ Unexpected error: {e}")
            raise

# Example usage
if __name__ == "__main__":
    generator = ScriptGenerator()
    
    # Test it with a topic
    topic = "How HTTPS encryption works"
    
    try:
        script = generator.generate_script(topic)
        
        print("\n" + "="*50)
        print("=== Generated Script Preview ===")
        print("="*50)
        print(f"Title: {script['title']}")
        print(f"Total Duration: {script['total_duration']} seconds")
        print(f"Number of scenes: {len(script['scenes'])}")
        print("\n--- First Scene ---")
        print(f"Scene {script['scenes'][0]['scene_number']}")
        print(f"Duration: {script['scenes'][0]['duration']} seconds")
        print(f"Narration: {script['scenes'][0]['narration']}")
        print(f"Visual: {script['scenes'][0]['visual_description']}")
        print("="*50)
    except Exception as e:
        print(f"\n❌ Failed to generate script: {e}")