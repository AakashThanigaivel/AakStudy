# Databricks Apps Deployment

Interview-focused notes for deploying Python AI agents with Databricks Apps.

## 1. Application structure

We developed the AI agents in Python and kept the application responsibilities in separate modules:

- Agent logic
- Tool implementations
- API or application functionality
- Configuration and deployment files
- Tests and evaluation code

Keeping agent logic, tools, and application functionality separate makes the code easier to test, maintain, and deploy.

The application package includes the source code, a dependency file, and an `app.yaml` file.

```text
application/
  app.yaml
  requirements.txt
  main.py
  agents/
  tools/
  tests/
```

## 2. Databricks Apps deployment

Databricks Apps provides a managed environment for hosting and running Python applications. Databricks handles the application build and runtime environment, so the team does not independently manage the underlying servers or application infrastructure.

Typical deployment methods are:

- Deploy from the Databricks UI
- Deploy using the Databricks CLI
- Automate deployment through CI/CD

Docker is not mandatory for a standard Databricks Apps deployment.

## 3. app.yaml

The `app.yaml` file defines how Databricks runs the application. It normally specifies:

- The application entry point
- The startup command
- Environment configuration when required

Example structure:

```yaml
command:
  - python
  - main.py
```

The exact command depends on the web framework or application entry point.

`requirements.txt` contains the Python packages required by the application. Databricks uses it when building or preparing the runtime environment.

## 4. Authentication and authorization

Databricks Apps supports two main authorization models.

### User authorization

In user authorization, the application performs operations using the logged-in user's Databricks identity and permissions.

Use this model when the application should respect each user's access rights, for example:

- A user should only access data they are allowed to view
- Tool calls should use the user's authorization scope
- Actions should be attributed to the individual requesting them

The application can access a Databricks resource only if that resource authorizes the user's identity.

### App authorization

In app authorization, the application uses a service principal identity instead of an individual user's identity.

A service principal is a non-human identity used by an application or automated workload. Required permissions can be granted directly to this identity.

Use app authorization when the application should operate independently of the logged-in user's permissions, for example:

- Scheduled or automated agents
- Background processing
- Shared application resources
- Workflows with explicitly managed application permissions

Service principals should receive least-privilege permissions for only the resources the application requires.

## 5. OAuth and API authorization

For automated access, a service principal can authenticate using an OAuth access token.

The token is passed with API requests in the HTTP Authorization header:

```http
Authorization: Bearer <access-token>
```

OAuth is a standard authorization framework that allows an application to obtain and use an access token. The token grants limited, authenticated access for the token's scope and lifetime.

The application should:

- Obtain the token through the approved Databricks authentication flow
- Avoid hardcoding credentials or tokens in source code
- Store secrets in an approved secret store or Databricks secret mechanism
- Apply the minimum required permissions
- Handle token expiry and renewal
- Validate responses and log authorization failures safely

## 6. Deployment flow

A typical deployment flow is:

1. Package the Python application and dependencies.
2. Define the startup command in `app.yaml`.
3. Configure user authorization or app authorization.
4. Grant the required permissions to the user or service principal.
5. Deploy the application through the Databricks UI, CLI, or CI/CD.
6. Verify startup, authentication, API access, logs, and health.
7. Monitor application availability and failures after deployment.

## 7. Security considerations

- Use least privilege for tables, functions, model endpoints, and Databricks APIs.
- Use app authorization for automated operations.
- Use user authorization when results or actions should follow individual user permissions.
- Store secrets outside source control.
- Avoid exposing access tokens in logs or responses.
- Enforce authorization again inside tools for consequential operations.
- Add human approval for risky or irreversible actions.

## 8. Rapid-fire interview questions

| Interview question | Strong short answer |
| :--- | :--- |
| Why use Databricks Apps? | It provides managed hosting and runtime support for deploying Python applications in Databricks. |
| What does app.yaml define? | It defines how the application starts and runs, including the application entry point and startup command. |
| Is Docker mandatory? | No. Docker is not mandatory for standard Databricks Apps deployments. |
| What is a service principal? | It is a non-human identity used by an application or automated workload. |
| User authorization vs app authorization? | User authorization uses the logged-in user's permissions; app authorization uses the application's service principal permissions. |
| What is OAuth? | It is an authorization framework used to obtain and use scoped access tokens. |
| How do you pass an OAuth token? | Pass it in the `Authorization` header as `Bearer <access-token>` for authenticated API requests. |
| How do you deploy? | Use the Databricks UI or CLI, or automate deployment through CI/CD. |
| Why use separate Python modules? | Separate modules make agent logic, tools, configuration, and application functionality easier to test and maintain. |

## 9. 60-second interview answer

> “We developed our Python AI agents with separate modules for agent logic, tools, and application functionality. We deployed the application using Databricks Apps by defining the entry point and startup command in `app.yaml` and listing dependencies in `requirements.txt`. Databricks Apps managed the build and runtime environment, so we did not have to manage the underlying infrastructure. For authorization, we used user authorization when operations should follow the logged-in user's permissions, and app authorization with a service principal for automated application access. The service principal received only the required permissions and authenticated using OAuth tokens for API calls.”
