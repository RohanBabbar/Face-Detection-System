# Face Sentinel: Real-Time Face Detection Video Streaming System

A containerized, real-time video streaming and face detection system built with FastAPI, React.js, WebSockets, and PostgreSQL.

## Features
- **Real-Time Streaming**: Uses WebSockets to receive raw video feeds from the client and serve processed feeds back.
- **Face Detection (No OpenCV)**: Uses `mediapipe` for highly accurate face detection and `Pillow` (PIL) to draw axis-aligned minimal bounding boxes (ROI) directly onto the video frames.
- **Data Persistence**: Asynchronously stores ROI data (coordinates, timestamps, frame IDs) in a PostgreSQL database using SQLAlchemy.
- **Premium Frontend**: A beautiful, modern React UI to view the live feed and monitor the database logs.
- **Dockerized**: Fully containerized environment orchestrating the frontend, backend API, and database.

## Architecture
See the diagram below for a visual representation. The system consists of:

```mermaid
graph TD
  subgraph Docker Compose Environment
    subgraph Client
      UI[React.js Frontend]
      Cam[Webcam]
      UI --- Cam
    end
    
    subgraph Backend Server
      API[FastAPI]
      MP[Mediapipe Face Detection]
      API --- MP
    end
    
    subgraph Database
      DB[(PostgreSQL)]
    end
    
    UI <-->|WebSocket: Raw Frames & Processed Video| API
    UI <-->|REST API: Fetch Logs| API
    API -->|Save ROI Coordinates| DB
  end
```

- **Frontend Container**: Vite + React, streaming webcam via WebSockets.
- **Backend Container**: FastAPI processing frames using Mediapipe & Pillow.
- **Database Container**: PostgreSQL persisting metadata.

## Prerequisites
- Docker and Docker Compose installed on your machine.
- A modern web browser with a webcam.

## 🚀 Setup & Run (Under 5 Minutes)

1. **Clone/Navigate to the directory**:
   ```bash
   cd FaceDetectionSystem
   ```

2. **Start the containers**:
   ```bash
   docker-compose up --build -d
   ```

3. **Access the Application**:
   Open your browser and navigate to:
   - **Frontend UI**: `http://localhost:5173`
   - **Backend API Docs (Swagger)**: `http://localhost:8000/docs`

4. **Usage**:
   - Click **"Start Stream"** on the frontend.
   - Grant webcam permissions when prompted.
   - View the processed video feed with bounding boxes and observe the real-time ROI logs populating.

5. **Stop the containers**:
   ```bash
   docker-compose down
   ```

## API Endpoints
- `ws://localhost:8000/ws/stream-in`: WebSocket endpoint to receive base64 encoded video frames.
- `ws://localhost:8000/ws/stream-out`: WebSocket endpoint serving processed base64 frames.
- `GET http://localhost:8000/api/roi-data`: REST endpoint returning historical ROI coordinate logs.

## 🤖 AI Collaboration Attestation

As per the requirements, AI tools were utilized during the development of this project. Specifically:
- **Agentic AI Assistant**: Utilized a specialized coding assistant to scaffold the React frontend, build the FastAPI backend logic, write the Dockerfiles, and generate the unit tests. The assistant was prompted with architectural requirements and constraints (e.g., "Do not use OpenCV").
- **AI Image Generation**: The `architecture.png` file was generated using an AI image generation model to quickly produce a professional block diagram.

## Testing
To run the automated tests locally (requires python):
```bash
cd backend
pip install -r requirements.txt
pytest test_main.py -v
```
