from moviepy import VideoClip, AudioFileClip, concatenate_videoclips, CompositeAudioClip
from PIL import Image, ImageDraw, ImageFont
import numpy as np
import json
import os
from gtts import gTTS

class SimpleVideoGenerator:
    def __init__(self):
        self.fps = 30
        self.resolution = (1920, 1080)
        self.bg_color = (18, 20, 32)
    
    def generate_video(self, blueprint_file, output_name):
        print(f"\n🎬 Starting high-quality video generation...")
        
        with open(blueprint_file, 'r', encoding='utf-8') as f:
            blueprint = json.load(f)
        
        scene_clips = []
        total_scenes = len(blueprint['scenes'])
        
        for i, scene_bp in enumerate(blueprint['scenes']):
            print(f"  🎞️  Rendering scene {i+1}/{total_scenes}...")
            clip = self.create_scene_clip(scene_bp, blueprint['style_config'])
            scene_clips.append(clip)
        
        print("  🔗 Combining scenes...")
        final_video = concatenate_videoclips(scene_clips, method="compose")
        
        output_path = f"outputs/{output_name}.mp4"
        print(f"  💾 Writing video file...")
        
        final_video.write_videofile(
            output_path,
            fps=self.fps,
            codec='libx264',
            audio_codec='aac',
            bitrate='5000k',
            preset='medium'
        )
        
        print(f"\n✅ Video completed: {output_path}")
        
        # Cleanup
        for i in range(total_scenes):
            temp_file = f"outputs/temp_audio_{i+1}.mp3"
            if os.path.exists(temp_file):
                try:
                    os.remove(temp_file)
                except:
                    pass
        
        return output_path
    
    def create_scene_clip(self, scene_bp, style_config):
        duration = float(scene_bp['duration'])
        
        # Generate voiceover first
        voiceover_file = self.generate_voiceover(
            scene_bp['voiceover'],
            scene_bp['scene_number']
        )
        
        # Adjust duration to audio if exists
        if voiceover_file and os.path.exists(voiceover_file):
            try:
                audio = AudioFileClip(voiceover_file)
                if audio.duration > duration:
                    duration = audio.duration + 0.5  # Add 0.5s padding
            except:
                audio = None
        else:
            audio = None
        
        # Create visual clip with final duration
        def frame_func(t):
            return self.make_frame(t, scene_bp, style_config, duration)
        
        visual_clip = VideoClip(frame_func, duration=duration)
        
        # Attach audio if available
        if audio:
            try:
                visual_clip.audio = audio
                print(f"    ✓ Audio attached ({audio.duration:.1f}s)")
            except Exception as e:
                print(f"    ⚠️  Audio attachment failed: {e}")
        
        return visual_clip
    
    def make_frame(self, t, scene_bp, style_config, total_duration):
        img = Image.new('RGB', self.resolution, color=self.bg_color)
        draw = ImageDraw.Draw(img)
        
        # Draw title
        self.draw_title(draw, scene_bp.get('title_text', ''))
        
        # Draw elements with timing
        for elem in scene_bp['elements']:
            entry_time = elem.get('entry_time', 0)
            if t >= entry_time:
                fade_progress = min(1.0, (t - entry_time) * 2)
                self.draw_element(draw, elem, fade_progress)
        
        return np.array(img)
    
    def draw_title(self, draw, title):
        if not title:
            return
        
        try:
            font = ImageFont.truetype("arial.ttf", 64)
        except:
            font = ImageFont.load_default()
        
        bbox = draw.textbbox((0, 0), title, font=font)
        text_width = bbox[2] - bbox[0]
        
        x = (self.resolution[0] - text_width) // 2
        y = 60
        
        # Outline
        for dx in [-2, 0, 2]:
            for dy in [-2, 0, 2]:
                if dx != 0 or dy != 0:
                    draw.text((x+dx, y+dy), title, fill=(0, 0, 0), font=font)
        
        draw.text((x, y), title, fill=(255, 215, 0), font=font)
    
    def draw_element(self, draw, elem, fade):
        elem_type = elem.get('type', 'box')
        
        if elem_type == 'box':
            self.draw_box(draw, elem, fade)
        elif elem_type == 'arrow':
            self.draw_arrow(draw, elem, fade)
        elif elem_type == 'text':
            self.draw_text_element(draw, elem, fade)
    
    def draw_box(self, draw, elem, fade):
        x = int(elem['x'])
        y = int(elem['y'])
        w = int(elem['width'])
        h = int(elem['height'])
        
        color = self.hex_to_rgb(elem.get('color', '#1e90ff'))
        
        # Box coordinates (centered on x, y)
        left = x - w // 2
        top = y - h // 2
        right = x + w // 2
        bottom = y + h // 2
        
        # Draw box outline
        draw.rectangle([left, top, right, bottom], outline=color, width=5)
        
        # Draw label (centered in box)
        label = str(elem.get('label', ''))
        if label and fade > 0.5:
            try:
                font = ImageFont.truetype("arial.ttf", 40)
            except:
                font = ImageFont.load_default()
            
            bbox = draw.textbbox((0, 0), label, font=font)
            label_w = bbox[2] - bbox[0]
            label_h = bbox[3] - bbox[1]
            
            label_x = x - label_w // 2
            label_y = y - label_h // 2
            
            # Outline
            for dx in [-1, 0, 1]:
                for dy in [-1, 0, 1]:
                    if dx != 0 or dy != 0:
                        draw.text((label_x+dx, label_y+dy), label, fill=(0, 0, 0), font=font)
            
            draw.text((label_x, label_y), label, fill=(255, 255, 255), font=font)
    
    def draw_arrow(self, draw, elem, fade):
        x1 = int(elem['x1'])
        y1 = int(elem['y1'])
        x2 = int(elem['x2'])
        y2 = int(elem['y2'])
        
        color = self.hex_to_rgb(elem.get('color', '#4caf50'))
        
        # Animate drawing
        if fade < 1.0:
            x2 = int(x1 + (x2 - x1) * fade)
            y2 = int(y1 + (y2 - y1) * fade)
        
        # Draw line
        draw.line([x1, y1, x2, y2], fill=color, width=6)
        
        # Arrowhead
        if fade > 0.8:
            import math
            angle = math.atan2(y2 - y1, x2 - x1)
            size = 25
            
            p1 = (x2, y2)
            p2 = (
                int(x2 - size * math.cos(angle - math.pi/6)),
                int(y2 - size * math.sin(angle - math.pi/6))
            )
            p3 = (
                int(x2 - size * math.cos(angle + math.pi/6)),
                int(y2 - size * math.sin(angle + math.pi/6))
            )
            
            draw.polygon([p1, p2, p3], fill=color)
        
        # Label
        label = str(elem.get('label', ''))
        if label and fade > 0.5:
            try:
                font = ImageFont.truetype("arial.ttf", 32)
            except:
                font = ImageFont.load_default()
            
            mid_x = (x1 + x2) // 2
            mid_y = (y1 + y2) // 2 - 25
            
            bbox = draw.textbbox((0, 0), label, font=font)
            label_w = bbox[2] - bbox[0]
            
            # Background
            pad = 8
            draw.rectangle([
                mid_x - label_w//2 - pad,
                mid_y - pad,
                mid_x + label_w//2 + pad,
                mid_y + 35 + pad
            ], fill=(18, 20, 32))
            
            draw.text((mid_x - label_w//2, mid_y), label, fill=color, font=font)
    
    def draw_text_element(self, draw, elem, fade):
        x = int(elem['x'])
        y = int(elem['y'])
        text = str(elem.get('content', ''))
        color = self.hex_to_rgb(elem.get('color', '#ffd700'))
        size = int(elem.get('size', 48))
        
        try:
            font = ImageFont.truetype("arial.ttf", size)
        except:
            font = ImageFont.load_default()
        
        bbox = draw.textbbox((0, 0), text, font=font)
        text_w = bbox[2] - bbox[0]
        
        text_x = x - text_w // 2
        
        # Outline
        for dx in [-2, 0, 2]:
            for dy in [-2, 0, 2]:
                if dx != 0 or dy != 0:
                    draw.text((text_x+dx, y+dy), text, fill=(0, 0, 0), font=font)
        
        draw.text((text_x, y), text, fill=color, font=font)
    
    def generate_voiceover(self, text, scene_number):
        if not text or not isinstance(text, str):
            return None
        
        audio_file = f"outputs/temp_audio_{scene_number}.mp3"
        
        try:
            tts = gTTS(text=text, lang='en', slow=False)
            tts.save(audio_file)
            print(f"    ✓ Voice generated")
            return audio_file
        except Exception as e:
            print(f"    ⚠️  Voice failed: {e}")
            return None
    
    def hex_to_rgb(self, hex_color):
        if not isinstance(hex_color, str):
            return (30, 144, 255)
        hex_color = hex_color.lstrip('#')
        try:
            return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))
        except:
            return (30, 144, 255)

if __name__ == "__main__":
    gen = SimpleVideoGenerator()
    gen.generate_video("outputs/blueprint_How_DNS_works.json", "dns_final")