# Full setup, architecture, and run guid
# AutoTrial.AI

**From molecule to mandate, faster.**  
An agentic co-pilot for **drug repurposing** and **trial design** on AWS.

- 🧠 **Bedrock AgentCore**: Plan → Tool → Refine loop (Claude 3 Sonnet by default)  
- 📚 **Amazon Q KB**: Regulatory retrieval (CFR/ICH-GCP) with citations  
- 💾 **S3 + Athena**: Versioned artifacts + learning curves across runs  
- 🔐 **Cognito (optional)**: Auth for multi-user workspaces  
- 🧰 **API Gateway + Lambda (FastAPI)**: Simple, serverless deployment

---

## Architecture

- **Frontend** (optional, Next.js) → shows Run Wizard, Agent Timeline, Dossier
- **Backend** FastAPI in Lambda (Mangum)
- **Bedrock** LLM invoke from `utils/bedrock_client.py`
- **AgentCore loop** in `utils/bedrock_agent.py`
- **Amazon Q KB** adapter in `utils/q_kb.py` (stub by default)
- **S3** stores: `plan.json`, `citations.json`, `agent.log.jsonl`, `dossier.html`
- **Athena** reads metrics (or you can wire Glue tables later)

---

## Quickstart (Local)

### Backend
```bash
cd backend
python -m venv .venv
```
### Windows PowerShell (if blocked): Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```bash
. .venv/Scripts/Activate.ps1   # Windows
# source .venv/bin/activate    # macOS/Linux
pip install -r requirements.txt
```
### Env (example)
```bash
setx AWS_REGION "us-east-1"
setx S3_BUCKET  "autotrial-ai-artifacts"
setx BEDROCK_MODEL_ID "anthropic.claude-3-sonnet-20240229-v1:0"
```
### Run
```bash
uvicorn app:app --reload --port 8000
```


### 🛠️ Tech Stack
```bash
Frontend: Next.js + TypeScript
Backend: FastAPI
AI: Modular agent (LLM-agnostic)
Storage: Local / S3 (future)
```
### 🚧 Roadmap

- AWS Bedrock integration
- User authentication
- Multi-agent collaboration
- Real clinical data connectors

# 👨‍💻 Author

Developed by Mrigank Jaiswal
