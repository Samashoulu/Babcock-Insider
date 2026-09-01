# Babcock Insider — Cloud Deployment

![AWS EC2](https://img.shields.io/badge/AWS-EC2-orange?logo=amazon-aws&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-Containerized-blue?logo=docker&logoColor=white)
![Nginx](https://img.shields.io/badge/Nginx-Reverse%20Proxy-green?logo=nginx&logoColor=white)
![Python](https://img.shields.io/badge/Python-3.11-3776AB?logo=python&logoColor=white)
![LangChain](https://img.shields.io/badge/LangChain-Framework-121011?logo=chainlink)

> Deploying a Retrieval-Augmented Generation (RAG) application to AWS using Docker, EC2, and Nginx.

---

## Overview

**Babcock Insider** is a Retrieval-Augmented Generation (RAG) application designed to help students query official Babcock University handbook documents. 

This repository documents the production deployment workflow—transitioning the application from a local Streamlit setup to a containerized, cloud-hosted architecture on AWS EC2, secured behind an Nginx reverse proxy.

---

## Architecture

```text
                 User
                   │
                   ▼
            Public Internet
                   │
                   ▼
        AWS Security Group (Ports 80, 22)
                   │
                   ▼
         AWS EC2 (Ubuntu 22.04)
                   │
                   ▼
            Nginx Reverse Proxy (Port 80)
                   │
                   ▼
         Docker Container (Port 8501)
                   │
          Streamlit Application
                   │
          ┌────────┴────────┐
          ▼                 ▼
       FAISS            NVIDIA AI API
    Vector Store         Endpoints
          │
          ▼
   Babcock Handbook PDF

## Overview 

This repository documents the cloud deployment of Babcock Insider, a Retrieval-Augmented Generation (RAG) application designed to help students access information from official Babcock University handbook documents.

The original application was built using Streamlit, LangChain, FAISS, NVIDIA AI Endpoints, and a PDF-based knowledge base.

This deployment project focuses on taking the application from a local development environment and deploying it to the cloud using AWS infrastructure and containerization.

The application was:

Containerized using Docker
Deployed to an AWS EC2 instance
Configured to run as a containerized application
Exposed through an Nginx reverse proxy
Secured using AWS Security Groups
Connected to NVIDIA AI services for language model inference

This project was also a practical exercise in debugging real cloud deployment problems, managing infrastructure access, troubleshooting containers, and adapting an application when external AI services changed.

Architecture

The deployment follows the architecture below:

                 User
                   │
                   ▼
            Public Internet
                   │
                   ▼
        AWS Security Group
          HTTP / HTTPS
                   │
                   ▼
              AWS EC2
                   │
                   ▼
            Nginx Reverse Proxy
                   │
                   ▼
             Docker Container
                   │
                   ▼
          Streamlit Application
                   │
          ┌────────┴────────┐
          ▼                 ▼
       FAISS            NVIDIA API
     Vector Store       AI Endpoints
          │
          ▼
   Babcock Handbook


Technologies Used

Cloud Infrastructure:
AWS EC2
AWS Security Groups
Ubuntu Linux

Containerization:
Docker

Web Server:
Nginx

Application:
Python
Streamlit
LangChain
AI and Retrieval
NVIDIA AI Endpoints
NVIDIA Embeddings
FAISS Vector Database
Retrieval-Augmented Generation (RAG)
Application Overview

Babcock Insider uses Retrieval-Augmented Generation to answer student questions based on information retrieved from the university handbook.

Instead of allowing the language model to answer entirely from its general knowledge, the application retrieves relevant sections of the handbook before generating a response.

The workflow is:

Student Question
       │
       ▼
Retrieve Relevant Handbook Sections
       │
       ▼
FAISS Vector Database
       │
       ▼
Relevant Context
       │
       ▼
NVIDIA Language Model
       │
       ▼
Grounded Response

The application is instructed to answer only using the retrieved handbook context.

Deployment Journey

This project was not a simple one-click deployment.

Several issues occurred during development and deployment, requiring debugging across the application, Docker environment, AWS infrastructure, networking, and external AI services.

These challenges became an important part of the project.

Challenges encountered during deployment:

Challenge 1: NVIDIA Model Availability Changed

One of the biggest problems occurred when I returned to the project after some time away.

The NVIDIA models that were originally being used by the application were no longer available.

This caused multiple API errors, including failed requests and unexpected responses from the NVIDIA AI service.

The application had previously worked successfully, so initially the problem appeared confusing.

After investigation, the issue was traced to changes in the availability of the NVIDIA models rather than the application logic itself.

Solution

The application configuration was updated to use available NVIDIA models.

This involved:

Checking the currently available models
Updating the language model configuration
Updating the embedding model configuration
Testing the embedding pipeline
Testing the AI generation pipeline again

This highlighted an important lesson in AI application development:

External AI services can change over time, and applications should be designed with the expectation that models and APIs may eventually be deprecated or replaced.

Challenge 2: Embedding Model Compatibility

Changing the language model was not the only problem.

The embedding model also needed to be compatible with the application's vector database.

The RAG system depends on embeddings to convert handbook content into numerical vectors that can be searched efficiently.

During testing, model availability and compatibility created additional problems.

Solution

The embedding configuration was updated and tested independently.

The embedding pipeline was verified by successfully generating vector embeddings before rebuilding the FAISS knowledge base.

This helped isolate the problem instead of attempting to debug the entire RAG pipeline at once.

Challenge 3: Docker Environment Problems

During development, Docker initially failed to communicate with the Docker engine.

An error similar to the following appeared:

failed to connect to the Docker API

The issue was related to the Docker Desktop environment and the Docker daemon not being available.

Solution

The Docker environment was verified before continuing with the deployment process.

Once the Docker service was running correctly, the application was successfully containerized and tested.

The container exposed the Streamlit application on port 8501.

Challenge 4: Environment Variable Problems

The application relies on an NVIDIA API key stored as an environment variable.

During container deployment, formatting problems in the .env file caused issues with the application.

Solution

The environment variable configuration was corrected and the Docker container was started again.

The .env file was kept outside version control to prevent sensitive API credentials from being uploaded to GitHub.

Challenge 5: AWS SSH Access

When connecting to the EC2 instance, SSH authentication initially failed.

A major issue occurred when the private key file could not be found from the current directory.

This resulted in an error similar to:

Identity file not accessible
Permission denied (publickey)
Solution

The correct location of the EC2 private key was identified and the SSH command was executed using the appropriate file path.

This restored access to the EC2 instance.

Challenge 6: My Public IP Address Changed

After returning to the project and attempting to access the EC2 instance again, another unexpected problem occurred.

The SSH rule in the AWS Security Group was configured to allow my previous public IP address.

However, my internet connection was now using a different public IP address.

Because the Security Group still contained the old IP address, SSH access was blocked.

Solution

The current public IP address was identified and the AWS Security Group was updated.

The SSH rule was changed to allow the new IP address.

This was an important practical lesson about cloud networking.

Public IP addresses assigned by internet service providers can change, and AWS Security Group rules must match the address currently being used for access.

Challenge 7: Application Code Broke During Changes

While updating the application to support new NVIDIA models and streaming responses, changes to the code introduced additional problems.

Parts of the application were modified multiple times while troubleshooting model availability and API responses.

This created situations where the application code itself became unstable.

Solution

The application logic was reviewed and simplified.

Particular attention was given to:

API request handling
Streaming responses
Error handling
JSON response processing
Model configuration
Retriever initialization

The application was then tested again after each change instead of making multiple changes simultaneously.

This made debugging easier and reduced the number of possible causes when errors occurred.

Challenge 8: NVIDIA API Streaming

The application uses streaming responses so users can see the answer being generated gradually.

During development, the response handling logic created a conflict between streamed data and normal JSON response processing.

A streamed response cannot be handled in exactly the same way as a standard API response.

Solution

The streaming logic was separated from standard response handling.

The application processes the streamed response incrementally and displays the generated content in the Streamlit interface.

This improved the reliability of the response pipeline.

Challenge 9: Updating the EC2 Deployment

After making changes locally and pushing them to GitHub, another important deployment question arose:

Does pushing code to GitHub automatically update the application running on EC2?

The answer is no.

GitHub stores the updated code, but the EC2 instance continues running the previous version until the server itself is updated.

Solution

The deployment workflow became:

Make Code Changes
        │
        ▼
Test Locally
        │
        ▼
Git Commit
        │
        ▼
Git Push to GitHub
        │
        ▼
SSH into EC2
        │
        ▼
Git Pull
        │
        ▼
Rebuild Docker Image
        │
        ▼
Restart Container
        │
        ▼
Test Deployment

This is a manual deployment workflow.

Future versions of this project could automate this process using CI/CD tools.

Docker

The application was containerized using Docker.

The container is responsible for running the Streamlit application in a consistent environment.

Dockerfile
FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /app

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8501

CMD ["streamlit", "run", "app.py", "--server.address=0.0.0.0", "--server.port=8501"]
Running Locally

Clone the repository:

git clone https://github.com/YOUR-USERNAME/Babcock-Insider.git

Move into the project directory:

cd Babcock-Insider

Create a .env file:

NVIDIA_API_KEY=your_api_key_here

Build the Docker image:

docker build -t babcock-insider .

Run the container:

docker run -d \
  -p 8501:8501 \
  --env-file .env \
  --name babcock-insider \
  babcock-insider

The application should then be available at:

http://localhost:8501
AWS EC2 Deployment

The Dockerized application was deployed to an Ubuntu EC2 instance.

The general deployment process was:

Launch an AWS EC2 instance
Configure the AWS Security Group
Allow required inbound traffic
Connect to the instance using SSH
Install Docker
Clone the project repository
Configure environment variables
Build the Docker image
Run the application container
Configure Nginx as a reverse proxy
Security Group Configuration

The EC2 Security Group was configured to control incoming traffic.

Typical rules included:

Type	Port	Purpose
SSH	22	Remote administration
HTTP	80	Web traffic
HTTPS	443	Secure web traffic

SSH access was restricted to the appropriate public IP address rather than being permanently open to all internet traffic.

Nginx Reverse Proxy

Nginx sits in front of the Streamlit application.

Instead of exposing the application directly to users through port 8501, Nginx receives incoming web traffic and forwards it to the application.

The architecture is:

Internet
   │
   ▼
Nginx
   │
   ▼
Streamlit Application
Running Inside Docker

This creates a cleaner deployment architecture and provides a foundation for future HTTPS configuration.

Screenshots
Live Application

Add a screenshot of the deployed Babcock Insider application here.

screenshots/live-application.png




AWS EC2 Instance

Add a screenshot showing the EC2 instance running.

screenshots/ec2-instance.png




Docker Container

Add a screenshot of the terminal showing the Docker container running on the EC2 instance.

screenshots/docker-container.png




Architecture

Add an architecture diagram here in the future.

screenshots/architecture.png
Project Structure
Babcock-Insider/
│
├── app.py
│
├── requirements.txt
│
├── Dockerfile
│
├── README.md
│
├── .gitignore
│
├── data/
│   └── Babcock_Handbook.pdf
│
├── assets/
│   └── babcock_logo.jpg
│
├── faiss_index/
│
└── deployment/
    ├── README.md
    └── nginx/
Key Lessons

This project taught me that deploying an application involves much more than writing application code.

Some of the biggest lessons were:

AI models and external APIs can change or become unavailable
Cloud access problems can sometimes be caused by networking rather than servers
Public IP addresses can change
Docker helps create consistent deployment environments
GitHub does not automatically deploy code to a server
Debugging works best when systems are tested one component at a time
Application code can break during troubleshooting, so changes should be tested incrementally
Environment variables and API keys must be handled carefully
Cloud infrastructure requires understanding networking and access control, not just application development
Future Improvements

Potential improvements include:

HTTPS with Let's Encrypt and Certbot
Automated CI/CD deployment with GitHub Actions
Infrastructure as Code using Terraform
Automated monitoring and logging
AWS domain configuration
Improved error monitoring
Container orchestration
A more advanced retrieval pipeline
Authentication for administrative functions
About This Project

This project was built as a practical cloud engineering learning project.

The goal was not simply to deploy an application successfully, but to gain hands-on experience with the problems that occur during real deployments.

The project combines:

Cloud Infrastructure
Linux
Docker
Networking
Reverse Proxies
AI APIs
Retrieval-Augmented Generation
Debugging
AWS Security

The experience of troubleshooting failed models, API problems, changing IP addresses, SSH access, container issues, and application code made this project significantly more valuable than a straightforward deployment tutorial.

Author

Samuel Oluwaseyifunmi Asaolu

Cloud Engineering | Cloud Security | AI Infrastructure