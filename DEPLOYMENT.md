# 🚀 Deployment Guide

## Quick Start for New Users

### 1. Clone and Setup
```bash
git clone <your-repo-url>
cd rupa-agent
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Configure Environment
```bash
cp .env.example .env
```

Edit `.env` with your API credentials:
- **OpenAI API Key**: Get from https://platform.openai.com/api-keys
- **Pinecone API Key**: Get from https://app.pinecone.io/
- **Apify Token & Actor ID**: Get from https://console.apify.com/

### 3. Run the Application

**CLI Mode:**
```bash
python main.py --username <reddit_username>
```

**API Mode:**
```bash
python api.py
# Or use the convenience script:
./rupa.sh api
```

**Web Interface:**
```bash
python api.py
# Open http://localhost:8000 in your browser
```

## 🔧 Production Deployment

### Docker (Recommended)
```bash
# Build image
docker build -t rupa-agent .

# Run container
docker run -p 8000:8000 --env-file .env rupa-agent
```

### Cloud Platforms

**Heroku:**
```bash
heroku create your-app-name
heroku config:set OPENAI_API_KEY=your_key
heroku config:set PINECONE_API_KEY=your_key
heroku config:set APIFY_TOKEN=your_token
git push heroku main
```

**Railway/Render:**
- Connect your GitHub repository
- Set environment variables in the dashboard
- Deploy automatically

## 📊 Monitoring

- Logs are stored in `data/logs/`
- Generated personas in `data/personas/`
- API health check: `GET /health`

## 🔒 Security Notes

- Never commit `.env` files
- Use environment variables for all secrets
- Regularly rotate API keys
- Monitor usage and costs

## 🆘 Troubleshooting

See [README.md](README.md#-troubleshooting) for common issues and solutions.