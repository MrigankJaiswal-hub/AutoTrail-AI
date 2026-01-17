# Infra deployment instructions

# Infrastructure — AutoTrial.AI

---

## Local Deployment

### Backend
```bash
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
uvicorn app:app --reload --port 8000
