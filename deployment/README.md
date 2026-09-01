# Deployment Architecture

Babcock Insider is deployed on an AWS EC2 instance using Docker and Nginx.

## Architecture

```text
Internet
   │
   ▼
AWS EC2 Instance
   │
   ▼
Nginx Reverse Proxy
   │
   ▼
Docker Container
   │
   ▼
Streamlit Application
```

## Components

### AWS EC2

The application is hosted on an Ubuntu EC2 instance.

### Docker

The application is containerized using Docker, providing a consistent environment for the application and its dependencies.

The container exposes the Streamlit application on port `8501`.

### Nginx

Nginx acts as a reverse proxy between incoming HTTP requests and the Streamlit application running inside the Docker container.

Incoming traffic reaches Nginx on port `80`, which forwards requests to the application on port `8501`.

## Deployment Flow

1. The application source code is transferred to the EC2 instance.
2. A Docker image is built from the project Dockerfile.
3. The application runs inside a Docker container.
4. Nginx receives incoming HTTP requests on port `80`.
5. Nginx forwards requests to the Streamlit application running on port `8501`.

## Infrastructure

* AWS EC2
* Ubuntu Linux
* Docker
* Nginx
* Streamlit

## Security

The EC2 security group allows:

* HTTP traffic on port `80`
* HTTPS traffic on port `443`
* SSH access restricted to the administrator's IP address
