import sys
from scripts.script_generator import ScriptGenerator
from scripts.blueprint_generator import BlueprintGenerator
from scripts.video_generator_manim import SimpleVideoGenerator

def main():
    print("="*60)
    print("🎬 AI VIDEO SYNTHESIS SYSTEM")
    print("="*60)
    
    if len(sys.argv) > 1:
        topic = ' '.join(sys.argv[1:])
    else:
        topic = input("\n📝 Enter topic: ")
    
    print(f"\n🎯 Topic: {topic}\n")
    
    try:
        # Step 1: Script
        print("STEP 1/3: Generating script...")
        print("-" * 60)
        script_gen = ScriptGenerator()
        script = script_gen.generate_script(topic)
        script_file = f"outputs/script_{topic.replace(' ', '_')}.json"
        
        # Step 2: Blueprint
        print("\nSTEP 2/3: Creating blueprint...")
        print("-" * 60)
        blueprint_gen = BlueprintGenerator()
        blueprint = blueprint_gen.create_blueprint(script_file)
        blueprint_file = script_file.replace('script_', 'blueprint_')
        
        # Step 3: Video
        print("\nSTEP 3/3: Generating video...")
        print("-" * 60)
        video_gen = SimpleVideoGenerator()
        output_name = f"final_{topic.replace(' ', '_')}"
        video_path = video_gen.generate_video(blueprint_file, output_name)
        
        print("\n" + "="*60)
        print("✅ SUCCESS!")
        print("="*60)
        print(f"📹 Video: {video_path}")
        print(f"📊 Scenes: {len(blueprint['scenes'])}")
        print(f"⏱️  Duration: ~{blueprint['video_metadata']['total_duration']}s")
        print("="*60)
        
    except KeyboardInterrupt:
        print("\n\n⚠️  Cancelled by user")
    except Exception as e:
        print(f"\n\n❌ ERROR: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()