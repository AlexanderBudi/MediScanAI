# MediScanAI: AI-Powered Medication Authentication Pipeline

## Overview
MediScanAI is a hardware-in-the-loop, vision-based authentication prototype designed to reduce medication dispensing errors. By integrating a local patient database with multimodal Large Language Models (LLMs), the system cross-references a patient's identity with real-time physical scans of their medication, ensuring they receive the exact prescribed treatment. 

## Key Features
*   **Multimodal OCR & Extraction:** Leverages Gemini-3.6-flash to visually scan medication packaging and extract critical data (Medicine Name, Generic Name, Strength, Active Ingredients) into a strict, programmatic JSON schema.
*   **Liveness Detection (Anti-Spoofing):** Implements prompt-engineered physical verification to prevent presentation attacks. The system successfully rejects digital screens and flat paper printouts, requiring 3D physical medication containers for a valid scan.
*   **Closed-Loop Verification:** Authenticates users via a local Pandas-driven database (Name and Phone Number) and automatically cross-references the scanned medication against their prescribed profile.
*   **Human-in-the-Loop Feedback:** Provides instant terminal-based feedback, flagging mismatches or unreadable blurry images for immediate human review.

## Tech Stack
*   **Language:** Python 3.13
*   **Computer Vision:** OpenCV (cv2) for live video capture and frame extraction.
*   **AI / ML:** Google GenAI SDK (gemini-3.6-flash) for multimodal vision processing and structured JSON generation.
*   **Data Handling:** Pandas & OpenPyXL for structured database querying and credential validation.

## How It Works
1.  **Patient Authentication:** The operator inputs the patient's name and phone number. The system queries the local `.xlsx` database to retrieve the prescribed medication profile.
2.  **Live Capture:** If authenticated, the system initializes the webcam. The operator holds the physical medication to the camera and captures a frame.
3.  **AI Inference & Security Check:** The image is sent to the LLM with strict systemic instructions to first verify the object's physical geometry (rejecting 2D/digital spoofs). 
4.  **Data Parsing & Matching:** If cleared, the LLM extracts the label text into JSON. The Python backend parses this data and performs an inclusion check against the patient's database profile, outputting a definitive match or warning.

## Future Scalability Improvements
While this repository serves as a rapid prototype, a production deployment would include:
*   **Database Migration:** Upgrading from local Excel/Pandas file I/O to a secure, encrypted PostgreSQL database to comply with healthcare data privacy regulations.
*   **Fuzzy Matching Algorithms:** Replacing standard string inclusion with Levenshtein distance or semantic vector-matching to account for OCR hallucinations or packaging variations.
*   **Edge Processing:** Implementing a local preprocessing pipeline to automatically enhance contrast and rectify skewed camera angles before sending payloads to the AI server.