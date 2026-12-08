# Fall and tremor detection on Jetson Nano

Camera-based monitoring for elderly care rooms. A Jetson Nano runs YOLOv8-pose on a USB camera, looks at the body keypoints and raises an alert when someone falls or shows a hand tremor. Alerts are logged to MySQL and pushed over TCP to a nurse station.

## How it works

- **Pose:** YOLOv8n-pose gives 17 keypoints per frame.
- **Fall:** the nose drops below the hips, or the head falls more than 150 px within 15 frames.
- **Tremor:** the variance of each wrist's position over the last 30 frames falls inside a band typical of shaking, not of normal movement.
- **Alerts:** a background thread writes each event to `incident_logs` and sends it as JSON to `alert_server.py`, so a slow network never stalls the video loop. Repeated alerts are limited to one every 5 s.
- **Feedback table:** `ai_metrics` lets staff mark each alert as a true or false positive, to tune the thresholds with real data.

## Run

```
mysql -u root -p < schema.sql
pip install -r requirements.txt
python alert_server.py          # on the nurse station
python monitor.py               # on the Jetson
```

Set `TCP_IP` and the database credentials at the top of `monitor.py`.

## Next steps

- Tune the fall and tremor thresholds with the labeled alerts from `ai_metrics`
- Run the model with TensorRT for a higher frame rate on the Nano

## License

MIT
