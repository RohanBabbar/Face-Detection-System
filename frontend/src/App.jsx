import React, { useState, useEffect, useRef } from 'react';
import { Camera, Video, Database, Power, AlertCircle } from 'lucide-react';

export default function App() {
  const [isStreaming, setIsStreaming] = useState(false);
  const [wsStatus, setWsStatus] = useState('disconnected');
  const [roiData, setRoiData] = useState([]);
  
  const videoRef = useRef(null);
  const canvasRef = useRef(null);
  const processedImgRef = useRef(null);
  const wsInRef = useRef(null);
  const wsOutRef = useRef(null);
  const streamRef = useRef(null);
  const intervalRef = useRef(null);

  const startStream = async () => {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ 
        video: { width: 640, height: 480, frameRate: { ideal: 15 } } 
      });
      streamRef.current = stream;
      if (videoRef.current) {
        videoRef.current.srcObject = stream;
      }
      setIsStreaming(true);
      
      // Connect WebSockets
      connectWebSockets();
      
      // Start sending frames
      intervalRef.current = setInterval(captureAndSendFrame, 100); // 10 fps
    } catch (err) {
      console.error("Error accessing webcam:", err);
      alert("Could not access webcam. Please ensure permissions are granted.");
    }
  };

  const stopStream = () => {
    setIsStreaming(false);
    if (streamRef.current) {
      streamRef.current.getTracks().forEach(track => track.stop());
    }
    if (intervalRef.current) {
      clearInterval(intervalRef.current);
    }
    if (wsInRef.current) wsInRef.current.close();
    if (wsOutRef.current) wsOutRef.current.close();
    setWsStatus('disconnected');
  };

  const connectWebSockets = () => {
    // Determine backend URL based on host
    const host = window.location.hostname;
    const backendWsUrl = `ws://${host}:8000/ws`;
    
    wsInRef.current = new WebSocket(`${backendWsUrl}/stream-in`);
    wsOutRef.current = new WebSocket(`${backendWsUrl}/stream-out`);
    
    wsInRef.current.onopen = () => setWsStatus('connected');
    wsInRef.current.onclose = () => setWsStatus('disconnected');
    
    wsOutRef.current.onmessage = (event) => {
      // Receive processed frame (base64)
      if (processedImgRef.current) {
        processedImgRef.current.src = `data:image/jpeg;base64,${event.data}`;
      }
    };
  };

  const captureAndSendFrame = () => {
    if (!videoRef.current || !canvasRef.current || !wsInRef.current) return;
    if (wsInRef.current.readyState !== WebSocket.OPEN) return;
    
    const context = canvasRef.current.getContext('2d');
    context.drawImage(videoRef.current, 0, 0, 640, 480);
    
    // Get base64 string without data header
    const dataUrl = canvasRef.current.toDataURL('image/jpeg', 0.7);
    const base64Data = dataUrl.split(',')[1];
    
    wsInRef.current.send(base64Data);
  };

  // Fetch ROI Data periodically
  useEffect(() => {
    const fetchRoiData = async () => {
      try {
        const host = window.location.hostname;
        const res = await fetch(`http://${host}:8000/api/roi-data`);
        if (res.ok) {
          const data = await res.json();
          setRoiData(data);
        }
      } catch (err) {
        // Ignore fetch errors to avoid spamming console
      }
    };

    if (isStreaming) {
      const fetchInterval = setInterval(fetchRoiData, 2000);
      return () => clearInterval(fetchInterval);
    }
  }, [isStreaming]);

  // Cleanup on unmount
  useEffect(() => {
    return () => {
      stopStream();
    };
  }, []);

  return (
    <div className="app-container">
      <header className="header">
        <h1>Face Sentinel</h1>
        <p>Real-Time Face Detection & Bounding Box System</p>
      </header>

      <main className="dashboard">
        <div className="main-panel">
          <div className="card">
            <h2 className="card-title">
              <Video size={24} color="var(--primary)" />
              Live Feed
              <span style={{ marginLeft: 'auto', fontSize: '0.9rem', color: 'var(--text-muted)', display: 'flex', alignItems: 'center' }}>
                <span className={`status-indicator ${wsStatus === 'connected' ? 'active' : ''}`}></span>
                {wsStatus === 'connected' ? 'Backend Connected' : 'Backend Disconnected'}
              </span>
            </h2>
            
            <div className="video-container">
              {!isStreaming ? (
                <div className="video-placeholder">
                  <Camera size={48} opacity={0.5} />
                  <p>Webcam offline. Click Start Stream to begin.</p>
                </div>
              ) : (
                <>
                  {/* Hidden video element for capture */}
                  <video ref={videoRef} autoPlay playsInline muted style={{ display: 'none' }} />
                  {/* Hidden canvas for drawing frame */}
                  <canvas ref={canvasRef} width="640" height="480" style={{ display: 'none' }} />
                  {/* Processed image display */}
                  <img ref={processedImgRef} className="video-element" alt="Processed Feed" />
                </>
              )}
            </div>

            <div className="controls">
              {!isStreaming ? (
                <button className="btn" onClick={startStream}>
                  <Power size={18} />
                  Start Stream
                </button>
              ) : (
                <button className="btn btn-danger" onClick={stopStream}>
                  <Power size={18} />
                  Stop Stream
                </button>
              )}
            </div>
          </div>
        </div>

        <div className="side-panel">
          <div className="card" style={{ height: '100%' }}>
            <h2 className="card-title">
              <Database size={24} color="var(--primary)" />
              ROI History
            </h2>
            
            {roiData.length === 0 ? (
              <div style={{ textAlign: 'center', padding: '2rem', color: 'var(--text-muted)' }}>
                <AlertCircle size={32} style={{ marginBottom: '1rem', opacity: 0.5 }} />
                <p>No ROI data collected yet.</p>
              </div>
            ) : (
              <ul className="roi-data-list">
                {roiData.map((item, index) => (
                  <li key={index} className="roi-item">
                    <div className="roi-meta">
                      <span>Frame ID: {item.frame_id}</span>
                      <span>{new Date(item.timestamp).toLocaleTimeString()}</span>
                    </div>
                    <div className="roi-coords">
                      x: {item.x_min}, y: {item.y_min} <br/>
                      w: {item.width}, h: {item.height}
                    </div>
                  </li>
                ))}
              </ul>
            )}
          </div>
        </div>
      </main>
    </div>
  );
}
