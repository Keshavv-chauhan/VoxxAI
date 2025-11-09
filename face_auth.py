"""
Face detection and verification module.
Uses cvlib and OpenCV for face detection and OpenCV face recognizer for verification.
"""

import cv2
import cvlib as cv
import numpy as np
import time
import pickle
import os

class FaceAuth:
    def __init__(self):
        """Initialize face authentication system"""
        self.camera = None
        self.current_camera = 0
        self.face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
        
        # Initialize simple face verification using template matching
        self.user_face_template = None
        self.user_name = "User"
        self.template_path = "user_face_template.npy"
        self.is_trained = False
        
        # Load existing template if available
        self.load_template()
        
        print("✅ Face detection and verification system initialized")
    
    def load_template(self):
        """Load existing face template"""
        if os.path.exists(self.template_path):
            try:
                self.user_face_template = np.load(self.template_path)
                self.is_trained = True
                print("✅ Loaded existing face template")
            except:
                print("⚠️ Could not load existing template, will create new one")
                self.is_trained = False
        else:
            print("📝 No existing face template found, will create new one")
    
    def save_template(self):
        """Save the face template"""
        try:
            np.save(self.template_path, self.user_face_template)
            print("✅ Face template saved")
        except Exception as e:
            print(f"❌ Error saving template: {e}")
    
    def create_face_template(self, face_image):
        """Create a face template from a face image"""
        try:
            # Resize face to standard size
            face_resized = cv2.resize(face_image, (100, 100))
            # Apply histogram equalization for better comparison
            face_normalized = cv2.equalizeHist(face_resized)
            self.user_face_template = face_normalized
            self.is_trained = True
            self.save_template()
            print("✅ Face template created and saved")
            return True
        except Exception as e:
            print(f"❌ Error creating template: {e}")
            return False
    
    def capture_face_for_training(self):
        """Capture a face for training"""
        print("📸 Position your face in the camera and press SPACE to capture")
        print("📝 Press 'q' to cancel")
        
        if self.camera is None:
            self.start_camera()
        
        while True:
            frame = self.capture_frame()
            if frame is None:
                continue
                
            # Convert to grayscale for face detection
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            faces = self.face_cascade.detectMultiScale(gray, 1.3, 5)
            
            # Draw rectangles around detected faces
            for (x, y, w, h) in faces:
                cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 0), 2)
                cv2.putText(frame, "Position your face here", (x, y-10), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)
            
            # Display instructions
            cv2.putText(frame, "Press SPACE to capture your face", (10, 30), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
            cv2.putText(frame, "Press Q to cancel", (10, 60), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
            
            cv2.imshow("Face Training - Capture", frame)
            
            key = cv2.waitKey(1) & 0xFF
            if key == ord(' '):  # Space key to capture
                if len(faces) == 1:  # Only capture if exactly one face detected
                    x, y, w, h = faces[0]
                    face_roi = gray[y:y+h, x:x+w]
                    cv2.destroyWindow("Face Training - Capture")
                    return self.create_face_template(face_roi)
                elif len(faces) == 0:
                    print("❌ No face detected, try again")
                else:
                    print("❌ Multiple faces detected, ensure only your face is visible")
            elif key == ord('q'):
                cv2.destroyWindow("Face Training - Capture")
                return False
        
        return False
    
    def compare_faces(self, face_roi):
        """Compare a face with the stored template"""
        if not self.is_trained or self.user_face_template is None:
            return "Unknown", 0
            
        try:
            # Resize face to match template size
            face_resized = cv2.resize(face_roi, (100, 100))
            face_normalized = cv2.equalizeHist(face_resized)
            
            # Calculate similarity using template matching
            result = cv2.matchTemplate(face_normalized, self.user_face_template, cv2.TM_CCOEFF_NORMED)
            similarity = result[0][0] * 100  # Convert to percentage
            
            # Threshold for recognition (adjust as needed)
            if similarity > 60:  # 60% similarity threshold
                return self.user_name, similarity
            else:
                return "Unknown", similarity
                
        except Exception as e:
            print(f"Face comparison error: {e}")
            return "Unknown", 0
    
    def switch_camera(self, camera_index):
        """Switch to a different camera"""
        if self.camera is not None:
            self.camera.release()
        
        self.camera = cv2.VideoCapture(camera_index)
        if self.camera.isOpened():
            self.current_camera = camera_index
            return True
        return False
    
    def start_camera(self, camera_index=0):
        """Start the camera feed"""
        if not self.switch_camera(camera_index):
            raise Exception(f"Could not open camera {camera_index}")
    
    def detect_face(self, frame):
        """Detect faces in the frame using cvlib"""
        faces, confidences = cv.detect_face(frame)
        return faces, confidences
    
    def process_frame(self, frame):
        """Process a frame for face detection and verification"""
        if frame is None:
            return None, []
            
        try:
            faces, confidences = self.detect_face(frame)
            results = []
            
            # Convert to grayscale for recognition
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            
            for idx, (x1, y1, x2, y2) in enumerate(faces):
                confidence = confidences[idx]
                
                results_dict = {
                    "box": [int(x1), int(y1), int(x2), int(y2)],
                    "confidence": float(confidence)
                }
                
                # Perform face recognition if model is trained
                identity = "Unknown"
                recognition_confidence = 0
                if self.is_trained:
                    face_roi = gray[int(y1):int(y2), int(x1):int(x2)]
                    if face_roi.size > 0:
                        identity, recognition_confidence = self.compare_faces(face_roi)
                        results_dict.update({
                            "identity": identity,
                            "recognition_confidence": float(recognition_confidence)
                        })
                
                results.append(results_dict)
                
                # Draw rectangle around face
                color = (0, 255, 0) if identity == self.user_name else (0, 0, 255)
                cv2.rectangle(frame, (int(x1), int(y1)), (int(x2), int(y2)), color, 2)
                
                # Add identity and confidence text
                if self.is_trained:
                    text = f"{identity} ({recognition_confidence:.1f})"
                else:
                    text = f"Detection: {confidence:.2f}"
                    
                y1_text = max(y1 - 10, 0)
                cv2.putText(frame, text, (int(x1), int(y1_text)), cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 2)
                
            return frame, results
        except Exception as e:
            print(f"Error processing frame: {e}")
            return None, []
    
    def capture_frame(self):
        """Capture a single frame from the camera"""
        if self.camera is None:
            self.start_camera()
        
        ret, frame = self.camera.read()
        if not ret:
            return None
            
        return frame
    
    def run_detection(self):
        """Run continuous face detection"""
        if self.camera is None:
            self.start_camera()
            
        try:
            while True:
                frame = self.capture_frame()
                if frame is None:
                    print("Error: Could not capture frame")
                    break
                
                processed_frame, results = self.process_frame(frame)
                if processed_frame is not None:
                    # Add camera index and training status to frame
                    cv2.putText(
                        processed_frame, 
                        f"Camera: {self.current_camera + 1}", 
                        (10, 30), 
                        cv2.FONT_HERSHEY_SIMPLEX, 
                        1, 
                        (0, 255, 0), 
                        2
                    )
                    
                    # Show training status
                    status_text = "Trained" if self.is_trained else "Not Trained - Press 'T' to train"
                    cv2.putText(
                        processed_frame, 
                        status_text, 
                        (10, 70), 
                        cv2.FONT_HERSHEY_SIMPLEX, 
                        0.7, 
                        (0, 255, 255), 
                        2
                    )
                    
                    cv2.imshow("Face Detection & Verification", processed_frame)
                
                # Handle key presses
                key = cv2.waitKey(1) & 0xFF
                if key == ord("q"):
                    break
                elif key == ord("t") or key == ord("T"):
                    print("\n🔧 Starting face training...")
                    self.capture_face_for_training()
                    
        except Exception as e:
            print(f"Error in face detection: {e}")
        finally:
            self.cleanup()
    
    def cleanup(self):
        """Clean up resources"""
        if self.camera is not None:
            self.camera.release()
        cv2.destroyAllWindows()

if __name__ == "__main__":
    # Test face detection
    face_auth = FaceAuth()
    face_auth.run_detection()