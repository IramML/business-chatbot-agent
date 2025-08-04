# Business Chatbot Agent

A multi-tool business assistant built with LangChain and FastAPI that handles product inquiries, business hours, and customer support escalation.

## Features

- **Product Search** - Find products by name, category, or description with real-time pricing and stock
- **Business Hours** - Check opening hours and current status
- **Human Escalation** - Route complex issues to human support with ticket tracking
- **Conversation Persistence** - Automatic conversation history storage
- **RESTful API** - Clean HTTP endpoints for easy integration

## Tech Stack

- **LangChain** - Agent framework with ReAct pattern
- **FastAPI** - High-performance async API
- **SQLAlchemy** - Database ORM with MariaDB support
- **OpenAI GPT-4o-mini** - Language model
- **MariaDB** - Conversation and business data storage
- **Docker** - Containerized database setup

## Quick Start

### Prerequisites

- Python 3.11+
- Docker & Docker Compose
- OpenAI API key

### Installation

1. Clone the repository:
```bash
git clone https://github.com/IramML/business-chatbot-agent.git
cd business-chatbot-agent
```

2. Create virtual environment:
```bash
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Set up environment variables:
```bash
cp .env.example .env
# Edit .env with your values:
# OPENAI_API_KEY=your_openai_api_key_here
# DB_URI=mysql+pymysql://chatbot_user:ChangeMe123!@localhost:3306/business_chatbot
```

5. Start the database:
```bash
docker-compose up -d
```

6. Run the application:
```bash
python main.py
```

The API will be available at `http://localhost:8000`

## Environment Variables

Create a `.env` file based on `.env.example`:

```env
OPENAI_API_KEY=your_openai_api_key_here
DB_URI=mysql+pymysql://chatbot_user:ChangeMe123!@localhost:3306/business_chatbot
```

## Database Setup

The project includes a MariaDB setup via Docker Compose:

```bash
# Start database
docker-compose up -d

# Stop database
docker-compose down

# View logs
docker-compose logs mariadb
```

The database will be automatically initialized with sample data from `setup_business_chatbot.sql`.

## API Usage

### Start a new conversation

```bash
curl -X POST "http://localhost:8000/api/v1/chat" \
  -H "Content-Type: application/json" \
  -d '{"message": "Hi! Are you open today?"}'
```

Response:
```json
{
  "response": "Hello! Yes, we are open today from 9:00 AM to 6:00 PM. How can I assist you?",
  "conversation_id": 1,
  "timestamp": "2024-01-15T10:30:00",
  "success": true
}
```

### Continue a conversation

```bash
curl -X POST "http://localhost:8000/api/v1/chat" \
  -H "Content-Type: application/json" \
  -d '{"message": "Do you have coffee?", "conversation_id": 1}'
```

### Get conversation history

```bash
curl "http://localhost:8000/api/v1/conversations/1"
```

## Available Tools

The agent has access to these tools:

- **ProductSearchTool** - Search products by keywords, returns pricing and stock information
- **BusinessHoursTool** - Check business hours for any day or current status
- **EscalateTool** - Escalate complex issues to human support with ticket creation

## Example Interactions

**Business Hours Inquiry:**
```
User: "Are you open on Sunday?"
Assistant: "We are closed on Sunday. Our regular hours are Monday-Friday 9:00 AM - 6:00 PM, Saturday 10:00 AM - 2:00 PM."
```

**Product Search:**
```
User: "Do you have any coffee?"
Assistant: "We have Specialty Coffee 250g for $120.00. It's an Arabica variety with medium roast, and we have 50 units in stock."
```

**Escalation:**
```
User: "I need to return a defective product"
Assistant: "Your request has been escalated to our support team (Ticket #15). A human representative will contact you within 24 hours."
```

## Database Schema

### Products Table
- Product information with pricing, stock, and categories

### Business Hours Table  
- Weekly schedule with opening/closing times

### Conversations Table
- Chat history and escalation tracking

## Development

### Customizing Prompts

Edit `app/business_chatbot_prompt.txt` to modify agent behavior and personality.

## Docker Deployment

The project includes MariaDB containerization. For full application deployment:

```bash
# Development
docker-compose up -d

# Production (add app service to docker-compose.yml)
docker-compose -f docker-compose.prod.yml up -d
```

## API Documentation

Visit `http://localhost:8000/docs` for interactive API documentation (Swagger UI).



## Support

For questions or issues, please open an issue on GitHub or contact [me@iramml.com](mailto:me@iramml.com).