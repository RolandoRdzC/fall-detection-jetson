import cv2
import numpy as np
import socket
import json
import threading
import queue
import mysql.connector
from datetime import datetime
from collections import deque
from ultralytics import YOLO

CAMERA_ID = "Room_101_Nano"
TCP_IP = '192.168.1.100' 
TCP_PORT = 9999
DB_HOST = "localhost"
DB_USER = "root"
DB_PASS = "your_password"
DB_NAME = "elderly_care"

alert_queue = queue.Queue()

def background_network_worker():
    while True:
        try:
            alert_data = alert_queue.get()
            
            try:
                db_conn = mysql.connector.connect(
                    host=DB_HOST, user=DB_USER, password=DB_PASS, database=DB_NAME
                )
                cursor = db_conn.cursor()
                sql = "INSERT INTO incident_logs (camera_id, event_type, confidence) VALUES (%s, %s, %s)"
                val = (alert_data['camera_id'], alert_data['event'], float(alert_data['confidence']))
                cursor.execute(sql, val)
                db_conn.commit()
                cursor.close()
                db_conn.close()
            except Exception:
                pass 

            try:
                s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                s.settimeout(2)
                s.connect((TCP_IP, TCP_PORT))
                s.sendall(json.dumps(alert_data).encode('utf-8'))
                s.close()
            except Exception:
                pass 
            
            alert_queue.task_done()
        except Exception:
            pass

worker_thread = threading.Thread(target=background_network_worker, daemon=True)
worker_thread.start()

model = YOLO('yolov8n-pose.pt')

wrist_history_l = deque(maxlen=30)
wrist_history_r = deque(maxlen=30)
head_y_history = deque(maxlen=15)
last_alert_time = datetime.min

def detect_fall(keypoints):
    try:
        nose_y = keypoints[0][1]
        hips_y = (keypoints[11][1] + keypoints[12][1]) / 2
        
        if nose_y > hips_y: 
            return True
            
        head_y_history.append(nose_y)
        if len(head_y_history) == 15:
            drop_distance = head_y_history[-1] - head_y_history[0]
            if drop_distance > 150: 
                return True
    except IndexError:
        pass 
    return False

def detect_tremor(keypoints):
    try:
        left_wrist = keypoints[9]
        right_wrist = keypoints[10]
        
        wrist_history_l.append(left_wrist)
        wrist_history_r.append(right_wrist)
        
        if len(wrist_history_l) == 30:
            var_l = np.var(wrist_history_l, axis=0)
            var_r = np.var(wrist_history_r, axis=0)
            
            if (20 < var_l[0] < 150) or (20 < var_r[0] < 150):
                return True
    except IndexError:
        pass
    return False

def trigger_alert(event_type, confidence):
    global last_alert_time
    now = datetime.now()
    
    if (now - last_alert_time).total_seconds() > 5:
        payload = {
            "camera_id": CAMERA_ID,
            "event": event_type,
            "confidence": confidence,
            "timestamp": now.strftime("%Y-%m-%d %H:%M:%S")
        }
        alert_queue.put(payload)
        last_alert_time = now

cap = cv2.VideoCapture(0)

while cap.isOpened():
    success, frame = cap.read()
    if not success:
        break

    results = model(frame, verbose=False)
    status_text = "Status: Normal"
    color = (0, 255, 0) 

    for r in results:
        if r.keypoints is not None and len(r.keypoints.xy) > 0:
            keypoints = r.keypoints.xy[0].cpu().numpy() 
            
            if detect_fall(keypoints):
                status_text = "ALERT: FALL DETECTED!"
                color = (0, 0, 255) 
                trigger_alert("FALL", 0.95)
                
            elif detect_tremor(keypoints):
                status_text = "WARNING: TREMOR"
                color = (0, 165, 255) 
                trigger_alert("TREMOR", 0.80)

    annotated_frame = results[0].plot() 
    cv2.putText(annotated_frame, status_text, (20, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, color, 3)
    cv2.imshow("Fall detection", annotated_frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
