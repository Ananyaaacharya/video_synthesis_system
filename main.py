import sys
from scripts.script_generator import ScriptGenerator
from scripts.blueprint_generator import BlueprintGenerator
from scripts.video_generator_manim import SimpleVideoGenerator  # or _manim

def main():
    print("=== AI Video Synthesis System ===\n")
    
    # Get topic from user
    if len(sys.argv) > 1:
        topic = ' '.join(sys.argv[1:])
    else:
        topic = input("Enter the topic for your video: ")
    
    print(f"\nGenerating video about: {topic}\n")
    
    # Step 1: Generate Script
    print("Step 1/3: Generating script...")
    script_gen = ScriptGenerator()
    script = script_gen.generate_script(topic)
    script_file = f"outputs/script_{topic.replace(' ', '_')}.json"
    
    # Step 2: Create Blueprint
    print("\nStep 2/3: Creating animation blueprint...")
    blueprint_gen = BlueprintGenerator()
    blueprint = blueprint_gen.create_blueprint(script_file)
    blueprint_file = script_file.replace('script_', 'blueprint_')
    
    # Step 3: Generate Video
    print("\nStep 3/3: Generating video (this may take a few minutes)...")
    video_gen = SimpleVideoGenerator()
    output_name = f"final_video_{topic.replace(' ', '_')}"
    video_gen.generate_video(blueprint_file, output_name)
    
    print(f"\n✓✓✓ COMPLETE! ✓✓✓")
    print(f"Your video is ready: outputs/{output_name}.mp4")

if __name__ == "__main__":
    main()