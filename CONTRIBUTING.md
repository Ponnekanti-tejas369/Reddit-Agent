# Contributing to Reddit User Persona Agent (RUPA)

🎉 Thank you for your interest in contributing to RUPA! We welcome contributions from the community.

## 🚀 Getting Started

### Prerequisites
- Python 3.8 or higher
- Git
- API keys for OpenAI, Pinecone, and Apify

### Development Setup

1. **Fork the repository**
   ```bash
   git clone https://github.com/yourusername/rupa-agent.git
   cd rupa-agent
   ```

2. **Create a virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**
   ```bash
   cp .env.example .env
   # Edit .env with your API keys
   ```

## 📝 How to Contribute

### Reporting Bugs
- Use the GitHub issue tracker
- Include detailed steps to reproduce
- Provide system information and error messages

### Suggesting Features
- Open an issue with the "enhancement" label
- Describe the feature and its benefits
- Include mockups or examples if applicable

### Code Contributions

1. **Create a feature branch**
   ```bash
   git checkout -b feature/your-feature-name
   ```

2. **Make your changes**
   - Follow the existing code style
   - Add tests for new functionality
   - Update documentation as needed

3. **Test your changes**
   ```bash
   python -m pytest
   python -m black .
   python -m flake8
   ```

4. **Commit and push**
   ```bash
   git add .
   git commit -m "feat: add your feature description"
   git push origin feature/your-feature-name
   ```

5. **Create a Pull Request**
   - Use a descriptive title
   - Include a detailed description
   - Reference any related issues

## 📋 Code Style Guidelines

- Follow PEP 8 style guide
- Use Black for code formatting
- Add type hints where appropriate
- Write descriptive commit messages
- Include docstrings for functions and classes

## 🧪 Testing

- Write unit tests for new features
- Ensure all tests pass before submitting
- Test both CLI and API modes

## 📚 Documentation

- Update README.md for user-facing changes
- Add docstrings to new functions
- Update API documentation if needed

## 🤝 Code of Conduct

Be respectful, inclusive, and constructive in all interactions.

## ❓ Questions?

Feel free to open an issue for questions or join our discussions!