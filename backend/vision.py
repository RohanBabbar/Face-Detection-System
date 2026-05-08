import io
import base64
import uuid
from PIL import Image, ImageDraw
import mediapipe as mp

# Initialize MediaPipe Face Detection
mp_face_detection = mp.solutions.face_detection
face_detection = mp_face_detection.FaceDetection(model_selection=0, min_detection_confidence=0.5)

def process_frame(base64_img: str):
    """
    Decodes base64 image, detects face, draws ROI, and returns base64 encoded image and ROI coords.
    Does NOT use OpenCV.
    """
    try:
        # Decode image
        image_data = base64.b64decode(base64_img)
        image = Image.open(io.BytesIO(image_data)).convert('RGB')
        
        # Prepare for MediaPipe (needs numpy array)
        import numpy as np
        image_np = np.array(image)
        
        # Detect faces
        results = face_detection.process(image_np)
        
        roi_data = None
        
        if results.detections:
            # Assume only one face is present (as per prompt)
            detection = results.detections[0]
            bboxC = detection.location_data.relative_bounding_box
            ih, iw, _ = image_np.shape
            
            x_min = int(bboxC.xmin * iw)
            y_min = int(bboxC.ymin * ih)
            width = int(bboxC.width * iw)
            height = int(bboxC.height * ih)
            
            # Ensure within bounds
            x_min = max(0, x_min)
            y_min = max(0, y_min)
            width = min(iw - x_min, width)
            height = min(ih - y_min, height)
            
            # Draw ROI using Pillow (PIL)
            draw = ImageDraw.Draw(image)
            draw.rectangle(
                [(x_min, y_min), (x_min + width, y_min + height)],
                outline="lime",
                width=3
            )
            
            roi_data = {
                "x_min": float(x_min),
                "y_min": float(y_min),
                "width": float(width),
                "height": float(height)
            }
        
        # Encode back to base64
        buffered = io.BytesIO()
        image.save(buffered, format="JPEG")
        encoded_string = base64.b64encode(buffered.getvalue()).decode("utf-8")
        
        return encoded_string, roi_data
        
    except Exception as e:
        print(f"Error processing frame: {e}")
        return base64_img, None
