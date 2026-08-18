# Minimal Calculator Microservice on AWS EKS — Learning Project

## 1. Goal

Build a very small calculator web application that:

- Accepts two numbers
- Has an **Add** button
- Displays their sum
- Runs inside a Docker container
- Is pushed to Amazon ECR
- Runs on Kubernetes
- Is deployed to AWS EKS
- Is exposed to the internet through a Kubernetes `LoadBalancer` Service

The application is intentionally simple. The purpose is to learn **Docker + Kubernetes + AWS EKS**, not web development.

---

## 2. What We Are Building

The user sees:

```text
+-----------------------------+
|       ADD CALCULATOR        |
|                             |
|   Number 1: [    5    ]     |
|   Number 2: [    7    ]     |
|                             |
|          [  ADD  ]          |
|                             |
|       Result: 12            |
+-----------------------------+
```

Architecture:

```text
                         Internet
                            |
                            v
                 AWS Load Balancer
                            |
                            v
                Kubernetes Service
                            |
                            v
                   Kubernetes Pod
                            |
                            v
                  Flask Application
                            |
                            v
                     Calculator
```

AWS/EKS view:

```text
AWS Account
│
├── ECR
│   └── calculator-service Docker image
│
└── EKS Cluster
    │
    └── Node
        │
        └── Pod
            └── calculator-service container
```

---

## 3. Minimal Technology Stack

| Layer | Technology |
|---|---|
| Frontend | HTML |
| Backend | Python + Flask |
| Container | Docker |
| Image Registry | Amazon ECR |
| Kubernetes | Kubernetes |
| Cloud Kubernetes | Amazon EKS |
| AWS CLI | AWS CLI |
| Kubernetes CLI | kubectl |
| Cluster creation | eksctl |

Only one application is used.

There is **no database, Redis, Kafka, API Gateway, Ingress, Helm, or CI/CD**.

---

## 4. Project Structure

```text
eks-calculator/
│
├── app.py
├── requirements.txt
├── Dockerfile
│
└── k8s/
    ├── deployment.yaml
    └── service.yaml
```

Only five important files are required.

---

## 5. The Calculator Application

### `app.py`

```python
from flask import Flask, request

app = Flask(__name__)

@app.route("/", methods=["GET", "POST"])
def calculator():
    result = None

    if request.method == "POST":
        number1 = float(request.form["number1"])
        number2 = float(request.form["number2"])
        result = number1 + number2

    return f"""
    <!DOCTYPE html>
    <html>
    <head>
        <title>Add Calculator</title>
        <style>
            body {{
                font-family: Arial;
                text-align: center;
                margin-top: 100px;
            }}

            input {{
                padding: 10px;
                margin: 5px;
                width: 150px;
            }}

            button {{
                padding: 10px 25px;
                cursor: pointer;
            }}

            .result {{
                margin-top: 20px;
                font-size: 24px;
                font-weight: bold;
            }}
        </style>
    </head>

    <body>
        <h1>Add Calculator</h1>

        <form method="POST">
            <input type="number" name="number1"
                   placeholder="Number 1" required>
            <br>

            <input type="number" name="number2"
                   placeholder="Number 2" required>
            <br><br>

            <button type="submit">ADD</button>
        </form>

        <div class="result">
            {f"Result: {result}" if result is not None else ""}
        </div>
    </body>
    </html>
    """

app.run(host="0.0.0.0", port=5000)
```

### How it works

Suppose the user enters:

```text
Number 1 = 5
Number 2 = 7
```

and clicks:

```text
ADD
```

The browser sends a `POST` request to Flask.

Flask receives the two values and executes:

```python
result = number1 + number2
```

So:

```text
5 + 7 = 12
```

The browser then displays:

```text
Result: 12
```

The calculator is just the application. **Kubernetes is responsible for running and exposing that application.**

---

## 6. Python Dependency

### `requirements.txt`

```text
flask
```

That's all.

---

## 7. Containerize the Calculator

### `Dockerfile`

```dockerfile
FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

COPY app.py .

EXPOSE 5000

CMD ["python", "app.py"]
```

The flow is:

```text
app.py
  ↓
Dockerfile
  ↓
Docker image
  ↓
Container
  ↓
Calculator application
```

---

## 8. Test the Calculator Locally

Before touching Kubernetes, make sure the application works.

Build:

```bash
docker build -t calculator-service .
```

Run:

```bash
docker run -p 5000:5000 calculator-service
```

Open:

```text
http://localhost:5000
```

Enter:

```text
5
```

and:

```text
7
```

Click:

```text
ADD
```

Expected:

```text
Result: 12
```

**Do not move to EKS until this works.**

This separates:

```text
Application problem
```

from:

```text
Docker problem
```

from:

```text
Kubernetes problem
```

---

## 9. Push the Docker Image to Amazon ECR

Create an ECR repository:

```bash
aws ecr create-repository \
  --repository-name calculator-service
```

Get your AWS account ID:

```bash
aws sts get-caller-identity
```

Your image will look conceptually like:

```text
ACCOUNT_ID.dkr.ecr.REGION.amazonaws.com/calculator-service:1.0
```

Authenticate Docker:

```bash
aws ecr get-login-password --region REGION | docker login \
  --username AWS \
  --password-stdin ACCOUNT_ID.dkr.ecr.REGION.amazonaws.com
```

Tag:

```bash
docker tag calculator-service:latest \
  ACCOUNT_ID.dkr.ecr.REGION.amazonaws.com/calculator-service:1.0
```

Push:

```bash
docker push \
  ACCOUNT_ID.dkr.ecr.REGION.amazonaws.com/calculator-service:1.0
```

Now ECR contains the image Kubernetes will run.

---

## 10. Create the EKS Cluster

For learning, use a deliberately small cluster:

```bash
eksctl create cluster \
  --name calculator-learning \
  --region ap-south-1 \
  --nodes 1 \
  --node-type t3.small
```

Architecture:

```text
EKS Cluster
│
└── Worker Node
    │
    └── Calculator Pod
        │
        └── Calculator Container
```

**Important:** AWS resources can cost money. Delete the cluster when finished practicing.

---

## 11. Connect `kubectl` to EKS

Run:

```bash
aws eks update-kubeconfig \
  --region ap-south-1 \
  --name calculator-learning
```

Check:

```bash
kubectl get nodes
```

You should see:

```text
STATUS
Ready
```

This means:

```text
Your computer
     ↓
kubectl
     ↓
EKS
     ↓
Kubernetes cluster
```

is working.

---

## 12. Kubernetes Deployment

Create:

```text
k8s/deployment.yaml
```

```yaml
apiVersion: apps/v1
kind: Deployment

metadata:
  name: calculator-service

spec:
  replicas: 1

  selector:
    matchLabels:
      app: calculator-service

  template:
    metadata:
      labels:
        app: calculator-service

    spec:
      containers:
        - name: calculator-service

          image: ACCOUNT_ID.dkr.ecr.REGION.amazonaws.com/calculator-service:1.0

          ports:
            - containerPort: 5000
```

Replace:

```text
ACCOUNT_ID
REGION
```

with your actual values.

### Understand the Deployment

```yaml
replicas: 1
```

means:

> Kubernetes should keep one Pod running.

```yaml
image: ...
```

means:

> Get this container image from ECR.

The chain is:

```text
Deployment
     ↓
Pod
     ↓
Container
     ↓
Docker image
     ↓
Flask calculator
```

---

## 13. Kubernetes Service

Create:

```text
k8s/service.yaml
```

```yaml
apiVersion: v1
kind: Service

metadata:
  name: calculator-service

spec:
  type: LoadBalancer

  selector:
    app: calculator-service

  ports:
    - port: 80
      targetPort: 5000
```

Network flow:

```text
Browser
   |
   v
AWS Load Balancer :80
   |
   v
Kubernetes Service :80
   |
   v
Pod :5000
   |
   v
Flask calculator
```

Notice:

```text
port: 80
```

is the Service port.

While:

```text
targetPort: 5000
```

is the port where Flask is listening.

---

## 14. Deploy the Calculator

Apply the Deployment:

```bash
kubectl apply -f k8s/deployment.yaml
```

Apply the Service:

```bash
kubectl apply -f k8s/service.yaml
```

Check the Pod:

```bash
kubectl get pods
```

Expected:

```text
NAME                                  READY   STATUS
calculator-service-xxxxxxxxx-xxxxx    1/1     Running
```

Check the Service:

```bash
kubectl get service
```

You should eventually see an external address:

```text
NAME                TYPE           EXTERNAL-IP
calculator-service  LoadBalancer   xxxxxxxxx.amazonaws.com
```

The external address may take a little time to appear.

---

## 15. Open the Calculator

Copy the `EXTERNAL-IP` or hostname from:

```bash
kubectl get service
```

Open it in your browser:

```text
http://EXTERNAL-IP
```

You should see the calculator.

Enter:

```text
8
```

and:

```text
12
```

Click:

```text
ADD
```

Expected:

```text
Result: 20
```

You have now deployed a real web application to EKS.

---

## 16. The Complete Flow

This is the most important thing to understand:

```text
             YOUR COMPUTER
                   |
                 app.py
                   |
                   v
                Docker
                   |
                   v
             Docker Image
                   |
                   v
                 ECR
                   |
                   v
                 EKS
                   |
                   v
             Deployment
                   |
                   v
                 Pod
                   |
                   v
              Container
                   |
                   v
             Flask App
                   |
                   v
          Kubernetes Service
                   |
                   v
          AWS Load Balancer
                   |
                   v
               BROWSER
```

---

## 17. Understand Each Component

### Docker

Docker packages the calculator.

```text
Docker = package my application
```

It takes your application and creates a Docker image.

### ECR

ECR stores the Docker image in AWS.

```text
ECR = Docker image storage
```

### EKS

EKS provides the managed Kubernetes cluster.

```text
EKS = Kubernetes running on AWS
```

### Node

A node is the machine where Kubernetes runs Pods.

```text
Node
│
└── Pod
```

### Pod

The Pod runs your calculator container.

```text
Pod
│
└── Calculator container
```

### Deployment

The Deployment manages your Pods.

```text
Deployment
     |
     v
    Pod
     |
     v
 Container
```

### Service

The Service gives your application a stable network endpoint.

```text
Service
    |
    v
  Pod
```

The Service finds the correct Pods using labels.

Deployment:

```yaml
labels:
  app: calculator-service
```

Service:

```yaml
selector:
  app: calculator-service
```

The matching labels tell the Service which Pods should receive traffic.

---

## 18. Experiment 1 — Run Three Calculators

Once the basic version works, change:

```yaml
replicas: 1
```

to:

```yaml
replicas: 3
```

Apply:

```bash
kubectl apply -f k8s/deployment.yaml
```

Then:

```bash
kubectl get pods
```

You should see three Pods.

Conceptually:

```text
                 Service
                    |
          +---------+---------+
          |         |         |
          v         v         v
        Pod 1     Pod 2     Pod 3
          |         |         |
       Flask     Flask     Flask
```

All three Pods run the same calculator application.

---

## 19. Experiment 2 — Delete a Pod

Run:

```bash
kubectl get pods
```

Choose one Pod and delete it:

```bash
kubectl delete pod POD_NAME
```

Then:

```bash
kubectl get pods
```

Kubernetes should create a replacement.

Why?

Because you told Kubernetes:

```text
replicas: 3
```

Kubernetes tries to maintain:

```text
Desired = 3
Running = 3
```

If one disappears:

```text
Desired = 3
Running = 2
```

Kubernetes creates another.

This is the beginning of understanding Kubernetes **self-healing**.

---

## 20. Experiment 3 — Look at Logs

Find the Pod:

```bash
kubectl get pods
```

Then:

```bash
kubectl logs POD_NAME
```

You should see Flask starting.

This demonstrates:

```text
kubectl
   ↓
Pod
   ↓
Container
   ↓
Application logs
```

---

## 21. Experiment 4 — Enter the Container

Run:

```bash
kubectl exec -it POD_NAME -- /bin/sh
```

Now you are inside the container.

Try:

```bash
ls
```

You should see:

```text
app.py
requirements.txt
```

This demonstrates that your application is actually running inside the container inside the Kubernetes Pod.

Exit:

```bash
exit
```

---

## 22. Useful Debugging Commands

See Pods:

```bash
kubectl get pods
```

See Deployments:

```bash
kubectl get deployments
```

See Services:

```bash
kubectl get services
```

See everything:

```bash
kubectl get all
```

See Pod details:

```bash
kubectl describe pod POD_NAME
```

See application logs:

```bash
kubectl logs POD_NAME
```

Enter the container:

```bash
kubectl exec -it POD_NAME -- /bin/sh
```

---

## 23. Learning Order

### Stage 1 — Calculator

Understand:

```text
HTML
↓
Button
↓
POST request
↓
Flask
↓
Addition
↓
Response
```

You do not need to become a Flask expert.

### Stage 2 — Docker

Understand:

```text
Dockerfile
↓
Image
↓
Container
↓
Port mapping
```

Run the calculator locally.

### Stage 3 — ECR

Understand:

```text
Docker image
↓
ECR
```

Understand why Kubernetes needs access to the image.

### Stage 4 — Kubernetes

Learn:

```text
Cluster
Node
Pod
Container
Deployment
Service
```

These concepts matter more than memorizing commands.

### Stage 5 — EKS

Learn:

```text
AWS
 ↓
EKS
 ↓
Kubernetes cluster
 ↓
Node
 ↓
Pod
```

### Stage 6 — Networking

Learn:

```text
Browser
 ↓
Load Balancer
 ↓
Service
 ↓
Pod
 ↓
Container
 ↓
Flask
```

Also understand:

```text
port
targetPort
containerPort
```

---

## 24. Things NOT to Add Yet

Keep this project intentionally simple.

Do not add:

```text
❌ Database
❌ Redis
❌ Kafka
❌ Multiple microservices
❌ Ingress
❌ Helm
❌ Terraform
❌ ArgoCD
❌ Prometheus
❌ Grafana
❌ Istio
❌ CI/CD
❌ Autoscaling
❌ Secrets
```

The goal is to genuinely understand:

```text
Container
   ↓
Pod
   ↓
Deployment
   ↓
Service
   ↓
EKS
```

---

## 25. Final Architecture

```text
                         INTERNET
                            |
                            v
                 +----------------------+
                 | AWS Load Balancer    |
                 +----------------------+
                            |
                            v
                 +----------------------+
                 | Kubernetes Service   |
                 | calculator-service   |
                 +----------------------+
                            |
                    selects Pods using
                       labels
                            |
             +--------------+--------------+
             |              |              |
             v              v              v
          +------+        +------+        +------+
          | Pod 1|        | Pod 2|        | Pod 3|
          +------+        +------+        +------+
             |              |              |
             v              v              v
          Flask          Flask          Flask
         container      container      container
             \              |              /
              \             |             /
               +------------+------------+
                            |
                            v
                    ECR Docker Image
```

---

## 26. The Most Important Mental Model

Remember this:

> **Docker packages my calculator, ECR stores the package, EKS runs Kubernetes, Kubernetes creates Pods, Deployments manage those Pods, and Services provide networking to them.**

The calculator itself is deliberately simple.

The real thing you are learning is:

```text
Application
    ↓
Container
    ↓
Pod
    ↓
Deployment
    ↓
Service
    ↓
EKS
    ↓
AWS Load Balancer
    ↓
Internet
```

Once this makes sense, you are ready for more realistic Kubernetes architectures.

---

## 27. Next Step

After you can deploy this calculator without following the instructions, upgrade it into a small two-service application.

For example:

```text
Frontend
    |
    v
Calculator API
```

Then gradually introduce:

```text
ConfigMaps
Secrets
Namespaces
Readiness probes
Liveness probes
Resource limits
Horizontal Pod Autoscaler
Ingress
```

After that, move to a genuine multi-microservice application.

---

## 28. Cleanup

When finished experimenting, delete the EKS cluster:

```bash
eksctl delete cluster \
  --name calculator-learning \
  --region ap-south-1
```

This is important because AWS resources can incur charges.

You can also delete the ECR repository when you no longer need the image.
