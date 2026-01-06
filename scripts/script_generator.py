import os
import json
import requests
from dotenv import load_dotenv

load_dotenv()

class ScriptGenerator:
    def __init__(self):
        self.api_key = os.getenv('GROQ_API_KEY')
        self.api_url = "https://api.groq.com/openai/v1/chat/completions"
        self.model = "llama-3.3-70b-versatile"
        
        with open('config/style_profile.json', 'r', encoding='utf-8') as f:
            self.style_profile = json.load(f)
    
    def generate_script(self, topic):
        colors = self.style_profile['color_palette']
        
        prompt = f"""Create a professional technical explainer video script about: {topic}

OUTPUT ONLY THIS EXACT JSON STRUCTURE (no markdown, no extra text):
{{
    "title": "Short, clear title",
    "total_duration": 90,
    "scenes": [
        {{
            "scene_number": 1,
            "duration": 12,
            "voiceover": "Clear, concise narration (2-3 sentences max)",
            "title_text": "Main Concept Name",
            "elements": [
                {{
                    "type": "box",
                    "label": "Client",
                    "position": "left",
                    "color": "blue"
                }},
                {{
                    "type": "box",
                    "label": "Server",
                    "position": "right",
                    "color": "cyan"
                }},
                {{
                    "type": "arrow",
                    "from": "Client",
                    "to": "Server",
                    "label": "Request",
                    "color": "green"
                }}
            ]
        }}
    ]
}}

RULES:
- Create 6-8 scenes, each 10-15 seconds
- Voiceover: Natural, conversational, 2-3 sentences per scene
- Elements: 2-4 per scene (not more!)
- Use colors: blue, cyan, green, yellow, orange
- Positions: left, center, right, top-left, top-right, bottom
- Types: box, arrow, text
- Labels: Short (1-2 words)

Start simple (scene 1-2), build complexity gradually (scene 3-6), summarize (scene 7-8)."""

        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.api_key}"
        }
        
        payload = {
            "model": self.model,
            "messages": [
                {
                    "role": "system",
                    "content": "You create clean technical video scripts. Return ONLY valid JSON, no markdown."
                },
                {"role": "user", "content": prompt}
            ],
            "temperature": 0.6,
            "max_tokens": 3000
        }
        
        try:
            print(f"📝 Generating script for: {topic}")
            response = requests.post(self.api_url, headers=headers, json=payload, timeout=60)
            response.raise_for_status()
            
            content = response.json()['choices'][0]['message']['content'].strip()
            
            # Clean markdown
            if content.startswith('```json'):
                content = content[7:]
            if content.startswith('```'):
                content = content[3:]
            if content.endswith('```'):
                content = content[:-3]
            content = content.strip()
            
            script = json.loads(content)
            
            # Ensure total_duration is integer
            if isinstance(script.get('total_duration'), str):
                script['total_duration'] = int(script['total_duration'].split('-')[0])
            
            output_file = f"outputs/script_{topic.replace(' ', '_')}.json"
            os.makedirs('outputs', exist_ok=True)
            
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(script, f, indent=2, ensure_ascii=False)
            
            print(f"✓ Script saved: {len(script['scenes'])} scenes, ~{script['total_duration']}s")
            return script
            
        except Exception as e:
            print(f"❌ Error: {e}")
            raise

if __name__ == "__main__":
    generator = ScriptGenerator()
    script = generator.generate_script("How HTTPS encryption works")
    print(f"\n✓ Generated: {script['title']}")