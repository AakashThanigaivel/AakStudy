# Deployment, DevOps, GCP, Azure, and Kubernetes Interview Guide

> Scope: from basic deployment questions to senior cloud and Kubernetes operations, with emphasis on AI/ML services.

---

## 1. Core Deployment Concepts

### Q1. What is deployment?

**Answer:** Deployment releases an application artifact into an environment and configures its dependencies, traffic routing, runtime, permissions, and observability. A deployment should be repeatable, observable, reversible, and controlled.

### Q2. What is the difference between CI and CD?

**Answer:** Continuous Integration builds and tests source changes frequently. Continuous Delivery prepares validated artifacts for production approval. Continuous Deployment automatically promotes validated changes to production.

### Q3. What is a build artifact?

**Answer:** An artifact is an immutable output of a build, such as a container image, wheel, binary, model bundle, or archive. Artifact identity should include a digest or version and not depend on mutable tags.

### Q4. What is an immutable deployment?

**Answer:** Servers or containers are replaced instead of modified. Configuration and runtime dependencies remain reproducible, reducing configuration drift and improving rollback.

### Q5. What is environment promotion?

**Answer:** The same validated artifact moves through dev, test, staging, and production with environment-specific configuration. It prevents rebuilding software differently in each environment.

### Q6. What is configuration versus code?

**Answer:** Configuration varies by environment, such as endpoints, secrets, quotas, and regions. It should be externalized and validated, but not stored in source control in plaintext.

### Q7. What is a secret?

**Answer:** A secret is credential or sensitive configuration, such as API keys, certificates, and database passwords. It should be stored in a secret manager, encrypted, rotated, audited, and masked in logs.

### Q8. What is infrastructure as code?

**Answer:** Infrastructure as Code (IaC) declares infrastructure in version-controlled files. Terraform, ARM/Bicep, and cloud-native tools create reproducible resources and enable reviews and drift detection.

### Q9. What is deployment drift?

**Answer:** Drift occurs when live infrastructure differs from its declared desired state. Detection tools compare state and policy rather than relying on screenshots or manual changes.

### Q10. What is a release?

**Answer:** A release is a deployable version of software. A deployment is the operation that runs it. Separating release from traffic exposure enables safer staged rollout.

### Q11. What is a rollback?

**Answer:** A rollback restores a previously known-good application, configuration, model, or infrastructure state. Database and external-side-effect compatibility determine whether it is truly reversible.

### Q12. What is a forward fix?

**Answer:** A forward fix deploys a new correction instead of restoring the old version. It is needed when old software is incompatible with new data, schema, or state.

### Q13. What is blue-green deployment?

**Answer:** Two environments exist: blue serves current traffic and green receives the new version. Traffic switches only after validation. Shared database and session compatibility remain concerns.

### Q14. What is canary deployment?

**Answer:** A small percentage of traffic or users receives the new version. It expands only if latency, errors, business metrics, and guardrails pass.

### Q15. What is rolling deployment?

**Answer:** Instances are replaced progressively while old instances continue serving. It avoids double capacity but can temporarily run mixed versions.

### Q16. What is recreate deployment?

**Answer:** All old instances stop before new instances start. It creates downtime and is generally used only for incompatible major upgrades or low-availability workloads.

### Q17. What is shadow deployment?

**Answer:** Production traffic is copied to a candidate without affecting user responses. It tests performance and behavior but can be costly and must avoid duplicate side effects.

### Q18. What is a feature flag?

**Answer:** A feature flag changes behavior at runtime without rebuilding or redeploying. It can control rollout, fallback, kill switches, tenants, and A/B experiments.

### Q19. What is a health check?

**Answer:** A health check verifies whether an instance can accept traffic or should be restarted. Liveness means the process is alive; readiness means dependencies are ready.

### Q20. What is zero-downtime deployment?

**Answer:** Traffic continues while instances are added and old instances drain. It requires backward-compatible APIs/data and sufficient capacity for overlap.

---

## 2. Networking and HTTP

### Q21. What is DNS?

**Answer:** DNS translates names to network records. TTL, caching, aliases, and health-based routing affect failover and propagation.

### Q22. What is a load balancer?

**Answer:** A load balancer distributes requests across healthy targets. Types include network and application load balancers. It also supports health checks and TLS termination.

### Q23. What is a reverse proxy?

**Answer:** A reverse proxy receives external traffic and forwards it to application instances. It can terminate TLS, route paths, compress, rate-limit, and collect access logs.

### Q24. What is a CDN?

**Answer:** A CDN caches and serves content close to users. It improves latency and reduces origin traffic for static files, while dynamic AI responses generally require short/no caching.

### Q25. What is ingress versus load balancer?

**Answer:** An ingress is an application-routing interface, commonly in Kubernetes. A load balancer is the underlying network path. One load balancer may serve one or many ingresses.

### Q26. What is a service mesh?

**Answer:** A service mesh provides service-to-service mTLS, routing, retries, telemetry, and policy through sidecars or an ambient data plane. It adds operational complexity and is not a substitute for application correctness.

### Q27. What is TLS?

**Answer:** TLS authenticates and encrypts network traffic. Certificates require issuance, renewal, trusted roots, hostname validation, and secret rotation.

### Q28. What is mTLS?

**Answer:** Mutual TLS requires certificates from both client and server. It authenticates workloads and is commonly used in internal zero-trust systems.

### Q29. What is an internal versus external service?

**Answer:** Internal services are accessible only within a private network or VPC/VNet. External services require public routing and stronger perimeter controls.

### Q30. What is a public IP?

**Answer:** A public IP is routable on the internet. Prefer private endpoints and controlled ingress for databases, model workers, and internal APIs.

### Q31. What is a subnet?

**Answer:** A subnet divides a network into address ranges. In cloud environments it determines routing, security boundaries, NAT, and service endpoint behavior.

### Q32. What is NAT?

**Answer:** Network Address Translation translates private addresses for outbound connectivity. Managed NAT provides predictable egress and avoids public IP assignment for every workload.

### Q33. What is DNS TTL?

**Answer:** TTL specifies how long a resolver caches DNS. Long TTL speeds reads but slows failover. Short TTL increases DNS traffic and propagation flexibility.

### Q34. What is HTTP keep-alive?

**Answer:** Keep-alive reuses a connection for several requests. It reduces connection setup cost and can require correct proxy timeouts and connection limits.

### Q35. What is a timeout and retry?

**Answer:** A timeout bounds waiting time. Retries repeat transient operations with backoff and jitter. They must be bounded and idempotent.

---

## 3. Linux and Containers

### Q36. What is Linux process isolation?

**Answer:** Linux isolates processes by namespaces and controls resources by cgroups. Containers reuse these kernel primitives and add an image filesystem.

### Q37. What is a container?

**Answer:** A container is a packaged application and dependencies running with isolated namespaces and resource limits. Containers do not contain a full operating system in the way virtual machines do.

### Q38. What is a Dockerfile?

**Answer:** A Dockerfile declares a reproducible container build. Important instructions include base image, dependency installation, source copy, exposed port, entrypoint, and health configuration.

### Q39. How do you optimize Docker layers?

**Answer:** Copy dependency manifests before changing source, combine only intentional operations, clean caches, pin versions, and minimize base image size. Repeated builds benefit from stable layer ordering.

### Q40. What is a `.dockerignore` file?

**Answer:** It excludes unnecessary files from build context, such as secrets, virtual environments, caches, datasets, and local artifacts. Smaller context improves build speed and prevents secret inclusion.

### Q41. What is the difference between CMD and ENTRYPOINT?

**Answer:** `ENTRYPOINT` defines the executable; `CMD` supplies default arguments. In Kubernetes, an entrypoint and args control the container process.

### Q42. Why run containers as non-root?

**Answer:** A non-root process limits container compromise impact. Use an explicit user, readable owned files, and writable volumes.

### Q43. What is a container image digest?

**Answer:** A digest is a content hash identifying an exact image. Deploying digest or immutable tags prevents mutable `latest` tag changes.

### Q44. What is a container registry?

**Answer:** A registry stores, scans, signs, and distributes images. Examples include Artifact Registry, ACR, Docker Hub, and GHCR.

### Q45. What is a scratch or distroless image?

**Answer:** A scratch image is empty; distroless images contain minimal runtime dependencies and often omit shells. They reduce attack surface but complicate debugging.

### Q46. What is a multi-stage build?

**Answer:** A multi-stage build separates compilation/artifact creation from runtime packaging. Final stages omit build tools and source, reducing size and vulnerabilities.

### Q47. What is a Linux signal in containers?

**Answer:** Signals notify processes to stop or reload. Containers should handle SIGTERM, drain traffic/connections, flush telemetry, and exit before SIGKILL.

### Q48. What is graceful shutdown?

**Answer:** The service stops accepting work, drains existing work, closes resources, flushes logs, and exits. Kubernetes sends preStop hooks and SIGTERM before pod termination.

### Q49. What is an init process?

**Answer:** PID 1 is responsible for process behavior and reaping children. Container runtimes or init tools should handle signals and orphan process cleanup.

### Q50. What is a resource limit?

**Answer:** CPU and memory limits bound container consumption. Memory limits can terminate the process (OOM); CPU limits throttle execution.

### Q51. What is an ephemeral container filesystem?

**Answer:** Container writable layers disappear on restart. Durable data belongs in volumes or external stores.

### Q52. What is OCI?

**Answer:** OCI defines common container image, runtime, and distribution specifications. It enables interoperability across runtimes and registries.

### Q53. What is rootless container execution?

**Answer:** It runs container engines/workloads without root privileges. It improves host isolation but may limit device and filesystem access.

### Q54. What is process namespace?

**Answer:** A namespace isolates process visibility. Containers share their namespace by default only with other members when configured, such as Kubernetes pod share/process settings.

---

## 4. Kubernetes Fundamentals

### Q55. What is Kubernetes?

**Answer:** Kubernetes is a container orchestration platform that reconciles desired workload state. It schedules pods, restarts failed containers, manages networking/storage, scales replicas, and exposes upgrades.

### Q56. What is a pod?

**Answer:** A pod is the smallest Kubernetes deployable unit. Containers in a pod share network namespace and may share volumes. Sidecars should be co-deployed only for tightly coupled behavior.

### Q57. What is a deployment?

**Answer:** A Kubernetes Deployment manages a ReplicaSet and pod template. It supports rolling updates, revisions, replica scaling, and rollback.

### Q58. What is a ReplicaSet?

**Answer:** A ReplicaSet maintains a configured number of matching pod replicas. Deployments manage ReplicaSets for rollout control.

### Q59. What is a StatefulSet?

**Answer:** A StatefulSet manages stable identities and ordered storage for stateful workloads. Databases and queues often use specialized operators rather than plain StatefulSets.

### Q60. What is a DaemonSet?

**Answer:** A DaemonSet ensures a pod runs on selected nodes, commonly for logging, monitoring, security agents, or network plugins.

### Q61. What is a Job?

**Answer:** A Job runs pods until a workload completes successfully. It supports retries and parallelism.

### Q62. What is a CronJob?

**Answer:** A CronJob creates Jobs on schedule. Schedules, timezone, missed schedule policy, concurrency policy, and job history require configuration.

### Q63. What is a Kubernetes Service?

**Answer:** A Service provides stable virtual IP/DNS and load balances traffic to selected pod endpoints. Common types include ClusterIP, NodePort, and LoadBalancer.

### Q64. What is ClusterIP?

**Answer:** ClusterIP exposes a service only inside the cluster. It is the default service type.

### Q65. What is NodePort?

**Answer:** NodePort exposes a service on a port on every node. It is less commonly used directly for public ingress in production.

### Q66. What is LoadBalancer?

**Answer:** A LoadBalancer Service provisions a cloud load balancer. An ingress is often more cost-effective for routing many HTTP services.

### Q67. What is an Endpoint or EndpointSlice?

**Answer:** EndpointSlices track pod IPs selected by a Service. Endpoint data enables kube-proxy or service routing.

### Q68. What is kube-proxy?

**Answer:** kube-proxy configures network forwarding/rules so Services route to endpoints. Modern implementations include iptables or IPVS modes and replacement data planes.

### Q69. What is the Kubernetes API?

**Answer:** The API server validates and serves resource objects. It uses authentication, authorization, admission, persistence, and watches to drive controllers.

### Q70. What is etcd?

**Answer:** etcd is the highly available key-value store backing Kubernetes control-plane state. It requires capacity, snapshots, encryption, access control, and safe upgrades.

### Q71. What is a controller?

**Answer:** A controller repeatedly compares observed state with desired state and reconciles differences. Deployments, Jobs, and controllers use the reconciliation loop.

### Q72. What is desired state?

**Answer:** Desired state is declared resource configuration. Kubernetes continuously reconciles toward it and reports drift/status.

### Q73. What is a label?

**Answer:** Labels are key-value metadata used for selection and grouping. They should identify stable dimensions such as app, component, environment, and owner.

### Q74. What is a selector?

**Answer:** A selector chooses resources based on labels. Overlapping selectors can route unintended pods and cause incidents.

### Q75. What is a namespace?

**Answer:** A namespace provides logical isolation for names, RBAC, resource quotas, and network scope. It is not a hard security boundary by itself.

### Q76. What is a ConfigMap?

**Answer:** A ConfigMap stores non-secret configuration. It can be mounted or injected as environment variables.

### Q77. What is a Secret in Kubernetes?

**Answer:** A Secret stores sensitive values with Kubernetes API controls. Base64 is encoding, not encryption. Use external secret providers and encryption at rest.

### Q78. What is a PersistentVolume?

**Answer:** A PV is cluster storage provisioned and made consumable independently of one pod. Cloud storage must support access mode, durability, and restore requirements.

### Q79. What is a PersistentVolumeClaim?

**Answer:** A PVC requests storage capacity and type. A pod mounts the claimed volume.

### Q80. What is a StorageClass?

**Answer:** A StorageClass defines dynamically provisioned storage properties such as type, reclaim policy, IOPS, and encryption.

### Q81. What is RBAC?

**Answer:** Role-Based Access Control defines which identities can perform which actions on resources. Prefer least privilege and namespaced Roles over broad ClusterRoles.

### Q82. What is a ServiceAccount?

**Answer:** A ServiceAccount is a workload identity. Pods use tokens or cloud workload identity federation to access APIs and secret managers.

### Q83. What is a network policy?

**Answer:** A network policy controls allowed pod ingress/egress. It requires a compatible CNI and should default to deny only after application dependencies are understood.

### Q84. What is an admission controller?

**Answer:** Admission controllers validate or mutate API objects before persistence. Pod Security Admission, policy engines, and webhooks can enforce standards.

### Q85. What is a resource quota?

**Answer:** A quota limits aggregate namespace resources, object counts, or storage. It prevents one namespace from exhausting cluster capacity.

### Q86. What is a LimitRange?

**Answer:** A LimitRange provides/defaults or constrains per-container and pod resource requests/limits in a namespace.

### Q87. What is a liveness probe?

**Answer:** It restarts a container when the application is unhealthy. The probe should test process health, not dependency availability.

### Q88. What is a readiness probe?

**Answer:** It removes an instance from Service endpoints until ready. Model loading, data, and downstream dependencies belong in readiness decisions.

### Q89. What is a startup probe?

**Answer:** A startup probe disables liveness/readiness until startup completes. It is useful for slow model loading.

### Q90. What is a preStop hook?

**Answer:** A preStop hook runs before SIGTERM, commonly to drain traffic or deregister. It is bounded by termination grace period.

### Q91. What is terminationGracePeriodSeconds?

**Answer:** It limits how long Kubernetes waits for pod termination before forced deletion. Streaming, in-flight inference, or cleanup should fit within it.

---

## 5. Kubernetes Scheduling and Scaling

### Q92. What is a node?

**Answer:** A node is a worker machine running kubelet and runtime. It hosts pods and reports capacity/health to the control plane.

### Q93. What is kubelet?

**Answer:** kubelet runs on nodes, starts container specs, reports status, and executes probes. It communicates with the API server and runtime.

### Q94. What is the scheduler?

**Answer:** The scheduler assigns unscheduled pods to nodes based on resources, affinity, taints, topology, volume access, and policies.

### Q95. What is node selector?

**Answer:** A nodeSelector pins pods to nodes with matching labels. It is simple but less expressive than node affinity.

### Q96. What is node affinity?

**Answer:** Affinity expresses required or preferred node placement, including GPU, region, zone, or instance type.

### Q97. What is pod affinity?

**Answer:** Pod affinity co-locates pods; anti-affinity spreads them apart. It helps cache locality or availability but can introduce scheduling constraints.

### Q98. What is a taint?

**Answer:** A taint prevents pods from scheduling on a node unless they have a matching toleration. It is used for dedicated or special hardware.

### Q99. What is a toleration?

**Answer:** A toleration allows a pod to be considered for a tainted node. It does not by itself select that node.

### Q100. What is topology spread constraint?

**Answer:** It controls pod distribution across zones or nodes for availability. It must account for topology domains and capacity.

### Q101. What is pod disruption budget?

**Answer:** A PDB limits voluntary disruption during node drains or upgrades. It does not stop node failure or emergency eviction.

### Q102. What is Horizontal Pod Autoscaler?

**Answer:** HPA changes replica count based on CPU, memory, custom, or external metrics. It uses target utilization and stabilization policies.

### Q103. What is Vertical Pod Autoscaler?

**Answer:** VPA adjusts pod request/limit recommendations or values. Restart-on-change behavior and request/limit compatibility matter.

### Q104. What is Cluster Autoscaler?

**Answer:** Cluster Autoscaler adjusts node count to pod demand and scale-down feasibility. GPU/autoscaling configuration requires careful capacity and cost limits.

### Q105. What is KEDA?

**Answer:** KEDA scales Kubernetes workloads from event sources such as queue depth, Kafka lag, Prometheus, or cloud metrics. It can scale to/from zero.

### Q106. What is scale to zero?

**Answer:** Scale to zero removes workload replicas with no demand. It saves cost but adds cold-start latency and needs compatible autoscalers/readiness.

### Q107. What is surge in a rolling update?

**Answer:** Surge allows extra pods during rollout. `maxSurge` and `maxUnavailable` control speed and capacity. GPU workloads may require enough extra capacity.

### Q108. What is a rolling update revision?

**Answer:** A Deployment revision represents pod template state and allows rollout history/rollback. Rollback still requires compatible configuration and data.

### Q109. What is a deployment strategy for GPU models?

**Answer:** Drain capacity carefully, pin GPU/instance selectors, warm model replicas, set slow rolling limits, and require readiness after model load. Avoid scale-down before in-flight work drains.

---

## 6. Helm and GitOps

### Q110. What is Helm?

**Answer:** Helm packages Kubernetes manifests as charts with templates and values. Charts enable reusable deployments across environments.

### Q111. What is a Helm release?

**Answer:** A Helm release is an installed chart instance with configuration and rendered resources. Upgrade/rollback history is stored according to Helm configuration.

### Q112. What is a Helm values file?

**Answer:** It supplies environment-specific chart configuration. Secrets should come from external secret managers or protected sealed/encrypted values.

### Q113. What is a template versus manifest?

**Answer:** A template contains parameterized YAML; a manifest is rendered Kubernetes resource YAML.

### Q114. What is GitOps?

**Answer:** GitOps makes Git the declarative source of desired infrastructure/application state. An operator reconciles it continuously and reports drift.

### Q115. What is Argo CD or Flux?

**Answer:** Argo CD and Flux continuously synchronize Git or OCI configuration to clusters. They support approvals, drift detection, rollbacks, and environment promotion.

### Q116. What is configuration drift in GitOps?

**Answer:** Live resources differ from Git. The controller detects and reconciles or alerts, though manual changes should be restricted.

### Q117. What is progressive delivery?

**Answer:** Progressive delivery combines GitOps/IaC with gradual rollout, experiments, metrics, and automatic promotion or rollback.

### Q118. What is a Helm chart rollback versus application rollback?

**Answer:** A chart rollback restores resource configuration; an application rollback restores the application artifact. Both may be needed and database compatibility can prevent one-sided rollback.

---

## 7. Observability

### Q119. What is observability?

**Answer:** Observability uses logs, metrics, traces, and events to understand runtime state and diagnose unknown failures.

### Q120. What are the three telemetry pillars?

**Answer:** Logs are discrete events; metrics are time-series measurements; traces link operations across services. Events/profiles and application-specific data add context.

### Q121. What is an SLI?

**Answer:** A Service Level Indicator is a measured service property, such as success rate or P95 latency.

### Q122. What is an SLO?

**Answer:** A Service Level Objective is a target for an SLI, such as 99.9% successful requests in 30 days.

### Q123. What is an SLA?

**Answer:** An SLA is an agreement, often contractual, with consequences for missing targets. Teams commonly use SLOs internally and SLAs externally.

### Q124. What is an error budget?

**Answer:** An error budget is allowed unreliability, usually 1 minus SLO. It helps balance release velocity and reliability.

### Q125. What is P50/P95/P99 latency?

**Answer:** P95 means 95% of requests complete faster than that threshold. Tail percentiles expose slow users and dependency issues; P50 alone hides tail pain.

### Q126. What is a RED metric?

**Answer:** RED is Request rate, Errors, and Duration. It is a useful baseline for services.

### Q127. What is USE?

**Answer:** USE is Utilization, Saturation, and Errors for resources such as CPU, memory, disk, and GPU.

### Q128. What is an alert versus a dashboard?

**Answer:** Dashboards support investigation. Alerts notify owners when service impact or an actionable condition crosses a threshold.

### Q129. What is alert fatigue?

**Answer:** Excessive or low-signal alerts reduce response. Alerts need severity, runbook, ownership, deduplication, grouping, and actionable symptoms.

### Q130. What is correlation/trace ID?

**Answer:** A trace ID follows a request through API gateway, service, retrieval, model provider, queue, and tool calls. It should not contain secret or sensitive payload data.

### Q131. What is structured logging?

**Answer:** Structured logs use machine-readable fields such as timestamp, level, trace ID, status, and model version. It improves filtering and redaction.

### Q132. What should AI services log?

**Answer:** Request status, model/provider/prompt versions, latency, tokens, queue depth, retrieval document IDs, cache hit, guardrail result, cost, and trace ID. Do not log raw secrets or unauthorized prompt content.

### Q133. What is sampling?

**Answer:** Sampling retains a subset of telemetry for cost control. Implement tail-based tracing or quality sampling for errors and important AI outcomes.

### Q134. What is cardinality?

**Answer:** Cardinality is the number of unique metric label combinations. Tenant/user/request IDs are high-cardinality and should not be default metric labels.

### Q135. What is a runbook?

**Answer:** A runbook gives responders diagnosis steps, rollback commands, escalation, and verification for a known failure.

### Q136. What is an incident review?

**Answer:** A blameless review documents impact, timeline, contributing factors, detection, recovery, root causes, and action items. It avoids changing processes only after severe incidents.

---

## 8. Security and Reliability

### Q137. What is least privilege?

**Answer:** Identities receive only permissions required for their role. It limits damage from compromised credentials, workloads, and containers.

### Q138. What is a workload identity?

**Answer:** A workload identity is the service identity used for cloud authentication, separate from user credentials. Kubernetes service accounts can federate to cloud roles.

### Q139. What is a private endpoint?

**Answer:** It gives private network access to a cloud service instead of public routing. It is useful for databases, registries, model endpoints, and secret stores.

### Q140. What is network segmentation?

**Answer:** Segmentation restricts traffic by trust zone. Use VPC/VNet boundaries, subnets, network policies, private DNS, and service endpoints.

### Q141. What is defense in depth?

**Answer:** Multiple independent safeguards protect systems: authentication, authorization, encryption, network policy, input validation, auditing, and monitoring.

### Q142. What is supply-chain security?

**Answer:** It protects source, dependencies, builds, images, signing, registry, and deployment process. Pin and scan dependencies, verify provenance, and restrict who can publish.

### Q143. What is SBOM?

**Answer:** A Software Bill of Materials lists components in an application or image. It supports vulnerability response and compliance.

### Q144. What is container image scanning?

**Answer:** Scanning identifies known vulnerabilities and misconfigurations. Severity/context should determine patching and admission policy.

### Q145. What is signing?

**Answer:** Signing proves artifact origin and integrity. Admission policies can require images to come from approved registries and valid signatures.

### Q146. What is encryption in transit?

**Answer:** TLS/mTLS encrypts data while moving between services and users. It does not guarantee authorization or application correctness.

### Q147. What is encryption at rest?

**Answer:** It protects stored data, volumes, objects, backups, and secrets using keys. Key management, rotation, and access logs matter.

### Q148. What is key management?

**Answer:** Key management covers generation, storage, use, rotation, revocation, and audit of cryptographic keys. Prefer managed KMS/HSM services.

### Q149. What is RBAC versus identity policy?

**Answer:** Kubernetes RBAC controls Kubernetes resources. Cloud IAM controls cloud APIs/resources. Both may apply to a workload.

### Q150. What is a pod security standard?

**Answer:** Pod Security Standards define baseline/restricted controls such as root prohibition, privilege escalation, host namespace, volume, and Linux capabilities.

### Q151. What is a network policy default deny?

**Answer:** Default deny blocks all unapproved pod traffic and then permits explicit dependencies. DNS, ingress, monitoring, and egress should be included.

### Q152. What is backup?

**Answer:** A backup is a recoverable copy of state. It must be restorable, encrypted, isolated, periodically tested, and limited by retention.

### Q153. What is disaster recovery?

**Answer:** Disaster recovery restores workloads after a major outage or region loss. It includes RTO, RPO, runbooks, region replication, DNS, and tested failover.

### Q154. What is RTO?

**Answer:** Recovery Time Objective is how quickly service must recover.

### Q155. What is RPO?

**Answer:** Recovery Point Objective is the maximum tolerable data loss in time.

### Q156. What is a single point of failure?

**Answer:** A component whose failure stops the service. It is removed by redundancy, replicas, zones/regions, queues, and graceful fallback.

### Q157. What is high availability?

**Answer:** High availability keeps service operating through component failures. It requires redundant components, failover automation, health checks, capacity, and tested recovery.

### Q158. What is failover?

**Answer:** Failover redirects traffic or state to a standby healthy instance/system. It may be active-passive or active-active.

### Q159. What is chaos engineering?

**Answer:** Controlled experiments inject failure to validate resilience assumptions. Start with small blast radius and strong rollback.

### Q160. What is circuit breaker?

**Answer:** A circuit breaker stops repeated calls to unhealthy dependencies and enables fallback. It uses failure thresholds and cooldown state.

### Q161. What is bulkhead?

**Answer:** A bulkhead isolates resources or concurrency to prevent one workload from exhausting all capacity. It is often implemented with pools and queues.

### Q162. What is retry storm?

**Answer:** A retry storm multiplies traffic during outage and worsens it. Bound attempts, add jitter/backoff, and use retry budgets/circuit breakers.

### Q163. What is rate limiting?

**Answer:** Rate limiting controls request volume by key or tenant. It protects downstream systems and defines overload behavior.

### Q164. What is backpressure?

**Answer:** Backpressure prevents producers from overwhelming workers. Use bounded queues, concurrency limits, and explicit overload responses.

### Q165. What is graceful degradation?

**Answer:** The service maintains partial value using cache, smaller model, rules, or human escalation when dependencies fail.

### Q166. What is idempotency?

**Answer:** Repeating an operation with the same idempotency key produces the same result/effect. It is required for safe retries and async jobs.

### Q167. What is eventual consistency?

**Answer:** Data becomes consistent after propagation or reconciliation. AI services should define freshness and stale-data behavior rather than assuming immediately strong consistency.

### Q168. What is data residency?

**Answer:** Data residency defines where data may be stored/processed. Cloud region, provider, logging, retrieval, model training, and backups must be assessed.

---

## 9. GCP Deployment

### Q169. What compute services can run AI workloads on GCP?

**Answer:** Common options are Compute Engine for VM/GPU control, GKE for Kubernetes, Cloud Run for stateless containers, and Vertex AI for managed ML training/serving.

### Q170. What is the difference between GKE and Cloud Run?

**Answer:** GKE provides Kubernetes control, GPU/worker flexibility, and complex topology. Cloud Run provides managed stateless containers and autoscaling with less cluster operation.

### Q171. What is Cloud Run?

**Answer:** Cloud Run runs containerized HTTP services and scales instances from zero based on requests. It is suitable for API proxies, lightweight inference, and event services.

### Q172. What are Cloud Run limits and considerations?

**Answer:** Consider request timeout, memory/CPU, concurrency, cold start, GPUs/regions availability, statelessness, and event-driven runtime. CPU/GPU workloads must fit Cloud Run supported options.

### Q173. What is Cloud Run Jobs?

**Answer:** Cloud Run Jobs runs finite tasks to completion, useful for batch inference or preprocessing. It supports retries and task parallelism.

### Q174. What is GKE?

**Answer:** GKE manages Kubernetes control plane and node pools. It supports GPUs, private clusters, Workload Identity, autoscaling, managed upgrades, and network policies.

### Q175. What is GKE Autopilot?

**Answer:** Autopilot manages underlying nodes and capacity while users operate pods/workloads. It reduces node management but limits some node-level control.

### Q176. What is GKE Standard?

**Answer:** GKE Standard exposes node pools and node configuration. It offers more flexibility for GPUs and custom networking at higher operational responsibility.

### Q177. What is Workload Identity on GCP?

**Answer:** Workload Identity Federation connects Kubernetes ServiceAccounts to Google IAM identities, avoiding downloaded service-account keys.

### Q178. How do GCP IAM roles work?

**Answer:** Identities receive roles containing permissions on resources/folders/projects/organizations. Prefer custom/least-privilege roles and resource-level bindings.

### Q179. What is Google Artifact Registry?

**Answer:** Artifact Registry stores Docker/OCI, language, and OS artifacts. It supports IAM, scanning, retention, and regional/multi-region location.

### Q180. What is Container Registry deprecation concern?

**Answer:** GCR is legacy in favor of Artifact Registry. Production pipelines should use regional Artifact Registry and immutable digests.

### Q181. What is Cloud Build?

**Answer:** Cloud Build executes CI builds and container images on managed workers. Trigger filters, substitutions, service accounts, secret access, and artifact attestations need configuration.

### Q182. What is Cloud Deploy?

**Answer:** Cloud Deploy is managed continuous delivery for GKE, Cloud Run, and Compute Engine with promotion pipelines, rollout status, and approvals.

### Q183. What is Vertex AI?

**Answer:** Vertex AI provides managed dataset, training, pipeline, feature, experiment, model registry, endpoint, evaluation, and monitoring capabilities.

### Q184. What is a Vertex AI Endpoint?

**Answer:** It serves a deployed model through managed prediction infrastructure. It supports traffic splits, autoscaling, min replicas, accelerator type, logging, and versions.

### Q185. When use Vertex AI versus GKE?

**Answer:** Vertex AI simplifies standard managed training/online serving. GKE gives control over custom runtimes, long-lived stateful components, batching, agents, and complex networking.

### Q186. What is Vertex AI Pipeline?

**Answer:** It orchestrates model workflow components and artifacts, commonly built in KFP or declarative pipeline specs.

### Q187. What is Vertex AI Feature Store?

**Answer:** It manages reusable features with online/offline serving and point-in-time patterns. The exact product and APIs vary by platform version.

### Q188. What is Cloud Storage in ML?

**Answer:** Cloud Storage stores datasets, checkpoints, models, prompts, logs, and artifacts. Use lifecycle, access logs, versioning, IAM, retention, and region controls.

### Q189. What is BigQuery used for in ML?

**Answer:** BigQuery serves as analytics/feature data warehouse and can invoke ML or export data to training pipelines. Validate point-in-time joins and data leakage.

### Q190. What is Pub/Sub?

**Answer:** Pub/Sub is managed asynchronous messaging. It decouples producers and inference workers and supports retries, dead-letter topics, and backlog scaling.

### Q191. What is Cloud Tasks?

**Answer:** Cloud Tasks provides HTTP task queues with scheduling/retries. It is useful for controlled job dispatch rather than large event fan-out.

### Q192. What is Secret Manager on GCP?

**Answer:** Secret Manager stores versioned secrets with IAM and audit logging. Workloads retrieve authorized versions at startup/runtime.

### Q193. What is Cloud KMS?

**Answer:** Cloud KMS creates/manages cryptographic keys and integrates with encryption, signing, and secret workflows.

### Q194. What is VPC networking on GCP?

**Answer:** A VPC provides global private network routing. Subnets, firewall rules, private Google access, Cloud NAT, and Serverless VPC egress control connectivity.

### Q195. What is Cloud NAT on GCP?

**Answer:** Cloud NAT allows private workloads to initiate internet connections without public IPs. It requires address/port planning and logs.

### Q196. What is Cloud Load Balancing?

**Answer:** It distributes traffic with global or regional managed load balancers. It supports HTTPS, health checks, URL routing, and backends.

### Q197. What is Cloud CDN on GCP?

**Answer:** It caches eligible public content at edge locations. AI response caching should include authorization, tenant, model, prompt, freshness, and privacy rules.

### Q198. What is Cloud Armor?

**Answer:** Cloud Armor provides DDoS protection and WAF-style policies. It can restrict IPs, regions, request types, and managed threat signatures.

### Q199. What is GCP monitoring?

**Answer:** Cloud Monitoring collects metrics, dashboards, uptime checks, and alerts. Cloud Logging centralizes logs and log-based metrics.

### Q200. What is Cloud Trace?

**Answer:** Cloud Trace tracks distributed request latency and spans. Use trace sampling and redaction for AI prompts.

### Q201. What is GCP audit logging?

**Answer:** Admin Activity, Data Access, System Event, and Policy Denied logs record API access or control-plane operations. Retention and export require configuration.

### Q202. What is GCP deployment rollouts for GKE?

**Answer:** Use Helm/Kustomize/GitOps, rolling strategy, HPA, PDB, readiness, and Cloud Deploy. Canary with traffic service weights or Istio/managed gateways.

### Q203. How do you secure GKE for AI workloads?

**Answer:** Use private clusters, Workload Identity, minimal RBAC, network policies, Binary Authorization, secret manager, private registries, encrypted etcd/disks, and restricted public ingress.

### Q204. How do you deploy GPUs on GKE?

**Answer:** Create GPU node pools, install drivers, add tolerations/node selectors or affinity, request GPU resources, monitor utilization/OOM, and set PDB/surge carefully.

### Q205. How do you deploy GPUs on Vertex AI?

**Answer:** Select accelerator type/count and machine shape, deploy model, configure min replicas and autoscaling, and test latency/cost. Use warm replicas for cold-start-sensitive workloads.

---

## 10. Azure Deployment

### Q206. What compute services run AI workloads on Azure?

**Answer:** Azure VM/VM Scale Sets provide control, AKS provides Kubernetes, Azure Container Apps provides managed containers, Azure Functions provides event/serverless functions, and Azure AI Foundry/ML provides managed AI.

### Q207. What is AKS?

**Answer:** AKS is managed Kubernetes. Microsoft operates control plane while users configure node pools, RBAC, networking, workloads, and upgrades.

### Q208. What is Azure Container Apps?

**Answer:** Container Apps is a serverless container platform based on Kubernetes primitives. It supports scale-to-zero, HTTP, event-driven scaling, revisions, Dapr/KEDA, and managed ingress.

### Q209. When use AKS versus Container Apps?

**Answer:** AKS suits custom networking, operators, complex GPU scheduling, and full Kubernetes control. Container Apps suits bounded microservices and event workloads with lower cluster operations.

### Q210. What is Azure Functions?

**Answer:** Azure Functions runs event-triggered functions in consumption or premium plans. It suits webhooks, lightweight preprocessing, and jobs, but may be unsuitable for long-running GPU inference.

### Q211. What is Azure App Service?

**Answer:** App Service hosts web apps/APIs in managed Linux or Windows runtimes. It supports slots, autoscale, deployment slots, managed identity, and container hosting.

### Q212. What is Azure AI Foundry/ML?

**Answer:** It provides model catalog, prompt assets, projects, training, registry, deployments, monitoring, evaluation, and managed inference. Exact naming and APIs may vary across current Azure releases.

### Q213. What is a managed online endpoint in Azure ML?

**Answer:** It is a managed deployment for online prediction with model/environment, instance type/count, scaling, traffic, logging, and authentication.

### Q214. What is Azure Container Registry?

**Answer:** ACR stores and manages private container images and OCI artifacts. It supports geo-replication, content trust/signing, tasks, private endpoints, and vulnerability scanning.

### Q215. What is Azure Managed Identity?

**Answer:** Managed Identity gives Azure resources a platform-managed service identity for Azure RBAC and Key Vault access, reducing secrets.

### Q216. What is workload identity federation in AKS?

**Answer:** It binds Kubernetes ServiceAccounts to Microsoft Entra identities. Pods receive short-lived federated credentials instead of embedded secrets.

### Q217. What is Microsoft Entra ID?

**Answer:** Entra ID provides identity for users and workloads, SSO, service principals, managed identities, conditional access, and federated credentials.

### Q218. What is Azure RBAC?

**Answer:** It grants actions on Azure resources through roles assigned to users/groups/workloads. Scope can be management group, subscription, resource group, or resource.

### Q219. What is Azure Key Vault?

**Answer:** Key Vault stores secrets, keys, and certificates with access policies/RBAC, versioning, rotation, HSM options, private endpoints, and auditing.

### Q220. What is Azure Blob Storage?

**Answer:** Blob Storage stores object data such as datasets and models. ADLS Gen2 adds hierarchical namespace and analytics integration.

### Q221. What is Azure Service Bus?

**Answer:** Service Bus provides queues/topics for reliable enterprise messaging, retries, sessions, and dead-letter queues.

### Q222. What is Azure Event Hubs?

**Answer:** Event Hubs is a high-throughput event streaming platform commonly used for telemetry and distributed event pipelines.

### Q223. What is Azure Event Grid?

**Answer:** Event Grid routes event notifications with publish/subscribe semantics and retry/dead-letter options.

### Q224. What is Azure Event Hubs versus Kafka?

**Answer:** Event Hubs provides Kafka protocol compatibility and Azure-managed operations. Native Kafka also remains available on AKS or third-party-managed services.

### Q225. What is Azure Cosmos DB?

**Answer:** Cosmos DB is globally distributed multi-model database with configurable consistency and low latency. It suits metadata, sessions, tenant state, and chat state.

### Q226. What is Azure SQL/SQL MI/PostgreSQL?

**Answer:** Azure SQL and managed database services provide managed relational engines with backup, HA, scaling, private endpoints, and RBAC/integrated authentication.

### Q227. What is Azure API Management?

**Answer:** APIM provides gateway, API catalog, auth, quotas, rate limits, policies, tracing, and portal capabilities for internal/external APIs.

### Q228. What is Azure Application Gateway?

**Answer:** Application Gateway is a regional layer-7 load balancer with routing, TLS, WAF, and health checks.

### Q229. What is Azure Front Door?

**Answer:** Front Door is a global application entry point with CDN/WAF/routing and accelerated content delivery across regions.

### Q230. What is Azure Load Balancer?

**Answer:** Azure Load Balancer provides network-level distribution at layer 4. Application Gateway/Front Door are layer 7 alternatives.

### Q231. What is Azure Private Link?

**Answer:** Private Link exposes Azure PaaS resources through private endpoint IP addresses, keeping traffic off the public internet.

### Q232. What is Azure Virtual Network?

**Answer:** A VNet provides private networking and segmentation through subnets, NSGs, routes, NAT gateways, private DNS, and peering.

### Q233. What is an NSG?

**Answer:** A Network Security Group filters inbound/outbound IP/protocol/port traffic at subnet or NIC level.

### Q234. What is Azure NAT Gateway?

**Answer:** NAT Gateway gives private workloads controlled outbound internet connectivity with predictable source IP and egress scale.

### Q235. What is Azure Monitor?

**Answer:** Azure Monitor collects metrics/logs, dashboards, alerts, Application Insights telemetry, and diagnostic settings.

### Q236. What is Application Insights?

**Answer:** Application Insights traces application requests/dependencies, failures, telemetry, availability, and live performance. Correlation IDs can trace AI workflows.

### Q237. What is Log Analytics?

**Answer:** Log Analytics stores Kusto-queryable logs for Azure resources and applications.

### Q238. What is Azure Resource Manager?

**Answer:** ARM is the Azure resource management plane. Deployments use ARM templates or Bicep and enforce consistency and RBAC.

### Q239. What is Bicep?

**Answer:** Bicep is Azure's declarative domain-specific IaC language compiled to ARM. It is preferred for many Azure native deployments.

### Q240. What is Azure DevOps?

**Answer:** Azure DevOps provides Repos, Pipelines, Boards, Test Plans, and Artifacts for CI/CD. Pipelines use agents, service connections, approvals, and variable groups.

### Q241. What is GitHub Actions on Azure?

**Answer:** GitHub Actions can build/test/deploy to Azure using OIDC federated credentials and action integrations. Azure-specific deployment can use managed identities or service connections.

### Q242. What is OIDC deployment authentication?

**Answer:** OIDC lets CI obtain short-lived cloud credentials based on repository/workflow identity, avoiding stored cloud secrets.

### Q243. What is Azure deployment slot?

**Answer:** App Service slots run staged versions and support controlled slot swap. Slot-specific settings and post-swap validation prevent wrong configuration.

### Q244. What is Azure Container Apps revision?

**Answer:** A revision is an immutable snapshot of a Container App configuration. Traffic splitting can compare revisions.

### Q245. What is AKS Automatic or cluster profile?

**Answer:** Azure-managed AKS profiles reduce operational tasks such as node provisioning and updates. Confirm features, node customization, networking, and cost constraints.

### Q246. How do you deploy GPU workloads on AKS?

**Answer:** Use GPU node pools with drivers/device plugins, taints/tolerations, node selectors/affinity, GPU resource requests, PDB, and capacity-aware rolling deployments.

### Q247. How do you use private ACR with AKS?

**Answer:** Use private endpoints/ACR subnet access, managed identity plus AcrPull role, and private cluster DNS. Avoid static registry passwords.

### Q248. How do you roll out Azure AI/ML endpoints safely?

**Answer:** Use versions/deployments and traffic weights, shadow/canary traffic, model registry, scale settings, probes/logging, and SLO/guardrails before promotion.

### Q249. How do you secure AKS for AI workloads?

**Answer:** Private cluster/APIServer, Entra RBAC and workload identity, Pod Security, network policies, ACR private endpoints, Key Vault provider, Microsoft Defender, and private ingress.

### Q250. What is Azure Policy for Kubernetes?

**Answer:** Azure Policy integrates policy enforcement/admission using Gatekeeper or built-in AKS capabilities for security, naming, resource, and configuration controls.

---

## 11. GCP versus Azure Deployment Comparison

### Q251. How does GKE compare with AKS?

**Answer:** GKE uses Google-native APIs and Workload Identity. AKS uses Microsoft Entra and Azure networking/IAM. Both provide managed control planes, node pools, autoscaling, private clusters, and Helm/GitOps compatibility.

### Q252. How do serverless containers compare?

**Answer:** GCP Cloud Run and Azure Container Apps scale HTTP containers with limited infrastructure work. Their runtime limits, revision behavior, KEDA, networking, and regional GPU support differ.

### Q253. How does Artifact Registry compare with ACR?

**Answer:** Both store private OCI artifacts and integrate cloud IAM/scanning. Artifact Registry is Google-native; ACR has Azure-native geo-replication, tasks, and private endpoints.

### Q254. How does Cloud Run compare with Azure App Service?

**Answer:** Cloud Run is container-first and scale-to-zero oriented. App Service provides managed language runtimes plus containers and deployment slots.

### Q255. How do GCP IAM and Azure RBAC differ?

**Answer:** GCP IAM roles bind principals to resources/folders/projects/orgs. Azure RBAC assigns role definitions at management-group/subscription/resource-group/resource scope. Both require least privilege and workload identities.

### Q311. How does Vertex AI compare with Azure ML/Fully Managed AI?

**Answer:** Both offer managed training, registry, evaluation, and online endpoints. Platform SDK, networking, data integration, model catalog, and governance/quotas vary. Avoid multi-cloud lock-in through an abstraction.

---

## 12. Kubernetes AI/ML Patterns

### Q256. How do you deploy a FastAPI model on Kubernetes?

**Answer:** Build a non-root immutable image, load model in startup/lifespan, expose a Service/Ingress, configure readiness only after model load, set requests/limits, PDB, HPA, graceful drain, metrics, and secrets/workload identity.

### Q257. How do you configure Kubernetes resources for GPU inference?

**Answer:** Set GPU limits/requests according to platform scheduler support, CPU/memory requests for preprocessors, topology/affinity, queue limits, PDB, and replica/surge settings.

### Q258. How do you scale an embedding service?

**Answer:** HPA on queue/RPS/latency/custom metrics; batch requests; cap concurrency; keep embedding model cache warm; and scale workers independently from API proxy.

### Q259. How do you scale a queue-based model worker?

**Answer:** Use KEDA/HPA based on queue backlog or lag, set max replica/lease limits, make jobs idempotent, handle poison messages, and scale node pools independently.

### Q260. How do you deploy an LLM with large memory?

**Answer:** Use dedicated GPU/high-memory node pools, resource limits, model sharding/parallelism, KV-cache limits, PDB/readiness, preloading/warmup, and bounded concurrency.

### Q261. What is Kubernetes autoscaling from GPU utilization?

**Answer:** GPU metrics can scale replicas but utilization alone may not reflect request queue or memory/KV pressure. Combine GPU, concurrency, queue depth, and latency signals.

### Q262. How do you handle node GPU failure?

**Answer:** Detect pod OOM/crash, mark node unhealthy, drain/schedule elsewhere, alert with GPU/node/model details, and prevent over-scheduling. Replica capacity must survive loss.

### Q263. How do you perform model deployment without downtime?

**Answer:** Deploy a new pod/template/replicaset, wait for readiness, use rolling/canary traffic, drain old pods, and roll back. Keep API/data backward-compatible.

### Q264. How do you manage model/config files on Kubernetes?

**Answer:** Store small config in ConfigMaps and large artifacts in object storage or mounted volume. Download and verify artifacts into init containers or startup, and include digest/version checks.

### Q265. Should model weights be baked into container images?

**Answer:** It is reproducible but creates large images and slow pulls. Separate immutable artifact storage is better for frequent model updates, but baked images simplify cold starts and offline operation.

### Q266. How do init containers help AI workloads?

**Answer:** Init containers download/verify model artifacts, warm caches, or migrate state before app containers start. They should be bounded, retry-safe, and authenticated.

### Q267. How do you isolate tenants on Kubernetes?

**Answer:** Use namespace/RBAC/network policy, tenant-specific secrets/endpoints, workload separation when required, and authorization at every retrieval/tool. Namespace alone is insufficient.

### Q268. How do you deploy RAG components?

**Answer:** Separate ingestion workers, vector database, reranker, API, and model serving. Apply independent autoscaling, storage ownership, retries, ACL, and data/index versioning.

### Q269. How do you update a vector index safely?

**Answer:** Build in a new index version, validate retrieval metrics, switch reads atomically, retain rollback version, and reconcile stale/deleted documents. Re-embed only for compatible model changes.

### Q270. How do you drain long-running LLM streams?

**Answer:** Stop new traffic, wait or cancel active streams based on grace period, propagate termination through provider clients, flush telemetry, and use preStop to coordinate Service endpoint removal.

### Q271. What are Pod overhead and resource requests?

**Answer:** Pod overhead is runtime/sidecar capacity not directly in containers. Accurate request values prevent overpacking; limits prevent noisy neighbors.

### Q272. How do you prevent a single pod from exhausting GPU memory?

**Answer:** Set hard batch/context limits, concurrency sematics, memory reservations, dedicated GPU instances, and admission scheduling. Kubernetes memory limits do not always control accelerator VRAM.

### Q273. How do you use external secrets on Kubernetes?

**Answer:** External Secrets, Secrets Store CSI, or cloud native providers synchronize authorized cloud secrets into Kubernetes or mount them directly. Grant only workload identities access.

### Q274. What is Kubernetes model registry integration?

**Answer:** CI/CD resolves a model digest, verifies signature/metadata, deploys a pinned chart/image/artifact, records lineage, and promotes traffic with health checks.

### Q275. How do you perform blue-green Kubernetes rollout?

**Answer:** Run separate deployments/services or revisions, validate green, switch ingress/service/traffic weight, keep old capacity for rollback, and reconcile config/data compatibility.

---

## 13. CI/CD Pipeline Questions

### Q276. What stages should an AI deployment pipeline include?

**Answer:** Source/secret checks, dependency/model artifact build, unit/integration tests, quality evaluation, security scan/signing, environment promotion, infrastructure deploy, canary, and rollback.

### Q277. What is a pipeline agent?

**Answer:** A pipeline agent executes CI jobs. It should be isolated, ephemeral, least-privileged, patched, and never contain reusable cloud secrets/model credentials.

### Q278. What is artifact promotion?

**Answer:** The same signed, digest-pinned artifact moves between environments. Configuration changes rather than rebuilding code.

### Q279. What is a deployment approval?

**Answer:** A designated person/system approves promotion based on tests, risk, release window, owner, and policy. Automated gates should cover objective criteria.

### Q280. What is build provenance?

**Answer:** Provenance identifies source commit, builder, dependencies, parameters, and steps. It supports audit and signing.

### Q281. What is attestation?

**Answer:** Attestation is verifiable metadata asserting that a build/test/signature/scan occurred. Admission can evaluate attestations before deployment.

### Q282. What is binary authorization?

**Answer:** Binary Authorization requires images to be signed or satisfy attestation/policy before GKE deployment.

### Q283. What is supply-chain Levels for Software Artifacts (SLSA)?

**Answer:** SLSA is a framework for progressively stronger build provenance and tamper resistance.

### Q284. What is a protected environment?

**Answer:** It restricts who can deploy and whether approval, branch, or agent conditions are required. Production secrets should only be accessible in protected environments.

### Q285. What is a pipeline secret leak?

**Answer:** Credentials appear in logs, variables, artifacts, source, cache, or build context. Rotation, access review, secret scanning, and least privilege are immediate actions.

### Q286. What is a cache in CI?

**Answer:** CI cache stores dependencies/build outputs for reuse. It must be keyed by lockfiles/environment and cannot serve production secrets or untrusted mutable artifacts.

### Q287. What is a matrix build?

**Answer:** A matrix runs combinations of versions/platforms. It scales test coverage but must balance runtime and cost.

### Q288. What is trunk-based versus GitFlow deployment?

**Answer:** Trunk-based development promotes small frequent changes to a mainline; GitFlow uses branches/releases. The delivery system and quality gates matter more than branch theology.

### Q289. What is a deploy freeze?

**Answer:** A freeze restricts production changes during sensitive periods or incidents. It should be exception-based and time-bounded.

### Q290. What is post-deployment verification?

**Answer:** Tests and telemetry validate the deployed artifact after rollout. Failure should trigger canary rollback or escalation.

---

## 14. Cost and Capacity

### Q291. What is right-sizing?

**Answer:** Right-sizing chooses resources that satisfy performance and reliability without excess cost. Measure CPU, memory, GPU, IOPS, P95 latency, and concurrency.

### Q292. What is autoscaling versus overprovisioning?

**Answer:** Autoscaling changes capacity with demand. Overprovisioning reserves peak capacity continuously. Hybrid policies can protect tail latency while controlling cost.

### Q293. What is spot/preemptible capacity?

**Answer:** Discounted capacity can stop without long notice. Use it for retraining, batch inference, or replica bursts with checkpointing and graceful disruption.

### Q294. What is reserved or committed capacity?

**Answer:** It discounts predictable baseline usage in exchange for commitment. Cover stable inference capacity before committing to peak/variable usage.

### Q295. What is cost attribution?

**Answer:** Cost attribution uses labels/accounts/project/tenant data to assign spend. Cloud usage alone may not represent model/token unit economics.

### Q296. What is FinOps?

**Answer:** FinOps is a practice of engineering, finance, and business accountability for cloud cost through forecasting, allocation, optimization, and policy.

### Q297. What is idle GPU waste?

**Answer:** GPUs waste spend while replicas have no active requests or KV memory tails. Autoscale, pack workloads, use queue batching, or scale to zero where acceptable.

### Q298. What is headroom?

**Answer:** Headroom is spare capacity for demand spikes and failure. It trades cost for availability and tail latency.

---

## 15. Senior-Level Scenario Questions

### Q299. Design deployment for a real-time document RAG service.

**Answer:** Use a private API gateway/ingress, FastAPI pods, ingestion workers, search/RAG dependencies, model serving, queue if needed, identity/ACL, secret manager, tracing, and cache.

Deploy retrieval and model versions independently, use index version metadata, shadow/canary releases, P95/SLO, circuit breakers, and rollback. Store no critical truth solely in vector indexes.

### Q300. Design deployment for a batch ML scoring pipeline.

**Answer:** Persist job input and idempotency key, queue jobs, autoscale workers, partition data, checkpoint progress, retry transient failures, dead-letter poison jobs, and atomically publish outputs.

Use data/model contracts, lineage, artifact hashes, validation, cost/throughput metrics, and exact/at-least-once semantics appropriate to downstream storage.

### Q301. How would you deploy a LLM to GKE or AKS?

**Answer:** Pin artifact/digest, create GPU node pools, deploy API proxy and model workers, configure affinity/tolerations, readiness, concurrency, KV context limits, PDB/surge, and HPA by queue/latency.

Use private network/registry/ingress, workload identity, secret manager, streaming cancellation, telemetry, cost/circuit fallback, and canary rollout.

### Q302. How would you migrate an app from GCP to Azure or vice versa?

**Answer:** Inventory identity, network, data, runtime, artifacts, secrets, CI/CD, logs, DNS, and dependencies. Build platform-independent interfaces and migration phases.

Run dual-write/read or shadow traffic where required, reconcile data, preserve tenant identity, test DR and rollback, decommission last.

### Q303. How would you investigate a pod stuck Pending?

**Answer:** Inspect pod events, scheduler status, node capacity, taints/tolerations, affinity, resource requests, PVC, admission, and node image pull. Use `kubectl describe pod` and cluster events.

### Q304. How would you investigate pod CrashLoopBackOff?

**Answer:** Inspect current and previous logs, exit code, probes, startup sequence, memory/OOM, image/entrypoint, permissions, ConfigMap/Secret, and dependencies.

### Q305. How would you respond to a Kubernetes cluster outage?

**Answer:** Protect service through fallback/degraded mode, inspect control plane/cluster events, connectivity, node health, API quota, DNS, and recent changes. Scale or drain only after root impact is understood.

Restore capacity in safe order: control plane, nodes, networking, storage, workloads, ingress. Record timeline and verify SLO.

### Q306. How would you choose GKE/GCP or AKS/Azure for a company?

**Answer:** Evaluate team/platform familiarity, existing contract/regions, network identity, managed AI ecosystem, GPU availability, compliance, cost, support, CI/CD, and disaster recovery.

Prefer managed services for commodity needs and Kubernetes where workload/state/control requirements justify operations.

### Q307. How would you deploy a new model without downtime?

**Answer:** Use immutable model artifact and version, shadow test, readiness/warm-up, canary/traffic split, guardrails, rollback artifact and index/prompt version, and post-deploy metrics.

### Q308. How would you secure an AI API deployed in public cloud?

**Answer:** Authenticate identity, authorize tenant/resource, keep model workers private, use API gateway/WAF/rate limits, TLS, managed identity, secrets/KMS, private model access, network policies, input limits, output validation, prompt redaction, and audit logs.

### Q309. How would you plan multi-region AI deployment?

**Answer:** Define region latency, residency, RTO/RPO, active-passive versus active-active, global DNS/load balancing, replicated config/secrets/artifacts, vector/database consistency, model availability, and failover tests.

### Q310. How would you explain Kubernetes to a nontechnical interviewer?

**Answer:** Kubernetes is an operating system for containers: it receives a desired state, finds capacity, starts workloads, monitors health, replaces failures, distributes traffic, and enables scaling/release safely.

---

## 16. Rapid Review

- **CI:** validate source/build.
- **CD:** deliver/deploy validated artifacts.
- **Artifact:** immutable and digest-pinned.
- **IaC:** desired infrastructure in version control.
- **Blue-green:** switch environments.
- **Canary:** limited controlled rollout.
- **Rolling:** replace replicas progressively.
- **Liveness:** process restart health.
- **Readiness:** safe to receive traffic.
- **Kubernetes Pod:** smallest workload unit.
- **Deployment:** manages rolling replicas.
- **Service:** stable endpoint/load balance.
- **Ingress:** HTTP routing.
- **ConfigMap:** non-secret configuration.
- **Secret:** sensitive configuration; encryption beyond Base64.
- **RBAC:** Kubernetes authorization.
- **IAM:** cloud authorization.
- **Workload identity:** no embedded cloud keys.
- **HPA:** scale replicas.
- **KEDA:** event/queue scaling.
- **PDB:** limit voluntary disruptions.
- **Helm:** package and configure Kubernetes.
- **GitOps:** Git declarative desired state.
- **SLO:** target for measured service.
- **Error budget:** allowed unreliability.
- **RTO:** recovery time target.
- **RPO:** tolerable data-loss window.
- **Cloud Run/Container Apps:** managed stateless containers.
- **GKE/AKS:** Kubernetes control and flexibility.
- **Vertex AI/Azure ML:** managed model lifecycle.
- **Artifact Registry/ACR:** private OCI artifacts.
- **Private Link/private endpoint:** private PaaS access.
- **Secret Manager/Key Vault:** managed secrets.
- **Pub/Sub/Service Bus:** managed async messaging.
- **Cloud Armor/Application Gateway:** WAF/load protection.
- **Binary Authorization/Azure Policy:** deployment policy.
- **GPU model:** dedicated capacity, bounded concurrency, readiness and drain.