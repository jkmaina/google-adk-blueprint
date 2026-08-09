# The Complete Google Agent ADK Blueprint
## Build 150+ Multimodal AI Agents with Google's Agent Development Kit, Gemini and Google Cloud
### By James Karanja Maina

<div align="center">
  <img src="https://m.media-amazon.com/images/I/715X-i6Re9L._SL1500_.jpg" alt="The Complete Google Agent ADK Blueprint Book Cover" width="300">
  
  **📚 [Get the Book on Amazon](https://www.amazon.com/Complete-Google-Agent-ADK-Blueprint-ebook/dp/B0FZ8R5CXN)**
</div>

This repository contains the source materials for "The Complete Google Agent ADK Blueprint"—a comprehensive guide to building advanced multimodal AI agents using Google's Agent Development Kit (ADK), Gemini models, and Google Cloud services.

> **Google ADK 2.6.3 baseline:** The root and chapter dependency files pin
> `google-adk==2.6.3`. Direct Google GenAI dependencies are constrained to
> `google-genai>=2.9,<3`, the compatibility range published for ADK 2.6.3.

## Book Overview

This book provides a comprehensive guide to building enterprise-grade AI agents using Google's Agent Development Kit (ADK) and related technologies. It covers the complete framework from basic concepts to advanced production deployments, with a focus on practical implementation and best practices.

The book is structured in three main parts:
- **Foundations**: Core concepts, architecture, and basic implementation
- **Intermediate Development**: Advanced features, optimization, and testing
- **Advanced & Production**: Enterprise deployment, integration, and specialized use cases

## Repository Structure

```
google-adk-blueprint/
├── chapter1/           # Hello World Agent - Basic ADK setup
├── chapter2/           # Stock Agents - Tools and state management
├── chapter3/           # Test Agent - Testing frameworks
├── chapter4/           # Workflow graphs - chains, fan-out/fan-in, bounded loops
├── chapter5/           # Multimodal Examples - Image, text, structured data
├── chapter6/           # Runner Examples - Session management and execution
├── chapter7/           # Advanced Agents - Search, code execution, documents
├── chapter8/           # Production Deployment - Docker, Kubernetes, MCP
├── chapter9/           # Agent-to-Agent Communication - A2A patterns
├── chapter10/          # E-commerce Integration - Shopping agents
├── verified_examples/  # Concise Google ADK 2.6.3 compatibility examples
├── requirements.txt    # Core dependencies
├── .env.example       # Configuration template
└── CHAPTER_TEST_RESULTS.md  # Comprehensive testing documentation
```

## Quick Start

### 1. Clone and Setup
```bash
git clone https://github.com/jkmaina/google-adk-blueprint.git
cd google-adk-blueprint
python3.12 -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 2. Configure Environment
```bash
cp .env.example .env
# Keep .env local and add your Google API key there; never commit it.
```

### 3. Run Your First Agent
```bash
cd chapter1/hello_world_agent
python -c "from agent import root_agent; print(f'Agent {root_agent.name} ready!')"
```

## Target Audience

This book is designed for:
- Software developers looking to build AI agents with Google technologies
- Enterprise architects designing AI systems
- Technical leaders evaluating agent frameworks
- AI/ML practitioners expanding into agent-based systems

## Prerequisites

Readers should have:
- Basic Python programming knowledge
- Familiarity with API concepts
- Understanding of fundamental AI/ML concepts
- Interest in building practical AI agent applications

## How to Use This Repository

### Chapter-by-Chapter Learning
Each chapter builds upon previous concepts:

1. **Chapter 1-3**: Start here for ADK fundamentals
2. **Chapter 4**: Learn agent orchestration patterns
3. **Chapter 5**: Explore multimodal capabilities
4. **Chapter 6-7**: Advanced features and integrations
5. **Chapter 8-10**: Production deployment and specialized use cases

### Compatibility Testing

Start with [`verified_examples/`](verified_examples/) for the focused Google
ADK 2.6.3 compatibility suite. CI compiles and imports these modules and checks
the installed ADK and GenAI versions without credentials. The end-to-end tests
make real Gemini requests, so CI runs them only on trusted pushes or manual
runs when its `GOOGLE_API_KEY` repository secret is configured.

[`CHAPTER_TEST_RESULTS.md`](CHAPTER_TEST_RESULTS.md) records the earlier,
book-wide chapter smoke-test results. It is historical context, not a claim
that every extended chapter scenario has been revalidated against ADK 2.6.3.

### Key Features Demonstrated

- **Basic Agents**: Simple conversational agents with Gemini models
- **Tool Integration**: Stock price fetching, web search, code execution
- **Workflow Graphs**: Sequential pipelines, parallel fan-out/fan-in, bounded cycles
- **Multimodal Processing**: Image analysis, document parsing, structured data extraction
- **Production Deployment**: Docker containers, Kubernetes orchestration
- **Enterprise Features**: Agent-to-agent communication, monitoring, security
- **E-commerce Integration**: Shopping agents with external API integration

## Dependencies

### Core Requirements
- Python 3.10+
- Google ADK 2.6.3
- Google GenAI 2.9 or newer, below 3.0

### Optional Dependencies
- Docker (for containerization examples)
- Kubernetes (for orchestration examples)
- Google Cloud SDK (for Vertex AI integration)

## Configuration

### Required Environment Variables
```bash
GOOGLE_API_KEY=your_google_api_key_here
GOOGLE_GENAI_USE_VERTEXAI=0  # Set to 1 for Vertex AI
GOOGLE_ADK_MODEL=gemini-3.5-flash
```

### Optional Configuration
```bash
GOOGLE_CLOUD_PROJECT=your-project-id
GOOGLE_CLOUD_LOCATION=us-central1
```

### Protect Credentials

- Copy `.env.example` to `.env`; never put a real key in `.env.example`, source
  files, test fixtures, screenshots, logs, issues, or pull requests.
- Prefer a managed secret store for deployments and repository secrets for CI.
  Grant only the permissions each example needs.
- If a credential is exposed, revoke and rotate it immediately, then remove it
  from both the current tree and Git history before publishing.
- Pull-request CI does not receive model credentials. Only the optional live
  step on trusted pushes or manual runs is given `GOOGLE_API_KEY`, and the
  workflow never prints it.

## Examples by Category

### 🤖 Basic Agents
- Hello World Agent (Chapter 1)
- Stock Price Agent (Chapter 2)
- Test Framework Agent (Chapter 3)

### 🔄 Orchestration Patterns
- Sequential Processing (Chapter 4)
- Parallel Execution (Chapter 4)
- Manager-Worker Pattern (Chapter 4)
- Loop Control (Chapter 4)

### 🎯 Multimodal Processing
- Job Posting Parser (Chapter 5)
- Email Analyzer (Chapter 5)
- Image Analysis (Chapter 5)

### 🚀 Production Ready
- Docker Deployment (Chapter 8)
- Kubernetes Orchestration (Chapter 8)
- MCP Server Integration (Chapter 8)

### 🌐 Advanced Integration
- Google Search Agent (Chapter 7)
- Code Execution Agent (Chapter 7)
- Document Processing Agent (Chapter 7)
- Agent-to-Agent Communication (Chapter 9)
- E-commerce Shopping Agent (Chapter 10)

## Contributing

This repository contains the source code for the book examples. For issues or improvements:

1. Check existing issues
2. Create detailed bug reports
3. Submit pull requests with clear descriptions

## Support

For questions about the book or examples:
- Review the [testing documentation](CHAPTER_TEST_RESULTS.md)
- Check individual chapter README files
- Ensure proper environment configuration

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## About the Author

**James Karanja Maina** is a software engineer and AI practitioner specializing in agent-based systems and Google Cloud technologies. He has extensive experience building production AI applications and contributing to open-source projects.

---

⭐ **Star this repository** if you find it helpful for your AI agent development journey!
