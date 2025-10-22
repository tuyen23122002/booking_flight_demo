# VA Booking Project

A virtual assistant for booking flights and related services for airlines and other travel industry businesses.

## Features

This project provides the following features:

- **Booking Flights**: Handles booking operations and workflow, including:
  - Booking round trip/one way flights
  - Booking for multiple passengers
  - Booking for specific seats
  - Paying for flights
- **Searching Flight Information**: Manages search-related queries and operations, including:
  - Searching for flights by route
  - Searching for flights by date
  - Searching for flights by flight number
  - Getting detailed flight information
- **QnA**: Handles general questions and information requests about booking flights, including:
  - Services
  - Regulations
  - Guidelines


## Running

1. Clone the repository:
```bash
git clone https://gitlab.ftech.ai/nlp/va/research/va-booking.git
cd va-booking
```

2. Copy the environment template and configure your settings:
```bash
cp template.env .env
```
Edit the `.env` file with your specific configuration:
- Set your `OPENAI_API_KEY`
- Configure other environment variables as needed

3. Install dependencies using Poetry:
```bash
poetry install
```

Alternatively, you can use pip with requirements.txt:
```bash
pip install -r requirements.txt
```

## Definition And Configuration
### Agent Configurations (`data/assistant/`)

Each agent has its own configuration file in JSON format:

1. **Booking Agent** (`BOOKING_AGENT.json`):
```json
{
    // Agent name
    "name": "BOOKING_AGENT", 

    // Agent class
    "class": "BookingAgent", 

    // Agent Container Class 
    "container": "AssistantContainer", 

    // Agent description
    "description": "BOOKING_AGENT: Nhân viên CSKH có chuyên môn chuyên hỗ trợ đặt vé máy bay",
    
    // System prompt template. Path to the template file or list of templates
    "system_prompt_template": "data/system_prompts/BOOKING.txt",

    // Memory
    "memory": {
        "type": "message_window",
        "max_messages": 20,
        "max_tokens": 4000
    }

    // Tools
    "tools": {}
    
    // Handoffs
    "handoffs": ["SEARCHING_AGENT"]
}
```
### App Configurations (`data/application.yaml`)

The main configuration file for the application is in YAML format:

```yaml
GENERAL:
  # Agent directory
  agent_dir: "data/assistant"

  # Model
  model: "gpt-4o"

  # Log directory
  log_dir: "logs"


COMPONENTS:
  # Define the master group
  MASTER_GROUP:
    # Group name
    name: "MANAGER"

    # Group class
    class: "HandoffGroupChat"

    # Group description
    description: "Group Manager: Quản lý các nhân viên CSKH và điều phối nhân viên CSKH phù hợp để hỗ trợ người dùng."
    
    # Define the Group proxy
    proxy: MANAGER_PROXY

    # Define the Group master
    master: MANAGER_MASTER

    # Define the Group participants
    participants:
        - BOOKING_AGENT
        - QA_AGENT
        - SEARCHING_AGENT
 
  # Define the participant groups
  PARTICIPANT_GROUPS: []
``` 

1. `application.yaml`: Main system configuration
   - General settings (model, logging)
   - Component structure
   - Agent group definitions

2. Agent JSON files:
   - Agent class and container type
   - System prompt templates
   - Memory settings
   - Available tools and handoff configurations

## Running the Demo

To start the interactive demo conversation:

```bash
python console.py
```

## Docker Deployment

Build and run using Docker:

```bash
docker-compose up --build
```
