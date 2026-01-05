from moviepy import *
from PIL import Image, ImageDraw, ImageFont
import numpy as np
import json
import os

class SimpleVideoGenerator:
    def __init__(self):
        self.fps = 30
        self.resolution = (1920, 1080)
    
    def generate_video(self, blueprint_file, output_name):
        """Generate video from blueprint using MoviePy"""
        
        print(f"\n🎬 Starting video generation...")
        print(f"Blueprint: {blueprint_file}")
        
        with open(blueprint_file, 'r', encoding='utf-8') as f:
            blueprint = json.load(f)
        
        print(f"Total scenes to render: {len(blueprint['scenes'])}")
        
        scene_clips = []
        
        for i, scene_bp in enumerate(blueprint['scenes']):
            print(f"  Rendering scene {i+1}/{len(blueprint['scenes'])}...")
            clip = self.create_scene_clip(scene_bp, blueprint['style_config'])
            scene_clips.append(clip)
        
        # Concatenate all scenes
        print("Combining scenes...")
        final_video = concatenate_videoclips(scene_clips)
        
        # Write to file
        output_path = f"outputs/{output_name}.mp4"
        print(f"Writing video file: {output_path}")
        
        final_video.write_videofile(
            output_path,
            fps=self.fps,
            codec='libx264',
            audio_codec='aac',
            temp_audiofile='temp-audio.m4a',
            remove_temp=True
        )
        
        print(f"\n✓ Video saved: {output_path}")
        return output_path
    
    def create_scene_clip(self, scene_bp, style_config):
        """Create a clip for one scene"""
        
        # Get duration from narration timing
        duration = float(scene_bp['narration_timing']['end']) - float(scene_bp['narration_timing']['start'])
        
        # Ensure minimum duration
        if duration < 3:
            duration = 5
        
        # Get background color
        bg_color = self.hex_to_rgb(
            style_config.get('color_palette', {}).get('background', {}).get('primary', '#121420')
        )
        
        def make_frame(t):
            """Generate frame at time t"""
            # Create blank frame
            img = Image.new('RGB', self.resolution, color=bg_color)
            draw = ImageDraw.Draw(img)
            
            # Draw elements based on timing
            for element in scene_bp.get('elements', []):
                entry_time = float(element.get('entry_time', 0))
                if t >= entry_time:
                    self.draw_element(draw, element, t - entry_time, style_config)
            
            # Add text overlays
            for text_overlay in scene_bp.get('text_overlays', []):
                timing = float(text_overlay.get('timing', 0))
                duration_overlay = float(text_overlay.get('duration', 5))
                if timing <= t <= timing + duration_overlay:
                    self.draw_text_overlay(draw, text_overlay, style_config)
            
            # Add narration text at bottom
            narration = scene_bp['narration_timing']['text']
            self.draw_narration(draw, narration, style_config)
            
            return np.array(img)
        
        clip = VideoClip(make_frame, duration=duration)
        return clip
    
    def draw_element(self, draw, element, elapsed_time, style_config):
        """Draw a single element"""
        
        x = int(element['position']['x'])
        y = int(element['position']['y'])
        w = int(element['size']['width'])
        h = int(element['size']['height'])
        
        # Get color
        try:
            color = self.hex_to_rgb(element['color'])
        except:
            # Default to primary blue from style
            color = self.hex_to_rgb(
                style_config.get('color_palette', {}).get('primary_colors', {}).get('blue', '#1e90ff')
            )
        
        # Apply fade-in animation
        alpha = 255
        if element.get('animation') == 'fade_in' and elapsed_time < 1:
            alpha = int(elapsed_time * 255)
        
        # Draw based on type
        element_type = element.get('type', 'shape')
        
        if element_type == 'shape':
            content = element.get('content', '').lower()
            if 'rectangle' in content or 'box' in content:
                draw.rectangle([x, y, x+w, y+h], fill=color, outline=color, width=3)
            elif 'circle' in content:
                draw.ellipse([x, y, x+w, y+h], fill=color, outline=color, width=3)
            else:
                # Default to rectangle
                draw.rectangle([x, y, x+w, y+h], fill=color, outline=color, width=3)
        
        elif element_type == 'text':
            try:
                font = ImageFont.truetype("arial.ttf", 30)
            except:
                font = ImageFont.load_default()
            draw.text((x, y), element.get('content', ''), fill=color, font=font)
        
        elif element_type == 'arrow':
            # Simple arrow (line with triangle)
            end_x = x + w
            end_y = y + h
            draw.line([x, y, end_x, end_y], fill=color, width=5)
            # Arrow head
            draw.polygon([(end_x, end_y), (end_x-20, end_y-10), (end_x-20, end_y+10)], fill=color)
    
    def draw_text_overlay(self, draw, text_overlay, style_config):
        """Draw text overlay"""
        
        try:
            font = ImageFont.truetype("arial.ttf", 60)
        except:
            font = ImageFont.load_default()
        
        text = text_overlay.get('text', '')
        
        # Get text color from style
        text_color = self.hex_to_rgb(
            style_config.get('color_palette', {}).get('text_colors', {}).get('primary', '#ffffff')
        )
        
        # Calculate position
        position_type = text_overlay.get('position', 'center')
        
        # Get text size
        bbox = draw.textbbox((0, 0), text, font=font)
        text_width = bbox[2] - bbox[0]
        text_height = bbox[3] - bbox[1]
        
        if position_type == 'top':
            position = ((self.resolution[0] - text_width) // 2, 100)
        elif position_type == 'center':
            position = ((self.resolution[0] - text_width) // 2, (self.resolution[1] - text_height) // 2)
        else:  # bottom
            position = ((self.resolution[0] - text_width) // 2, self.resolution[1] - 200)
        
        # Draw text with outline for better visibility
        outline_color = (0, 0, 0)
        for adj in range(-2, 3):
            for adj2 in range(-2, 3):
                draw.text((position[0]+adj, position[1]+adj2), text, fill=outline_color, font=font)
        draw.text(position, text, fill=text_color, font=font)
    
    def draw_narration(self, draw, narration, style_config):
        """Draw narration text at bottom of screen"""
        
        try:
            font = ImageFont.truetype("arial.ttf", 28)
        except:
            font = ImageFont.load_default()
        
        # Get text color
        text_color = self.hex_to_rgb(
            style_config.get('color_palette', {}).get('text_colors', {}).get('primary', '#ffffff')
        )
        
        # Wrap text if too long
        max_width = self.resolution[0] - 200
        words = narration.split()
        lines = []
        current_line = []
        
        for word in words:
            test_line = ' '.join(current_line + [word])
            bbox = draw.textbbox((0, 0), test_line, font=font)
            if bbox[2] - bbox[0] <= max_width:
                current_line.append(word)
            else:
                if current_line:
                    lines.append(' '.join(current_line))
                current_line = [word]
        
        if current_line:
            lines.append(' '.join(current_line))
        
        # Draw lines
        y_position = self.resolution[1] - 150
        for line in lines[:3]:  # Max 3 lines
            bbox = draw.textbbox((0, 0), line, font=font)
            text_width = bbox[2] - bbox[0]
            x_position = (self.resolution[0] - text_width) // 2
            
            # Draw outline
            for adj in range(-1, 2):
                for adj2 in range(-1, 2):
                    draw.text((x_position+adj, y_position+adj2), line, fill=(0, 0, 0), font=font)
            draw.text((x_position, y_position), line, fill=text_color, font=font)
            y_position += 35
    
    def hex_to_rgb(self, hex_color):
        """Convert hex color to RGB tuple"""
        hex_color = hex_color.lstrip('#')
        return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))

# Example usage
if __name__ == "__main__":
    generator = SimpleVideoGenerator()
    
    blueprint_file = "outputs/blueprint_How_HTTPS_encryption_works.json"
    
    if os.path.exists(blueprint_file):
        generator.generate_video(blueprint_file, "https_explainer_simple")
    else:
        print(f"❌ Blueprint file not found: {blueprint_file}")
        print("Please run:")
        print("  1. python scripts/script_generator.py")
        print("  2. python scripts/blueprint_generator.py")
        print("  3. Then run this file again")