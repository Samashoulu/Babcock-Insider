# Deployment Guide

## 1. Connect to the EC2 Instance

Connect to the Ubuntu EC2 instance using SSH.


## 2. Build the Docker Image

```bash
docker build -t babcock-insider .
```

## 3. Run the Application Container

```bash
docker run -d \
  --name babcock-insider \
  --env-file .env \
  -p 127.0.0.1:8501:8501 \
  babcock-insider
```

The application is bound to localhost on the EC2 instance, allowing Nginx to handle incoming public traffic.

## 4. Configure Nginx

Copy the Nginx configuration:

```bash
sudo cp deployment/nginx/default.conf /etc/nginx/sites-available/default
```

Test the configuration:

```bash
sudo nginx -t
```

Reload Nginx:

```bash
sudo systemctl reload nginx
```

## 5. Verify the Deployment

Check the running container:

```bash
docker ps
```

Check the Nginx service:

```bash
sudo systemctl status nginx
```

The application should now be accessible through the EC2 instance's public IP address or configured domain.
