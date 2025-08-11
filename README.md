<div align="center">

# 🎭 Reddit User Persona Agent (RUPA)

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.104+-green.svg)](https://fastapi.tiangolo.com)
[![OpenAI](https://img.shields.io/badge/OpenAI-GPT--4-orange.svg)](https://openai.com)
[![Apify](https://img.shields.io/badge/Apify-Reddit%20Scraper-red.svg)](https://apify.com)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Contributions Welcome](https://img.shields.io/badge/Contributions-Welcome-brightgreen.svg)](CONTRIBUTING.md)

**🚀 An intelligent AI agent that analyzes Reddit user profiles to generate comprehensive, data-driven persona profiles**

[Features](#-features) • [Quick Start](#-quick-start) • [Installation](#-installation) • [Configuration](#-configuration) • [Usage](#-usage) • [API Reference](#-api-reference)

</div>

---

## 🔌 API Reference

### REST API Endpoints

When running in API mode (`./rupa.sh api`), the following endpoints are available:

#### `POST /api/generate`

Generate a persona from a Reddit URL.

**Request Body:**
```json
{
  "reddit_url": "https://www.reddit.com/user/username",
  "output_format": "markdown"  // or "json"
}
```

**Response:**
```json
{
  "persona": { /* persona object */ },
  "output": "formatted persona text",
  "text_file_url": "/download/persona_username_timestamp.txt",
  "confidence_score": 0.85,
  "processing_time": 45.2
}
```

#### `GET /`

Web interface for interactive persona generation.

#### `GET /health`

Health check endpoint.

---

## 📁 Project Structure

```
rupa-agent/
├── 📄 README.md                 # This file
├── 📄 requirements.txt          # Python dependencies
├── 📄 pyproject.toml           # Project configuration
├── 📄 .env.example             # Environment variables template
├── 🚀 main.py                  # CLI entry point
├── 🌐 api.py                   # FastAPI web server
├── 📁 config/
│   ├── 📄 agent_config.yaml    # Agent configuration
│   ├── 📁 prompts/             # LLM prompt templates
│   └── 📁 schemas/             # Data validation schemas
├── 📁 src/
│   ├── 📁 agent/               # Core agent logic
│   ├── 📁 analyzers/           # Analysis modules (LLM, sentiment, topic)
│   ├── 📁 api/                 # API routes and models
│   ├── 📁 collectors/          # Data collection (Apify, Reddit)
│   ├── 📁 generators/          # Output generation and formatting
│   ├── 📁 processors/          # Text processing and embeddings
│   ├── 📁 storage/             # Data storage and caching
│   └── 📁 utils/               # Utilities (config, logging, exceptions)
├── 📁 data/
│   ├── 📁 logs/                # Application logs
│   └── 📁 personas/            # Generated persona files
├── 📁 static/                  # Web interface assets
└── 📁 templates/               # HTML templates
```

---

## 🔧 Troubleshooting

### Common Issues

#### ❌ **"OpenAI API key not found"**
- Ensure your `.env` file contains `OPENAI_API_KEY=your_key_here`
- Verify the API key is valid at [OpenAI Platform](https://platform.openai.com/api-keys)

#### ❌ **"Apify actor failed"**
- Check your `APIFY_API_TOKEN` in `.env`
- Verify the actor ID `harshmaur/reddit-scraper-pro` is accessible
- Ensure you have sufficient Apify credits

#### ❌ **"No data found for Reddit URL"**
- Verify the Reddit URL is accessible and public
- Check if the user/subreddit has sufficient content
- Try a different Reddit URL

#### ❌ **"Module not found" errors**
- Ensure you're in the correct directory: `cd rupa-agent`
- Activate your virtual environment: `source venv/bin/activate`
- Reinstall dependencies: `pip install -r requirements.txt`

### Debug Mode

Enable debug logging by setting in your `.env`:
```env
LOG_LEVEL=DEBUG
```

Check logs in `data/logs/rupa_agent.log` for detailed error information.

### Getting Help

- 📖 Check the [Issues](https://github.com/yourusername/rupa-agent/issues) page
- 💬 Start a [Discussion](https://github.com/yourusername/rupa-agent/discussions)
- 📧 Contact the maintainers

---

## 🤝 Contributing

We welcome contributions! Here's how you can help:

### 🐛 **Bug Reports**
1. Check existing [issues](https://github.com/yourusername/rupa-agent/issues)
2. Create a new issue with:
   - Clear description of the problem
   - Steps to reproduce
   - Expected vs actual behavior
   - Environment details (OS, Python version, etc.)

### ✨ **Feature Requests**
1. Check [discussions](https://github.com/yourusername/rupa-agent/discussions) for existing requests
2. Create a new discussion with:
   - Clear description of the feature
   - Use cases and benefits
   - Possible implementation approach

### 🔧 **Code Contributions**
1. Fork the repository
2. Create a feature branch: `git checkout -b feature/amazing-feature`
3. Make your changes
4. Add tests if applicable
5. Ensure code follows the existing style
6. Commit your changes: `git commit -m 'Add amazing feature'`
7. Push to the branch: `git push origin feature/amazing-feature`
8. Open a Pull Request

### 📋 **Development Setup**
```bash
# Clone your fork
git clone https://github.com/yourusername/rupa-agent.git
cd rupa-agent

# Create development environment
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Install development dependencies
pip install pytest black flake8 mypy

# Run tests
pytest

# Format code
black .

# Lint code
flake8 .
```

---

## 📜 License

This project is licensed under the **MIT License** - see the [LICENSE](LICENSE) file for details.

```
MIT License

Copyright (c) 2024 RUPA Contributors

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

---

## 🙏 Acknowledgments

- **[OpenAI](https://openai.com)** for providing the GPT models that power the analysis
- **[Apify](https://apify.com)** for robust Reddit data collection capabilities
- **[FastAPI](https://fastapi.tiangolo.com)** for the excellent web framework
- **[Pinecone](https://pinecone.io)** for vector database capabilities
- **Reddit Community** for providing the data that makes this analysis possible

---

<div align="center">

### 🌟 **Star this repository if you find it useful!** 🌟

**Made with ❤️ by the RUPA team**

[⬆️ Back to Top](#-reddit-user-persona-agent-rupa)

</div>

## 🌟 Features

<table>
<tr>
<td width="50%">

### 🔍 **Data Collection & Processing**
- 📊 **Apify Integration**: Robust Reddit data scraping
- 🧹 **Smart Preprocessing**: LLM-powered content cleaning
- 🔒 **Data Validation**: Quality assurance and error handling
- 📈 **Scalable Architecture**: Handle large datasets efficiently

</td>
<td width="50%">

### 🧠 **Advanced Analysis**
- 💭 **Sentiment Analysis**: Emotional tone detection
- 🏷️ **Topic Modeling**: Interest and expertise identification
- 🎯 **Personality Profiling**: AI-powered behavioral analysis
- 📝 **Citation Support**: Evidence-based insights

</td>
</tr>
<tr>
<td width="50%">

### 🎨 **Output & Formats**
- 📄 **Multiple Formats**: JSON, Markdown, and Text
- 🌐 **Web Interface**: Beautiful, responsive UI
- 📊 **Confidence Scoring**: Data quality indicators
- 💾 **Export Options**: Download and save results

</td>
<td width="50%">

### ⚡ **Performance & Reliability**
- 🔄 **Retry Logic**: Robust error handling
- 📊 **Quality Assessment**: Data validation metrics
- 🚀 **Fast Processing**: Optimized analysis pipeline
- 🔧 **Configurable**: Customizable settings

</td>
</tr>
</table>

---

## 🚀 Quick Start

```bash
# 1. Clone the repository
git clone https://github.com/yourusername/rupa-agent.git
cd rupa-agent

# 2. Install dependencies
pip install -r requirements.txt

# 3. Set up environment variables
cp .env.example .env
# Edit .env with your API keys (see Configuration section)

# 4. Run the web interface
./rupa.sh api
# Visit http://localhost:8000

# OR run CLI mode
./rupa.sh cli --url "https://www.reddit.com/user/username"
```

---

## 📦 Installation

### Prerequisites

- **Python 3.8+** 🐍
- **OpenAI API Key** 🔑
- **Apify Account & Token** 🕷️
- **Pinecone Account** (Optional) 📌

### Step-by-Step Setup

1. **Clone the Repository**
   ```bash
   git clone https://github.com/yourusername/rupa-agent.git
   cd rupa-agent
   ```

2. **Create Virtual Environment** (Recommended)
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Environment Configuration**
   ```bash
   cp .env.example .env
   ```

---

## ⚙️ Configuration

### 🔑 Required API Keys

Edit your `.env` file with the following credentials:

#### 🤖 OpenAI Configuration
```env
OPENAI_API_KEY=your_openai_api_key_here
OPENAI_API_BASE=https://api.openai.com/v1
```

> 📝 **Get your OpenAI API key**: [OpenAI Platform](https://platform.openai.com/api-keys)

#### 🕷️ Apify Configuration
```env
APIFY_API_TOKEN=your_apify_api_token_here
APIFY_ACTOR_ID=harshmaur/reddit-scraper-pro
```

> 📝 **Setup Apify**:
> 1. Create account at [Apify.com](https://apify.com)
> 2. Get your API token from [Apify Console](https://console.apify.com/account/integrations)
> 3. The actor `harshmaur/reddit-scraper-pro` is used for Reddit data collection

#### 📌 Pinecone Configuration (Optional)
```env
PINECONE_API_KEY=your_pinecone_api_key_here
PINECONE_ENVIRONMENT=us-east-1
PINECONE_INDEX_NAME=redditagent
```

> 📝 **Setup Pinecone**: [Pinecone.io](https://pinecone.io) for vector storage (optional feature)

### 🎛️ Application Settings

```env
# FastAPI Settings
API_HOST=0.0.0.0
API_PORT=8000

# Agent Settings
AGENT_NAME=RUPA
AGENT_ENV=development

# Logging
LOG_LEVEL=INFO
LOG_DIR=./data/logs
```

### 📋 Configuration File

Customize analysis behavior in `config/agent_config.yaml`:

```yaml
llm:
  model: "gpt-4"
  temperature: 0.3
  max_tokens: 4000

data_collection:
  max_posts: 50
  max_comments: 100
  include_nsfw: false

analysis:
  sentiment_threshold: 0.1
  topic_min_frequency: 3
  confidence_threshold: 0.7
```

---

## 🎯 Usage

### 🌐 Web Interface (Recommended)

1. **Start the Web Server**
   ```bash
   ./rupa.sh api
   ```

2. **Open Your Browser**
   - Navigate to `http://localhost:8000`
   - Enter a Reddit URL (user profile, subreddit, or post)
   - Select output format (Markdown/JSON)
   - Click "Generate Persona"

3. **Download Results**
   - View results in the browser
   - Download as `.md`, `.json`, or `.txt` files

### 💻 Command Line Interface

```bash
# Basic usage
./rupa.sh cli --url "https://www.reddit.com/user/username"

# Specify output format
./rupa.sh cli --url "https://www.reddit.com/user/username" --format json

# Custom configuration
./rupa.sh cli --url "https://www.reddit.com/user/username" --config custom_config.yaml
```

### 🔗 Supported Reddit URLs

- **User Profiles**: `https://www.reddit.com/user/username`
- **Subreddits**: `https://www.reddit.com/r/subreddit`
- **Posts**: `https://www.reddit.com/r/subreddit/comments/post_id/`

---

## 📊 Output Examples

RUPA generates comprehensive persona profiles including:

### 📋 **Executive Summary**
- High-level personality overview
- Key behavioral patterns
- Primary interests and expertise

### 🧠 **Detailed Analysis**
- **Personality Profile**: MBTI-style traits and characteristics
- **Communication Style**: Tone, formality, engagement patterns
- **Interests & Expertise**: Topics, hobbies, professional areas
- **Behavioral Patterns**: Activity timing, interaction preferences
- **Sentiment Analysis**: Emotional tendencies and mood patterns

### 📈 **Quality Metrics**
- **Confidence Score**: Analysis reliability (0.0-1.0)
- **Data Quality**: Input data assessment
- **Evidence Sources**: Citations from original content
- **Analysis Limitations**: Transparency about constraints

### 💾 **Export Formats**
- **Markdown**: Human-readable, formatted output
- **JSON**: Structured data for programmatic use
- **Text**: Plain text for simple consumption

---