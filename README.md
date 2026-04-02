# Study Buddy Social Connect API

This service powers:
- social feed posts
- comments, likes, shares
- follow and subscribe
- reels and stories
- calls and meetings scheduling

## Run (local)

```powershell
python -m uvicorn app.main:app --host 127.0.0.1 --port 8108 --reload
```

## Health

`GET /health`
