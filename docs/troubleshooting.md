# Troubleshooting — AutoTrial.AI

---

## Issue: Bedrock link shows DNS error
**Cause**
- Bedrock is not enabled yet

**Fix**
- Click shows "Work in Progress" page
- AWS integration planned as future enhancement

---

## Issue: Dossier HTML not found
**Cause**
- Agent run not completed
- HTML not generated yet

**Fix**
- Ensure agent run succeeded
- Check backend logs
- Confirm `LOCAL_MODE=true`

---

## Issue: 404 favicon.ico
**Cause**
- Missing favicon

**Fix**
- Safe to ignore
- Or add `/public/favicon.ico`

---

## Issue: Invalid AWS Token
**Cause**
- AWS credentials misconfigured

**Fix**
- Disable AWS
- Run fully in local mode

---

## Logs Location
- Backend logs printed in terminal
- Frontend errors in browser console
