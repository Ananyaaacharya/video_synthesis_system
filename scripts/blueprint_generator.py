import json
import requests
import os
from dotenv import load_dotenv

load_dotenv()

class BlueprintGenerator:
    def __init__(self):
        # Initialize Groq API configuration
        self.api_key = os.getenv('GROQ_API_KEY')
        self.api_url = "https://api.groq.com/openai/v1/chat/completions"
        self.model = "llama-3.3-70b-versatile"
        
        # Load style profile
        with open('config/style_profile.json', 'r', encoding='utf-8') as f:
            self.style_profile = json.load(f)
    
    def create_blueprint(self, script_file):
        """
        Converts a script JSON into detailed animation blueprint
        
        Args:
            script_file (str): Path to script JSON file
            
        Returns:
            dict: Detailed animation blueprint
        """
        
        # Load the script
        with open(script_file, 'r', encoding='utf-8') as f:
            script = json.load(f)
        
        # Create detailed blueprint for each scene
        blueprint = {
            "video_metadata": {
                "title": script['title'],
                "resolution": "1920x1080",
                "fps": 30,
                "total_duration": script['total_duration']
            },
            "style_config": self.style_profile,
            "scenes": []
        }
        
        print(f"Creating blueprint for {len(script['scenes'])} scenes...")
        
        for i, scene in enumerate(script['scenes']):
            print(f"  Processing scene {i+1}/{len(script['scenes'])}...")
            scene_blueprint = self._create_scene_blueprint(scene)
            blueprint['scenes'].append(scene_blueprint)
        
        # Save blueprint
        output_file = script_file.replace('script_', 'blueprint_')
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(blueprint, f, indent=2)
        
        print(f"✓ Blueprint generated: {output_file}")
        return blueprint
    
    def _create_scene_blueprint(self, scene):
        """Create detailed blueprint for a single scene using Groq"""
        
        colors = self.style_profile['color_palette']
        
        prompt = f"""
        Create detailed animation blueprint for this video scene:
        
        Scene #{scene['scene_number']}
        Narration: {scene['narration']}
        Visual Description: {scene['visual_description']}
        Duration: {scene['duration']} seconds
        Diagram Type: {scene.get('diagram_type', 'technical_diagram')}
        
        Style Guidelines:
        - Background: {colors['background']['primary']}
        - Primary colors: {colors['primary_colors']['blue']}, {colors['primary_colors']['cyan']}
        - Accent colors: {colors['accent_colors']['yellow']} for highlights
        - Animation: smooth fade/slide/draw-on effects
        
        Generate JSON with this EXACT structure (output ONLY valid JSON):
        {{
            "scene_number": {scene['scene_number']},
            "storyboard_description": "Detailed visual layout description",
            "elements": [
                {{
                    "type": "shape",
                    "content": "client box",
                    "position": {{"x": 400, "y": 400}},
                    "size": {{"width": 200, "height": 150}},
                    "color": "{colors['primary_colors']['blue']}",
                    "entry_time": 0.5,
                    "animation": "fade_in"
                }},
                {{
                    "type": "shape",
                    "content": "server box",
                    "position": {{"x": 1200, "y": 400}},
                    "size": {{"width": 200, "height": 150}},
                    "color": "{colors['primary_colors']['cyan']}",
                    "entry_time": 1.0,
                    "animation": "fade_in"
                }},
                {{
                    "type": "arrow",
                    "content": "connection arrow",
                    "position": {{"x": 600, "y": 475}},
                    "size": {{"width": 600, "height": 0}},
                    "color": "{colors['primary_colors']['green']}",
                    "entry_time": 1.5,
                    "animation": "draw_on"
                }}
            ],
            "transitions": [
                {{
                    "from_element": "element_0",
                    "to_element": "element_1",
                    "type": "arrow",
                    "timing": 2.0
                }}
            ],
            "text_overlays": [
                {{
                    "text": "{scene.get('text_overlays', [''])[0] if scene.get('text_overlays') else scene['visual_description'][:50]}",
                    "position": "top",
                    "timing": 0.5,
                    "duration": 3.0
                }}
            ],
            "narration_timing": {{
                "start": 0.0,
                "text": "{scene['narration']}",
                "end": {scene['duration']}
            }}
        }}
        
        Requirements:
        - Create 2-5 elements per scene (boxes, arrows, labels)
        - Position elements logically (client left ~400-600, server right ~1200-1400)
        - Use colors from the style guide
        - Time animations to build progressively (0.5s apart)
        - Return ONLY JSON, no markdown
        """
        
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.api_key}"
        }
        
        payload = {
            "model": self.model,
            "messages": [
                {
                    "role": "system",
                    "content": "You are an animation director creating precise technical blueprints. Always respond with valid JSON only, no markdown or extra text."
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            "temperature": 0.5,
            "max_tokens": 2000
        }
        
        try:
            response = requests.post(self.api_url, headers=headers, json=payload, timeout=60)
            response.raise_for_status()
            
            response_data = response.json()
            content = response_data['choices'][0]['message']['content']
            
            # Clean up response
            content = content.strip()
            if content.startswith('```json'):
                content = content[7:]
            if content.startswith('```'):
                content = content[3:]
            if content.endswith('```'):
                content = content[:-3]
            content = content.strip()
            
            return json.loads(content)
            
        except Exception as e:
            print(f"    ⚠️  Error creating scene blueprint: {e}")
            print(f"    Using fallback blueprint for scene {scene['scene_number']}")
            # Return a basic fallback blueprint
            return {
                "scene_number": scene['scene_number'],
                "storyboard_description": scene['visual_description'],
                "elements": [
                    {
                        "type": "shape",
                        "content": "main diagram",
                        "position": {"x": 800, "y": 400},
                        "size": {"width": 300, "height": 200},
                        "color": colors['primary_colors']['blue'],
                        "entry_time": 0.5,
                        "animation": "fade_in"
                    }
                ],
                "transitions": [],
                "text_overlays": [{
                    "text": scene.get('text_overlays', [''])[0] if scene.get('text_overlays') else "",
                    "position": "top",
                    "timing": 0.5,
                    "duration": 5.0
                }],
                "narration_timing": {
                    "start": 0.0,
                    "text": scene['narration'],
                    "end": float(scene.get('duration', '10'))
                }
            }

# Example usage
if __name__ == "__main__":
    generator = BlueprintGenerator()
    
    # Use the script generated in previous step
    script_file = "outputs/script_How_HTTPS_encryption_works.json"
    
    if os.path.exists(script_file):
        blueprint = generator.create_blueprint(script_file)
        
        print("\n=== Blueprint Preview ===")
        print(f"Total scenes: {len(blueprint['scenes'])}")
        if len(blueprint['scenes']) > 0:
            print(f"First scene has {len(blueprint['scenes'][0]['elements'])} elements")
    else:
        print(f"❌ Script file not found: {script_file}")
        print("Please run script_generator.py first!")