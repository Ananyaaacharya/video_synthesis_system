import json
import os

class BlueprintGenerator:
    def __init__(self):
        with open('config/style_profile.json', 'r', encoding='utf-8') as f:
            self.style_profile = json.load(f)
        
        self.colors = {
            'blue': '#1e90ff',
            'cyan': '#00bcd4',
            'green': '#4caf50',
            'yellow': '#ffd700',
            'orange': '#ff9800',
            'white': '#ffffff'
        }
        
        # Better spaced positions (no overlap)
        self.positions = {
            'left': (480, 540),
            'center': (960, 540),
            'right': (1440, 540),
            'top-left': (480, 350),
            'top-center': (960, 300),
            'top-right': (1440, 350),
            'bottom-left': (480, 730),
            'bottom-center': (960, 780),
            'bottom-right': (1440, 730)
        }
    
    def create_blueprint(self, script_file):
        with open(script_file, 'r', encoding='utf-8') as f:
            script = json.load(f)
        
        blueprint = {
            "video_metadata": {
                "title": script['title'],
                "resolution": (1920, 1080),
                "fps": 30,
                "total_duration": script['total_duration']
            },
            "style_config": self.style_profile,
            "scenes": []
        }
        
        print(f"📐 Creating blueprint for {len(script['scenes'])} scenes...")
        
        for scene in script['scenes']:
            scene_blueprint = self._create_scene_blueprint(scene)
            blueprint['scenes'].append(scene_blueprint)
        
        output_file = script_file.replace('script_', 'blueprint_')
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(blueprint, f, indent=2)
        
        print(f"✓ Blueprint saved: {output_file}")
        return blueprint
    
    def _create_scene_blueprint(self, scene):
        elements = []
        box_positions = {}  # Track box positions for arrows
        
        for elem in scene.get('elements', []):
            elem_type = elem.get('type', 'box')
            
            if elem_type == 'box':
                pos_key = elem.get('position', 'center')
                pos = self.positions.get(pos_key, self.positions['center'])
                label = elem.get('label', '')
                
                box = {
                    "type": "box",
                    "label": label,
                    "x": pos[0],
                    "y": pos[1],
                    "width": 240,
                    "height": 140,
                    "color": self.colors.get(elem.get('color', 'blue')),
                    "entry_time": 0.3
                }
                elements.append(box)
                box_positions[label] = (pos[0], pos[1])
            
            elif elem_type == 'arrow':
                from_label = elem.get('from', '')
                to_label = elem.get('to', '')
                
                # Get from/to positions
                from_pos = box_positions.get(from_label)
                to_pos = box_positions.get(to_label)
                
                if not from_pos:
                    from_pos = self.positions.get(elem.get('from_position', 'left'))
                if not to_pos:
                    to_pos = self.positions.get(elem.get('to_position', 'right'))
                
                if from_pos and to_pos:
                    # Calculate arrow endpoints (from right edge to left edge of boxes)
                    x1 = from_pos[0] + 120  # Right edge of from box
                    y1 = from_pos[1]
                    x2 = to_pos[0] - 120    # Left edge of to box
                    y2 = to_pos[1]
                    
                    arrow = {
                        "type": "arrow",
                        "label": elem.get('label', ''),
                        "x1": x1,
                        "y1": y1,
                        "x2": x2,
                        "y2": y2,
                        "color": self.colors.get(elem.get('color', 'green')),
                        "entry_time": 1.0
                    }
                    elements.append(arrow)
            
            elif elem_type == 'text':
                pos_key = elem.get('position', 'top-center')
                pos = self.positions.get(pos_key, self.positions['top-center'])
                
                text = {
                    "type": "text",
                    "content": elem.get('label', ''),
                    "x": pos[0],
                    "y": pos[1],
                    "color": self.colors.get(elem.get('color', 'yellow')),
                    "size": 44,
                    "entry_time": 0.0
                }
                elements.append(text)
        
        return {
            "scene_number": scene['scene_number'],
            "duration": scene['duration'],
            "title_text": scene.get('title_text', ''),
            "voiceover": scene.get('voiceover', ''),
            "elements": elements
        }

if __name__ == "__main__":
    gen = BlueprintGenerator()
    gen.create_blueprint("outputs/script_How_DNS_works.json")