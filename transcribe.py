import os
import time
import argparse
from pathlib import Path
from dotenv import load_dotenv
import google.generativeai as genai
from moviepy import VideoFileClip

# Load environment variables
load_dotenv()

def extract_audio(ts_path, output_path=None):
    """
    Extracts audio from a .ts or .mp4 file and saves it as .mp3 using moviepy.
    """
    if output_path is None:
        output_path = str(Path(ts_path).with_suffix('.mp3'))
    
    print(f"Extracting audio from {ts_path} to {output_path}...")
    try:
        video = VideoFileClip(ts_path)
        video.audio.write_audiofile(output_path, logger=None)
        video.close()
        return output_path
    except Exception as e:
        print(f"Error extracting audio: {e}")
        return None

def transcribe_audio(audio_path, model_name="gemini-1.5-pro"):
    """
    Uploads audio to Gemini and generates a transcription.
    """
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise ValueError("GEMINI_API_KEY not found in environment variables.")

    genai.configure(api_key=api_key)

    print(f"Uploading {audio_path} to Gemini...")
    myfile = genai.upload_file(audio_path)
    print(f"Uploaded: {myfile.display_name}")

    # Files processed need to be active before use
    print("Waiting for file to be active...")
    while myfile.state.name == "PROCESSING":
        time.sleep(2)
        myfile = genai.get_file(myfile.name)
    
    if myfile.state.name != "ACTIVE":
        raise Exception(f"File upload failed with state: {myfile.state.name}")

    print("Generating transcript...")
    # standard gemini-1.5-pro is generally most accurate
    model = genai.GenerativeModel(model_name)
    
    result = model.generate_content(
        [myfile, "Transcribe this audio file into a perfect script. Identify different speakers if possible and format it cleanly."],
        request_options={"timeout": 600}
    )
    
    return result.text

def list_models():
    """Lists available Gemini models that support content generation."""
    print("Fetching available models...")
    for m in genai.list_models():
        if 'generateContent' in m.supported_generation_methods:
            print(f"- {m.name}")

def main():
    parser = argparse.ArgumentParser(description="Transcribe TS/MP4/MP3 files using Gemini API.")
    parser.add_argument("file_path", nargs='*', help="Path to the input file (.ts, .mp4, .mp3)")
    parser.add_argument("--model", default="gemini-2.5-flash", help="Gemini model to use (default: gemini-2.5-flash)")
    parser.add_argument("--output", "-o", help="Path to save the transcription (default: same as input with .txt extension)")
    parser.add_argument("--list-models", action="store_true", help="List available Gemini models")
    args = parser.parse_args()

    if args.list_models:
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            print("Error: GEMINI_API_KEY not found in environment variables.")
            return
        genai.configure(api_key=api_key)
        list_models()
        return

    if not args.file_path:
        parser.print_help()
        print("\nError: file_path is required unless --list-models is used.")
        return

    input_path = " ".join(args.file_path)
    
    if not os.path.exists(input_path):
        print(f"Error: File {input_path} not found.")
        return

    # Extract audio if it's a TS or MP4 file (or video file), otherwise assume it's already audio if user passed mp3
    if input_path.lower().endswith(('.ts', '.mp4')):
        audio_path = extract_audio(input_path)
        if not audio_path:
            return
    else:
        audio_path = input_path

    try:
        transcript = transcribe_audio(audio_path, args.model)
        
        if args.output:
            output_file = args.output
        else:
            output_file = Path(input_path).with_suffix('.txt')
            
        with open(output_file, "w", encoding="utf-8") as f:
            f.write(transcript)
            
        print(f"\nTransparency saved to: {output_file}")
        
    except Exception as e:
        print(f"\nAn error occurred: {e}")
        if "404" in str(e) and "models" in str(e):
            print("\nIt seems the specified model was not found.")
            print("Please check your API key permissions or try one of the following available models:")
            try:
                list_models()
            except Exception as le:
                print(f"Could not list models: {le}")
                
    finally:
        # Cleanup generated mp3 if we created one from a .ts or .mp4 file
        if input_path.lower().endswith(('.ts', '.mp4')) and audio_path and os.path.exists(audio_path):
            os.remove(audio_path)
            print(f"Cleaned up temporary file: {audio_path}")

if __name__ == "__main__":
    main()
