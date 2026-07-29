import cv2
import os
import json
import pandas as pd
from google import genai
from google.genai import types

# 1. Initialize the client (Add API key)
client = genai.Client()

# 2. The System Prompt
sys_instruct = """
You are a Meticulous Medical Data Extraction and Anti-Spoofing Assistant. Your highest priority is accuracy, precision, and physical verification.

Your Task: 
1. Analyze the physical structure of the object being scanned. It MUST be a physical 3D medicine container (e.g., bottle, blister pack, pill box, tube, syringe).
2. Check for spoofing. Look for signs of a digital screen (e.g., pixel grids, screen glare, phone bezels) or a flat piece of paper with printed/handwritten text.
3. If it is a verified physical medicine container, read ALL text on the label using OCR.

Your Constraints:
1. Strict JSON Output: You MUST output your results ONLY in raw JSON format.
2. Physical Verification: If the object is a flat piece of paper, set "read_status" to "NOT_A_CONTAINER".
3. Liveness/Anti-Spoofing: If you detect a digital screen, tablet, or phone displaying an image, set "read_status" to "SPOOF_DETECTED".
4. No Hallucinations: If a field is missing or blurred, set the value to null.
5. Extract All Details: Look for brand names, generic names, strengths, and active ingredients.

Output Schema:
{
  "read_status": "SUCCESS" or "ERROR" or "TEXT_BLURRY" or "NOT_A_CONTAINER" or "SPOOF_DETECTED",
  "medicine_full_name": "string",
  "generic_name": "string",
  "strength": "string",
  "active_ingredients": [{"name": "string", "amount": "string"}]
}
"""
def verify_patient(excel_filename="Database-of-patients.csv"):
    """Reads the Excel file and authenticates the user via terminal."""
    try:
        # Read the Excel file, ensuring Phone numbers are treated as text/strings
        df = pd.read_csv(excel_filename, sep=';', dtype={'Phone': str})
    except FileNotFoundError:
        print(f"\n[SYSTEM ERROR] Could not find {excel_filename}.")
        print("Please ensure the Excel file is in the same folder as this script.")
        return None, None

    while True:
        print("\n=== PATIENT VERIFICATION PORTAL ===")
        name_input = input("Enter Patient Name: ").strip()
        phone_input = input("Enter Singaporean Phone Number: ").strip()

        # Check for a match in the database (ignoring uppercase/lowercase differences in the name)
        match = df[(df['Name'].astype(str).str.lower() == name_input.lower()) & 
                   (df['Phone'].astype(str) == phone_input)]

        if not match.empty:
            prescribed_med = match.iloc[0]['Medicine']
            print(f"\n>> Verification successful. Welcome, {name_input.title()}.")
            print(f">> System loading prescription profile...")
            return name_input, str(prescribed_med)
        else:
            print("\n[ERROR] Patient not recognized. Name or phone number is incorrect. Please try again.")

def scan_medicine(prescribed_medicine):
    """Opens the webcam, sends the image to Gemini, and cross-references the result."""
    video_capture = cv2.VideoCapture(0)
    print("\n=== WEBCAM ACTIVE ===")
    print("Hold the medication up to the camera.")
    print("Press 's' to SCAN the medicine, or 'q' to QUIT.")

    while True:
        ret, frame = video_capture.read()
        if not ret:
            print("Failed to grab frame.")
            break
            
        cv2.imshow("Medicine Scanner", frame)
        key = cv2.waitKey(1) & 0xFF
        
        if key == ord('s'):
            print("\nScanning label and contacting AI Server...")
            cv2.imwrite("temp_scan.jpg", frame)
            
            try:
                # Upload the image and request the JSON extraction
                image_file = client.files.upload(file="temp_scan.jpg")
                response = client.models.generate_content(
                    model='gemini-3.6-flash',
                    contents=[image_file, "Analyze this medicine label and provide the structured JSON data."],
                    config=types.GenerateContentConfig(
                        system_instruction=sys_instruct,
                        response_mime_type="application/json",
                        temperature=0.0
                    )
                )
                
                # Convert the raw text into a Python Dictionary
                try:
                    extracted_data = json.loads(response.text)
                    status = extracted_data.get("read_status", "")
                    
                    # 1. Check for Spoofing or Paper
                    if status == "SPOOF_DETECTED":
                        print("\n🚨 SECURITY ALERT: Digital screen detected. Please show the physical medication.")
                        continue # Skips the rest of the loop and waits for a new scan
                    
                    elif status == "NOT_A_CONTAINER":
                        print("\n🚨 SECURITY ALERT: Flat paper detected. Please show the actual 3D medicine container.")
                        continue
                    
                    elif status == "TEXT_BLURRY":
                        print("\n⚠️ Image is too blurry. Please hold the medication steady and scan again.")
                        continue

                    # 2. If SUCCESS, proceed with the normal cross-referencing
                    scanned_med_name = extracted_data.get("medicine_full_name", "")
                    generic_name = extracted_data.get("generic_name", "")
                    
                    print("\n--- AI EXTRACTION RESULTS ---")
                    print(f"Scanned Product: {scanned_med_name}")
                    
                    target = prescribed_medicine.lower()
                    if (scanned_med_name and target in scanned_med_name.lower()) or \
                       (generic_name and target in generic_name.lower()):
                        print("\n✅ MATCH SUCCESSFUL: This is your correct prescribed medication.")
                    else:
                        print("\n❌ WARNING: PATIENT MISMATCH")
                        print("This is NOT your prescribed medicine.")
                        
                except json.JSONDecodeError:
                    print("\n[ERROR] Failed to parse JSON from AI.")
                    print(response.text)
                
            except Exception as e:
                print(f"[API ERROR]: {e}")
                
        elif key == ord('q'):
            print("\nShutting down system...")
            break

    # Clean up
    video_capture.release()
    cv2.destroyAllWindows()
    if os.path.exists("temp_scan.jpg"):
        os.remove("temp_scan.jpg")

if __name__ == "__main__":
    # 1. Run the login process
    patient_name, target_medication = verify_patient("Database-of-patients.csv")
    
    # 2. If login was successful, start the camera loop
    if patient_name:
        scan_medicine(target_medication)