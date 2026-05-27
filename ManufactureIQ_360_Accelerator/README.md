
# ManufactureIQ 360 Accelerator

Enterprise Manufacturing Intelligence Accelerator built using Streamlit and Databricks-ready architecture.

## Features
- Executive Dashboard
- Predictive Maintenance
- Quality Analytics
- OEE Monitoring
- AI Copilot
- System Monitoring

## Project Structure
```
ManufactureIQ_360_Accelerator/
│
├── app.py
├── requirements.txt
├── data/
│   └── demo/
├── src/
│   ├── ui_helpers.py
│   ├── db/
│   │   └── connector.py
│   └── pages/
│       ├── executive_dashboard.py
│       ├── predictive_maintenance.py
│       ├── quality_analytics.py
│       ├── oee_monitoring.py
│       ├── ai_copilot.py
│       └── monitoring.py
```

## Run Locally
```bash
pip install -r requirements.txt
streamlit run app.py
```

## Databricks Deployment
This accelerator is structured for Databricks Apps / Streamlit deployment.
