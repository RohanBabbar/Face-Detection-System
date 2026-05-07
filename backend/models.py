from sqlalchemy import Column, Integer, Float, DateTime
from database import Base
import datetime

class FaceROI(Base):
    __tablename__ = "face_rois"

    id = Column(Integer, primary_key=True, index=True)
    frame_id = Column(Integer, index=True)
    timestamp = Column(DateTime, default=datetime.datetime.utcnow)
    x_min = Column(Float)
    y_min = Column(Float)
    width = Column(Float)
    height = Column(Float)
