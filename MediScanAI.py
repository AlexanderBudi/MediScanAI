import cv2
import os
from google import genai
from google.genai import types

# 1. Initialize the client (Add API key)
os.environ["GEMINI_API_KEY"] = "AIzaSyBvrMMmNkaXnleC3yyN_rhqztrwewUMvQc"
client = genai.Client()

# 2. The System Prompt
sys_instruct = """
You are a Meticulous Medical Data Extraction Assistant. Your absolute highest priority is accuracy and precision.

Your Task: Analyze the provided image. Read ALL text on the label using OCR.
Your Constraints:
1. Strict JSON Output: You MUST output your results ONLY in raw JSON format.
2. No Hallucinations: If a field is missing or blurred, set the value to null.
3. Extract All Details: Look for brand names, generic names, strengths, and active ingredients.

Output Schema:
{
  "read_status": "SUCCESS" or "ERROR" or "TEXT_BLURRY",
  "medicine_full_name": "string",
  "generic_name": "string",
  "strength": "string",
  "active_ingredients": [{"name": "string", "amount": "string"}]
}
"""

def scan_medicine():
    # 3. Open the webcam
    video_capture = cv2.VideoCapture(0)
    print("Webcam active. Press 's' to SCAN the medicine, or 'q' to QUIT.")

    while True:
        ret, frame = video_capture.read()
        if not ret:
            print("Failed to grab frame.")
            break
            
        cv2.imshow("Medicine Scanner", frame)
        key = cv2.waitKey(1) & 0xFF
        
        # 4. If user presses 's', take a picture and send to AI
        if key == ord('s'):
            print("Scanning label...")
            cv2.imwrite("temp_scan.jpg", frame)
            
            try:
                # Upload the image to Gemini
                image_file = client.files.upload(file="temp_scan.jpg")
                
                # Request the JSON extraction
                response = client.models.generate_content(
                    model='gemini-3.6-flash',
                    contents=[image_file, "Analyze this medicine label and provide the structured JSON data."],
                    config=types.GenerateContentConfig(
                        system_instruction=sys_instruct,
                        response_mime_type="application/json",
                        temperature=0.0
                    )
                )
                print("\n--- EXTRACTION RESULTS ---")
                print(response.text)
                
            except Exception as e:
                print(f"API Error: {e}")
                
        elif key == ord('q'):
            break

    # Clean up
    video_capture.release()
    cv2.destroyAllWindows()
    if os.path.exists("temp_scan.jpg"):
        os.remove("temp_scan.jpg")

if __name__ == "__main__":
    scan_medicine()