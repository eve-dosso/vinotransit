# VinoTransit – Containerized Application & AWS CI/CD

VinoTransit is a portfolio project demonstrating the automated delivery of a containerized Python application to AWS ECS Fargate using GitHub Actions, Docker and Terraform.

The application simulates a wine and champagne logistics company, providing estimated shipping quotations for individual and professional customers across eight European destinations.

**Project focus:** automated testing, infrastructure as code, container security, OIDC authentication, image traceability and controlled application deployments.

## Project results

| Validation | Result |
| --- | --- |
| Automated testing | 51 tests passed |
| CI/CD | Successful end-to-end workflow on the main branch (run #6, 4m 20s) |
| Container security | Trivy vulnerability report generated and configured security gate passed |
| AWS deployment | ECS task definition updated from revision 1 to revision 2 |
| Service health | 1 healthy running task, 0 pending tasks |
| Runtime verification | Web application, health and version endpoints tested |
| Infrastructure lifecycle | Terraform-managed resources destroyed after validation |

[Successful workflow](docs/screenshots/06-cicd-pipeline-success.png) · [ECS deployment evidence](docs/screenshots/11-ecs-deployment-success.png) · [Infrastructure cleanup](docs/screenshots/14-terraform-destroy.png)

## Architecture

![VinoTransit architecture](docs/architecture.png)

The application is built with Python and FastAPI, with an HTML, CSS and JavaScript frontend. Both are served from the same Docker container.

Terraform provisions the infrastructure, while GitHub Actions manages the delivery of application updates. The application was deployed in AWS Europe (Paris), `eu-west-3`.

| Component | Purpose |
| --- | --- |
| Amazon ECR | Container image registry with immutable, commit-based image tags |
| Amazon ECS / Fargate | Container execution, health checks and rolling deployments |
| IAM / OIDC | Temporary AWS credentials for the deployment workflow and a separate ECS execution role |
| Existing VPC / public subnets | Network environment for the Fargate task |
| Security group | Source-IP-restricted inbound TCP traffic on port 8000 |
| CloudWatch Logs | Centralized container logs with seven-day retention |
| Terraform | Provisioning and destruction of project-managed AWS resources |

The demonstration ECS service uses one desired task with 0.25 vCPU and 512 MiB of memory.

## Application overview

The quotation application provides a business use case for validating the complete delivery pipeline, rather than deploying a static demonstration page.

![VinoTransit homepage](docs/screenshots/01-homepage.webp)

The quotation process incorporates:

- Separate individual and professional shipment limits (60 kg and 150 kg).
- Weight-based pricing, destination fees, packaging and optional shipment protection.
- Standard and express service eligibility, depending on destination and shipment weight.
- A 10% transportation discount for qualifying professional shipments of at least 50 kg.
- Estimated delivery dates, quotation review and simulated request confirmation.

| Individual shipment | Professional shipment |
| --- | --- |
| [Germany – quotation example](docs/screenshots/02-individual-quotation.webp) | [United Kingdom – quotation example](docs/screenshots/04-professional-quotation.png) |

[Shipment form](docs/screenshots/03-professional-shipment.png) · [Confirmation](docs/screenshots/05-quotation-confirmation.png)

The application is a simulation: no actual shipments, payments or customer requests are processed or persisted.

### API endpoints

| Method | Endpoint | Purpose |
| --- | --- | --- |
| GET | `/health` | Application health verification |
| GET | `/version` | Running application version |
| POST | `/shipping/quote` | Calculate an estimated quotation |
| POST | `/shipping/request` | Simulate a quotation request |

## CI/CD pipeline

The workflow is defined in [`.github/workflows/ci-cd.yml`](.github/workflows/ci-cd.yml) and consists of two dependent jobs.

### Continuous Integration

1. Install dependencies and run Ruff for code quality checks.
2. Execute pytest and publish the test results.
3. Check and validate the Terraform configuration.
4. Build the Docker image.
5. Generate a Trivy vulnerability report and apply the configured security gate.
6. Save the validated image and upload it as a workflow artifact.

The gate checks for fixable high and critical vulnerabilities. Passing the gate does not imply that the image is free of vulnerabilities.

### Continuous Deployment

Deployment is conditional on successful CI checks, the main branch and the deployment enablement variable.

1. Download the validated image from the CI job.
2. Authenticate with AWS using OIDC.
3. Push the image to ECR using a version-specific tag.
4. Retrieve and update the ECS task definition.
5. Deploy the new revision, wait for service stability and verify the deployed revision.

**Build once, deploy the validated artifact:** the CD job does not rebuild the image. This ensures that the image deployed to AWS is the one evaluated by the CI workflow.

![Successful VinoTransit CI/CD pipeline](docs/screenshots/06-cicd-pipeline-success.png)

[Detailed CI job](docs/screenshots/07-continuous-integration.png) · [Detailed CD job](docs/screenshots/08-continuous-deployment.png)

## Engineering decisions

| Decision | Rationale |
| --- | --- |
| Separate CI and CD jobs | Prevent deployment when validation fails and retain CI independently of AWS availability. |
| Immutable, SHA-based image tags | Associate deployed images with specific commits and avoid overwriting a previous release. |
| GitHub OIDC instead of static AWS keys | Use temporary credentials and restrict role assumption to the intended repository and branch. |
| Separate deployment and execution roles | Distinguish pipeline deployment permissions from container image retrieval and logging permissions. |
| Terraform and CD ownership separation | Terraform manages infrastructure; the deployment workflow manages application task definition revisions. |
| ECS health checks and deployment rollback configuration | Support controlled replacement of application tasks and recovery from failed deployments. |
| Fargate and restricted public task access | Keep the temporary demonstration infrastructure simple without managing EC2 instances or adding an always-on load balancer. |
| Deployment enablement variable | Allow CI to remain functional after the AWS environment is destroyed. |

## Troubleshooting and deployment verification

During the initial deployment attempts, GitHub Actions failed to assume the AWS deployment role with `sts:AssumeRoleWithWebIdentity`.

I compared the OIDC token's subject and audience claims with the IAM trust policy. The subject condition expected a different repository identifier format from the token issued for the repository.

The trust policy was corrected to match the actual subject, including the immutable owner and repository identifiers and the main branch. The next complete pipeline execution successfully authenticated, pushed the image and deployed the new revision without using long-lived AWS credentials.

The ECS deployment was verified by observing the new task become healthy while the previous task remained running. ECS then stopped the old task and returned to the desired task count of one.

![ECS successful rolling deployment](docs/screenshots/11-ecs-deployment-success.png)

Additional evidence: [ECR image versions](docs/screenshots/09-ecr-image-versions.png) · [Rolling deployment in progress](docs/screenshots/10-ecs-rolling-deployment.png) · [CloudWatch log streams](docs/screenshots/12-cloudwatch-monitoring.png) · [IAM roles](docs/screenshots/13-iam-roles.png)

## Repository structure

```text
.github/workflows/    GitHub Actions CI/CD workflow
static/               Application frontend
tests/                Automated application tests
terraform/            AWS infrastructure configuration
docs/                 Architecture and deployment evidence
main.py               FastAPI application
schemas.py            Request and response models
rates.py              Shipping pricing logic
delivery.py           Delivery estimation logic
Dockerfile            Container build configuration
requirements.txt      Runtime dependencies
requirements-dev.txt  Development dependencies
```

## Local setup

### Prerequisites

- Docker
- Python 3.14 and pip for local testing and linting
- Terraform for infrastructure validation

### Run with Docker

From the repository root:

```bash
docker build -t vinotransit:local .
docker run --rm -p 127.0.0.1:8000:8000 -e APP_VERSION=local-test vinotransit:local
```

Open [http://localhost:8000](http://localhost:8000).

Check the running application:

```bash
curl http://localhost:8000/health
curl http://localhost:8000/version
```

### Run automated checks

In an activated Python virtual environment:

```bash
python -m pip install -r requirements.txt -r requirements-dev.txt
python -m pytest -v
ruff check .
```

Validate Terraform without provisioning infrastructure:

```bash
terraform -chdir=terraform init -backend=false
terraform -chdir=terraform validate
```

### AWS deployment prerequisites

Recreating the cloud environment requires AWS credentials for Terraform, access to the existing VPC and GitHub OIDC provider, an authorized source IP, and the repository's deployment variables.

| GitHub Actions variable | Purpose |
| --- | --- |
| `AWS_REGION` | AWS deployment region |
| `AWS_ROLE_ARN` | Deployment role assumed through OIDC |
| `ECR_REPOSITORY` | Target container registry |
| `ECS_CLUSTER` | Target ECS cluster |
| `ECS_SERVICE` | Target ECS service |
| `CONTAINER_NAME` | Container name in the task definition |
| `DEPLOY_ENABLED` | Enables or disables the CD job |

The initial service requires a bootstrap image in ECR. After infrastructure provisioning and bootstrap, the pipeline handles subsequent image releases and task definition revisions. No static AWS access keys are required in GitHub.

## Project scope and infrastructure lifecycle

The infrastructure was provisioned temporarily for deployment testing and the Terraform-managed resources were destroyed afterward to limit ongoing AWS costs. Task definition revisions registered directly by CD must also be checked separately after destruction.

The project intentionally does not implement a production load balancer, TLS termination, private-subnet deployment, multi-task availability or persistent quotation storage. These would be appropriate additions for a production service, but were outside the scope of this CI/CD demonstration.

For a production implementation, priorities would include HTTPS through a load balancer, private execution subnets, availability and scaling configuration, and monitoring alerts. Persistent storage would be added if real quotation requests needed to be processed.

## Technology stack

**Application:** Python, FastAPI, HTML, CSS, JavaScript  
**Testing and security:** pytest, Ruff, Trivy  
**Containerization and automation:** Docker, GitHub Actions  
**Infrastructure:** Terraform, AWS ECR, ECS Fargate, IAM, VPC, CloudWatch
