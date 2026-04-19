Autonomous Support Agent-  Ksolves Agentic AI Hackathon 2026  Submission

Overview
The Autonomous Support Agent is a production-grade agentic system designed to handle complex customer service tickets. It utilizes a Stateful ReAct (Reason + Act) Loop that integrates machine learning for intent classification with a deterministic business-logic engine to ensure safe and reliable resolutions.

Core Architecture
The agent operates as a state machine, ensuring that every action is backed by data and reasoning:
1. Hybrid Intelligence: A custom Logistic Regression model classifies ticket intent. If the confidence score is below 60%, the system automatically falls back to a rule-based classifier.
2. State Management: The main.py loop maintains a persistent state, allowing the agent to "remember" extracted order IDs and fetched customer data across steps.
3. Fault Tolerance: Every data retrieval tool is wrapped in a retry mechanism to handle simulated 10% network failure rates.
4. Auditability: Every "thought," tool call, and decision is logged to audit_log.json for full transparency.

Engineering Depth & Resilience
1. Idempotency: The issue_refund tool checks the database state before execution to prevent duplicate payouts.
2. Intelligent Escalation: Any refund exceeding $200 or involving "exception" notes is autonomously escalated to a human lead with a summary of the agent's findings.
3. Retry Logic: Implemented with_retry in read_tools.py to gracefully handle tool timeouts without crashing the agent.
4. ML Pipeline: Includes a standalone training script (train_model.py) to ensure the classification model is reproducible.

Repo Structure
shopwave-agent/
├── data/                # Provided datasets (Orders, Customers, Tickets)
├── models/              # Serialized ML artifacts (model.pkl, vectorizer.pkl)
├── tools/
│   ├── action_tools.py  # Write actions (Refund, Escalate, Reply)
│   ├── read_tools.py    # Read actions with Retry logic
│   └── validation.py    # Business rules & classification logic
├── utils/
│   └── logger.py        # Audit log generator
├── main.py              # Central ReAct Loop & Agent Orchestrator
├── train_model.py       # ML training pipeline
├── audit_log.json       # Traceability & reasoning logs
├── requirements.txt     # Project dependencies
└── README.md            # Project documentation


Setup & Run
1. Install dependencies: pip install -r requirements.txt
2. Train the model: python train_model.py
3. Run the agent: python main.py
4. View logs: Check audit_log.json for the full execution trace.

Possible Improvements
Future upgrades could include:
1. Confidence-based ML routing (instead of fallback ML)
2. Weighted scoring decision engine
3. Human-in-the-loop escalation system
4. LLM-based ticket summarization
5. Real-time API integration
6. Event queue (Kafka-style architecture)

Tech Concepts Used
1. Rule-based systems
2. Machine Learning classification (fallback logic)
3. Decision trees (implicit via rules)
4. Microservice-style data fetching simulation
5. Event-driven workflow logging
6. Explainable AI principles

SYSTEM ARCHITECTURE
Ticket Input
     ↓
Rule-Based Pre-Classification
     ↓
ML Classification (fallback supported)
     ↓
Order ID Extraction
     ↓
Data Fetch Layer
  ├── Order Service
  ├── Customer Service
  └── Product Service
     ↓
Decision Engine
  ├── Policy Rules
  ├── Business Logic
  ├── Risk Evaluation
  └── Priority Handling
     ↓
Final Action Output