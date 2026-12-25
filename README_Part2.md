<picture><source media="(prefers-color-scheme: dark)" srcset="https://nextwork.ai/static/nextwork-logo-paper.svg" /><img src="https://nextwork.ai/static/nextwork-logo-leather.svg" alt="NextWork" width="300" /></picture>

# Build AI Chat Moderator with Gemini

**Project Link:** [View Project](https://nextwork.ai/projects/84aa216c-664e-5835-8477-c29b87d1ac74)

**Author:** Khaoula Belhadj

---

![](https://nextwork.ai/courageous_silver_serene_goblin/uploads/84aa216c-664e-5835-8477-c29b87d1ac74_cm1b4g8y)

## Introducing Today's Project!

In this project, I'm going to create a production-grade content moderation API that filters toxic messages from chats.

### Key tools and concepts

The key tools I used include Azure functions, Cosmos DB, and python

### Challenges and wins

This project took me approximately 55min

## Generating a Gemini API Key

In this step, I'm going to create a Gemini API key from Google AI Studio.\
Add the API key to your Azure Function App settings.\
Understand prompt engineering for content moderation.

![Generating a Gemini API Key](https://nextwork.ai/courageous_silver_serene_goblin/uploads/84aa216c-664e-5835-8477-c29b87d1ac74_cm1d6j2k)

### Creating the API key

I created my Gemini API key through Google AI Studio by generating a new API key. An API key is used to authenticate my application and securely connect to the Gemini API, allowing it to send requests and receive AI-generated responses.

### Configuring Azure with the API key

I added the Gemini API key to Azure through the Function App's Configuration → Application Settings section. Application Settings are used to store sensitive configuration values as environment variables, allowing the application to access the API key securely without hardcoding it in the source code.

## Creating the Violations Container

In this step, I'm going to create a violations container in Cosmos DB.\
Add Gemini API integration to your Function.\
Modify the POST /message endpoint to check messages before saving.

![Creating the Violations Container](https://nextwork.ai/courageous_silver_serene_goblin/uploads/84aa216c-664e-5835-8477-c29b87d1ac74_cm2b9q5r)

### Why separate violations from messages

I created a separate \`violations\` container in Cosmos DB to store messages or events that violate the defined rules. It is separate from the \`messages\` container because it allows us to distinguish normal messages from violations, making monitoring, analysis, and tracking security issues easier.

## Building the AI Moderation Code

![Building the AI Moderation Code](https://nextwork.ai/courageous_silver_serene_goblin/uploads/84aa216c-664e-5835-8477-c29b87d1ac74_cm2d1u7v)

### How the moderation logic works

My moderation code works by sending user messages to the Gemini API, which analyzes their content and identifies potentially inappropriate or harmful messages. If a violation is detected, the message is recorded in the \`violations\` container in Cosmos DB.\
The fail-open pattern means that if the AI moderation service is unavailable or an error occurs, the application continues processing the message instead of blocking it. This ensures service availability, although it may allow unmoderated messages through.

## Testing the Content Moderation System

In this step, I'm going to deploy the updated Function App.\
Test with toxic messages (should be blocked).\
Test with clean messages (should be saved).\
Review flagged messages in the violations container.

![Testing the Content Moderation System](https://nextwork.ai/courageous_silver_serene_goblin/uploads/84aa216c-664e-5835-8477-c29b87d1ac74_cm3b0z2a)

### Testing with toxic messages

I tested the content moderation by sending different types of messages, including normal and potentially inappropriate content, through my application. The AI analyzed each message and identified whether it was safe or violated the moderation rules. This shows that the Gemini API integration works correctly and that detected violations can be recorded separately in the Cosmos DB \`violations\` container.

## Reviewing Violations in Cosmos DB

![Reviewing Violations in Cosmos DB](https://nextwork.ai/courageous_silver_serene_goblin/uploads/84aa216c-664e-5835-8477-c29b87d1ac74_cm3d2b4c)

### Understanding violation metadata

I reviewed the violations stored in the Cosmos DB violations container. Each violation includes the message ID, username, message content, timestamp, violation category, confidence score, and reason for flagging the message.\
When a moderator reviews a violation, additional metadata is stored: the review status (approve or reject), moderator ID, moderator notes, and review timestamp.

## Building the Moderator Dashboard API

In this secret mission, I'm going to build a GET endpoint to list flagged violations.\
Add filtering by category, date range, and review status.\
Build a PATCH endpoint to approve or reject violations.\
Track moderator actions with audit logging.

![Building the Moderator Dashboard API](https://nextwork.ai/courageous_silver_serene_goblin/uploads/84aa216c-664e-5835-8477-c29b87d1ac74_smb2n4p8)

### Creating the GET /violations endpoint

I created the GET /api/violations endpoint using an HTTP GET trigger in Azure Functions. It retrieves reported violations from the Cosmos DB violations container.

The query parameters allow moderators to filter violations by category, such as toxic, spam, or harassment. If no category is provided, the endpoint returns all violations, sorted by timestamp in descending order (most recent first).

## Implementing Human-in-the-Loop Review

![Implementing Human-in-the-Loop Review](https://nextwork.ai/courageous_silver_serene_goblin/uploads/84aa216c-664e-5835-8477-c29b87d1ac74_smd4s6t0)

### How the review system works

The human-in-the-loop pattern allows moderators to review flagged messages before making a final decision.

I tested the review endpoint by sending a PATCH request with the violation ID, an action (approve or reject), and the moderator ID. The system updates the violation status and records the moderator ID, moderator notes, and review timestamp.

## Project Wrap-Up

keep up.
