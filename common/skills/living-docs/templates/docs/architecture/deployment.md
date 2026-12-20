---
title: Deployment view
description: What runs where, per environment, and who operates each piece.
---

<!-- template
path: docs/architecture/deployment.md
type: explanation
tier: module deployed
readers: operators, architects, security reviewers
sources: Dockerfile, deployment manifests (Helm, Kubernetes, Terraform, pipeline templates), probes, environment configuration
done when:
  - The diagram shows instances, entry points, network zones and managed services for production
  - Resources, probes and scaling rules come from the manifests, or are TO CONFIRM with the platform team
  - Each piece of infrastructure names the team that operates it
-->

# Deployment view

<!-- For: an operator or architect. Answers: where does each container run? arc42 section 7. Link containers.md for what the units are and operations/environments.md for the environments. -->

```mermaid
flowchart LR
  internet(("Clients")) --> edge["<Load balancer or CDN>"]
  edge --> app["<Instances x N>"]
  app --> dep["<Managed service>"]
```

## Runtime

<!-- For: an operator. Answers: what image runs, with which resources, probes and scaling rules? Table per environment when they differ. -->

| Item            | Value |
| --------------- | ----- |
| Image           |       |
| CPU and memory  |       |
| Instances       |       |
| Readiness probe |       |
| Liveness probe  |       |

## Network

<!-- For: a network or platform engineer. Answers: how does traffic get in and out? Ingress, TLS termination, egress allow-lists, firewall or proxy rules. -->

## Who operates what

<!-- For: an operator during an incident. Answers: who do I call for each layer? Platform, network, CDN, secret store. Link overview/ownership.md. -->
