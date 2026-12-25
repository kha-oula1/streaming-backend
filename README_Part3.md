<picture><source media="(prefers-color-scheme: dark)" srcset="https://nextwork.ai/static/nextwork-logo-paper.svg" /><img src="https://nextwork.ai/static/nextwork-logo-leather.svg" alt="NextWork" width="300" /></picture>

# GitHub to Azure DevOps Pipeline

**Project Link:** [View Project](https://nextwork.ai/projects/c6eedcc9-e828-5020-a0f6-65b1ee7d11b1)

**Author:** Khaoula Belhadj

---

## Introducing Today's Project!

An Azure DevOps project connected to my GitHub repository

### Key tools and concepts

The key tools I used include Microsoft Azure, Azure Functions, Azure Cosmos DB, Azure DevOps, Git, GitHub, Python, pytest, and Black. Key concepts I learnt include CI/CD automation, continuous integration, automated testing, code quality gates, cloud deployment, staging and production environments, health checks, and pipeline monitoring.

### Challenges and wins

This project took me approximately 2h 1min

## Configuring the Self-Hosted Agent

Create an Azure DevOps project\
Push your code to GitHub\
Create staging and production Function Apps\
Configure environment variables for each stage

![Configuring the Self-Hosted Agent](https://nextwork.ai/courageous_silver_serene_goblin/uploads/c6eedcc9-e828-5020-a0f6-65b1ee7d11b1_h5j9w4m1)

### How self-hosted agents work

I configured my self-hosted agent by registering it with my Azure DevOps organization using a Personal Access Token (PAT). A self-hosted agent runs Azure DevOps pipelines on a machine that I manage, such as my local computer, instead of using Microsoft-hosted agents in the cloud.

It executes pipeline tasks, runs scripts, builds applications, and manages deployments using the tools and environment installed on that machine. This gives me more control over the execution environment and installed dependencies.

## Creating Staging and Production Environments

I created two Function Apps: staging for testing new features, validating code changes, and detecting bugs before release, and production for running the stable application used by end users.

I configured environment variables separately for each environment so that each Function App uses its own settings, such as Cosmos DB connection strings, Gemini API keys, and other configuration values.

![Creating Staging and Production Environments](https://nextwork.ai/courageous_silver_serene_goblin/uploads/c6eedcc9-e828-5020-a0f6-65b1ee7d11b1_b6k1y9f4)

## Building the Multi-Stage Pipeline

In this step, I'm going to create the azure-pipelines.yml file and Configure multi-stage deployment

![Building the Multi-Stage Pipeline](https://nextwork.ai/courageous_silver_serene_goblin/uploads/c6eedcc9-e828-5020-a0f6-65b1ee7d11b1_w8k4n1v6)

### Understanding the four pipeline stages

My pipeline has four stages. Build installs the required dependencies, checks the Python code, runs unit tests, and prepares the application package. DeployStaging deploys the application to the staging Azure Function App so I can test the new version without affecting production. IntegrationTests verifies that the API endpoints work correctly and that the application integrates properly with services such as Cosmos DB. Finally, DeployProduction deploys the validated version to the production Azure Function App, making it available to end users. This pipeline ensures that every version is built, tested, and validated before being released to production.

### Configuring service connections and environments

A service connection allows Azure DevOps to securely authenticate with my Azure account and access the resources needed to deploy the application, without storing credentials directly in the pipeline code. Environments help organize deployments by separating staging and production, tracking deployment history, and defining approval checks before releasing a new version. This provides better security, control, traceability, and reliability throughout the CI/CD process.

## Running the CI/CD Pipeline

In this step, I'm going to create the pipeline in Azure DevOps,\
Watch the build and staging deployment,\
Verify production is live.

![Running the CI/CD Pipeline](https://nextwork.ai/courageous_silver_serene_goblin/uploads/c6eedcc9-e828-5020-a0f6-65b1ee7d11b1_x9k3m7p1)

### Watching the pipeline progress

My pipeline is progressing through four stages: \*\*Build and Test, Deploy to Staging, Integration Tests, and Deploy to Production.\*\*

The Build stage installs the Python dependencies and runs unit tests using pytest to verify the application. The staging deployment publishes the Azure Functions application to the staging environment. The Integration Tests stage checks the staging health endpoint to confirm that the application is running correctly. Finally, the production deployment publishes the application to the production Function App and verifies its health endpoint. This process helps ensure that the application is tested in staging before being released to production.

## Verifying Production Deployment

I verified production by checking the \`/api/health\` endpoint of my Azure Function App using an HTTP GET request. The health endpoint returned \*\*HTTP 200 OK\*\* with the response \`{"status":"healthy","service":"streaming-backend"}\`. This confirmed that the production application was running and responding correctly after deployment. CI/CD pipelines save time because they automate testing and deployment, reduce manual errors, and ensure faster and more reliable software releases.

![Verifying Production Deployment](https://nextwork.ai/courageous_silver_serene_goblin/uploads/c6eedcc9-e828-5020-a0f6-65b1ee7d11b1_q6y1f9d3)

## Adding Code Quality Gates

In this secret mission, I'm adding a Code Quality stage to your pipeline\
Run flake8 to catch Python errors and style issues\
Run black to enforce consistent code formatting\
Test the quality gate by intentionally breaking the rules

![Adding Code Quality Gates](https://nextwork.ai/courageous_silver_serene_goblin/uploads/c6eedcc9-e828-5020-a0f6-65b1ee7d11b1_n7p3k8v2)

### How code quality gates improve the pipeline

My pipeline now has five stages. The \*\*Code Quality\*\* stage catches formatting issues and coding inconsistencies using Black before the application is built and deployed. This means poorly formatted code is detected early and cannot proceed through the pipeline until the issues are fixed. These quality gates improve code consistency, reduce errors, make maintenance easier, and prevent low-quality code from reaching staging or production.

## Project Wrap-Up

I did this project today to learn how to build, test, deploy, and monitor a Python serverless application on Azure using an automated CI/CD pipeline. I also learnt how to use a self-hosted Azure DevOps agent and configure deployment to separate staging and production environments.

Another skill I want to learn is advanced Kubernetes and container orchestration, especially how to integrate Docker and Kubernetes into CI/CD pipelines for scalable cloud applications.
