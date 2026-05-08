from fastapi import FastAPI, WebSocket, WebSocketDisconnect, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
import asyncio

from database import engine, Base, get_db
from models import FaceROI
from vision import process_frame

app = FastAPI(title="Face Detection API")

# Allow frontend to access the API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # In production, restrict this
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Store active connection for stream-out
class ConnectionManager:
    def __init__(self):
        self.active_connections: list[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)

    async def broadcast(self, message: str):
        for connection in self.active_connections:
            try:
                await connection.send_text(message)
            except:
                pass

manager = ConnectionManager()

@app.on_event("startup")
async def startup():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

@app.websocket("/ws/stream-in")
async def websocket_stream_in(websocket: WebSocket, db: AsyncSession = Depends(get_db)):
    """ Endpoint to receive raw video frames """
    await websocket.accept()
    frame_count = 0
    try:
        while True:
            data = await websocket.receive_text()
            frame_count += 1
            
            # Process frame
            processed_base64, roi = process_frame(data)
            
            # Broadcast processed frame
            await manager.broadcast(processed_base64)
            
            # Save ROI to DB if detected
            if roi:
                new_roi = FaceROI(
                    frame_id=frame_count,
                    x_min=roi["x_min"],
                    y_min=roi["y_min"],
                    width=roi["width"],
                    height=roi["height"]
                )
                db.add(new_roi)
                await db.commit()
                
            except Exception as e:
                print(f"Error processing frame data: {e}")
                # Continue receiving frames even if one fails
                continue
                
    except WebSocketDisconnect:
        print("Stream-in disconnected")
    except Exception as e:
        print(f"Unexpected WebSocket error: {e}")

@app.websocket("/ws/stream-out")
async def websocket_stream_out(websocket: WebSocket):
    """ Endpoint to serve processed video frames """
    await manager.connect(websocket)
    try:
        while True:
            # Keep connection open
            await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(websocket)
    except Exception as e:
        manager.disconnect(websocket)
        print(f"Stream-out error: {e}")

from typing import List
from schemas import ROIResponse
from fastapi import HTTPException

@app.get("/api/roi-data", response_model=List[ROIResponse])
async def get_roi_data(limit: int = 10, db: AsyncSession = Depends(get_db)):
    """ Endpoint to serve recent ROI data """
    try:
        query = select(FaceROI).order_by(FaceROI.timestamp.desc()).limit(limit)
        result = await db.execute(query)
        rois = result.scalars().all()
        return rois
    except Exception as e:
        raise HTTPException(status_code=500, detail="Database query failed")
