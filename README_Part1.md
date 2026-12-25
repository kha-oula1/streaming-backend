<picture><source media="(prefers-color-scheme: dark)" srcset="https://nextwork.ai/static/nextwork-logo-paper.svg" /><img src="https://nextwork.ai/static/nextwork-logo-leather.svg" alt="NextWork" width="300" /></picture>

# Build Your First Azure Function

**Project Link:** [View Project](https://nextwork.ai/projects/ccc2cd70-bb67-5adc-8b63-eb6fd509d8bb)

**Author:** Khaoula Belhadj

---

## Introducing Today's Project!

In this project, Create a serverless streaming backend that scales automatically with Azure Functions.

### Key tools and concepts

The key tools I used include Azure Functions, Cosmos DB and Python 3.11

### Challenges and wins

This project took me approximately 45 min

### Project Reflection

I did this project today to learn how to configure azure fonctions

## Setting Up My Azure Environment

In this step :\
Create a Resource Group for your streaming backend\
Install Azure Functions Core Tools

![Setting Up My Azure Environment](https://nextwork.ai/courageous_silver_serene_goblin/uploads/ccc2cd70-bb67-5adc-8b63-eb6fd509d8bb_c9r4t6w1)

### Creating a Resource Group

I created a resource group named nexst work, It acts like a folder that groups all the resources needed for a project or application.

### Installing Azure Tools

I verified my tools by running :\
1\. Azure CLI: I ran az --version to check that Azure CLI was installed correctly.\
2\. Authentication: I used az login to connect to my Azure account.

## Building My First Azure Function

In this step, I'm creating a new Azure Functions project\
Write an HTTP trigger function for receiving messages\
Test the function locally

![Building My First Azure Function](https://nextwork.ai/courageous_silver_serene_goblin/uploads/ccc2cd70-bb67-5adc-8b63-eb6fd509d8bb_g6k9m1n4)

### Initializing the Project

streaming-backend/\
│\
├── host.json\
├── local.settings.json\
├── requirements.txt\
├── .gitignore\
└── .venv/

### Testing Locally

I tested my Azure Function locally using Azure Functions Core Tools. First, I started the function with func start. Then, I sent an HTTP request using Postman or a browser. The response showed a successful HTTP status code (200 OK) and the expected output. This confirms that the function was running correctly and processing requests as expected.

## Deploying to Azure

In this step, Create a Function App in Azure\
Deploy your function\
Test the live endpoint

![Deploying to Azure](https://nextwork.ai/courageous_silver_serene_goblin/uploads/ccc2cd70-bb67-5adc-8b63-eb6fd509d8bb_k2x6a8b3)

### Creating the Function App

I created a Function App . I also created a Storage Account.

### Testing the Live Endpoint

I verified my Azure Function by sending an HTTP request to its deployed health endpoint using \`curl.exe\`. The endpoint returned HTTP 200 OK with the response \`Healthy\`, confirming that the Function App was successfully deployed and was responding correctly in Azure.

## Adding Persistent Storage with Cosmos DB

Create a Cosmos DB account with serverless capacity\
Create a database and messages container\
Update your function to store and retrieve messages from Cosmos DB\
Test that messages persist across function restarts

![Adding Persistent Storage with Cosmos DB](https://nextwork.ai/courageous_silver_serene_goblin/uploads/ccc2cd70-bb67-5adc-8b63-eb6fd509d8bb_p4s7u9w2)

### Creating the Database

I created a Cosmos DB database named streamingdb with a container called message. The partition key \`/username\` helps organize and distribute the data efficiently based on usernames, improving query performance and scalability.

### Verifying Persistence

I verified that messages persisted in Cosmos DB by sending messages through my Azure Function and then checking the Cosmos DB container in the Azure Portal. I confirmed that the documents were successfully stored in the \`streamingdb\` database and could be retrieved with their corresponding usernames using the \`/username\` partition key.
