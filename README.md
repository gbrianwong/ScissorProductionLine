# Scissor Production Line

Simulation of a steel scissor line with molded rubber grips.

| Part | Made by | Notes |
|---|---|---|
| Upper blade | Forge | One piece, finger hole included |
| Lower blade | Forge | One piece, finger hole included |
| Pivot bolt | Turn | Joins the two blades |
| Rubber grip | Mold | Molded grip for the finger holes (one part = the grip set) |

Flow: make -> QC -> bin -> assembly -> final QC -> packaging -> shipped.

## Defect detection

Needs Python 3.12 or older (pinned PyTorch).

    cd defect_detection
    pip install -r requirements.txt
    python pipelines/train_pipeline.py  
    cd ..
    python hmi.py
```python pipelines/train_pipeline.py``` is optional as model.pt is already in the folder "defect_detection/artifacts"
## Temperature Monitoring (Optional)

1. Install Docker
2. In a terminal, run:
   ```
   pip install influxdb-client
   ```
3. Then run:
   ```
   cd e10
   docker compose up -d
   ```
4. Open http://localhost:3000 and log in with admin / admin. You can skip the password change.
5. Go to Connections → Data sources → Add data source → InfluxDB and enter:
   ```
    Query Language: Flux
    URL: http://influxdb:8086
    Organization: lecture
    Token: my-super-secret-token
    Default Bucket: factory
    ```
    Click Save & test. It should say it found the bucket.
6. Go to Dashboards → New dashboard → Add visualization, pick the InfluxDB source, and paste:
    ```
    from(bucket: "factory")
      |> range(start: -5m)
      |> filter(fn: (r) => r._measurement == "machine" and r._field == "temperature")
      |> filter(fn: (r) => r.line == "A")
    ```
    Hit refresh after
