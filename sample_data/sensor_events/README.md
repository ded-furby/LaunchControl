# Sensor Display Events

Drop neutral sensor display event JSON files into this folder.

These files are for display and matrix status only.

Example schema:

```json
{
  "source_name": "example_sensor_display_source",
  "created_time_sec": 0.0,
  "display_note": "Example display events loaded.",
  "measurements": [
    {
      "event_id": "measurement-001",
      "time_sec": 0.5,
      "sensor_source": "example",
      "range_bin": 42,
      "doppler_bin": 7,
      "azimuth_bin": 15,
      "elevation_bin": 3,
      "signal_quality": 0.72,
      "display_note": "Example measurement display record."
    }
  ],
  "tracks": [
    {
      "event_id": "track-display-001",
      "time_sec": 1.0,
      "sensor_source": "example",
      "track_id": "track-001",
      "confidence": 0.86,
      "classification_label": "training_object",
      "review_state": "review",
      "local_x": 1250.0,
      "local_y": 420.0,
      "local_z": 180.0,
      "velocity_x": -210.0,
      "velocity_y": 12.0,
      "velocity_z": -8.0,
      "display_note": "Example track display record."
    }
  ]
}
```
