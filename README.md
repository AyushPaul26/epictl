# epictl

A command line tool for interacting with Epicor.

## Installation

```bash
poetry install
```

## Usage

```bash
poetry run epictl auth-test
```

### Epicor Cloud authentication

REST calls need **`X-API-Key`** (from Epicor) plus valid user credentials.

- **`base_url`** should be your tenant API root (e.g. `https://<your-host>/api/v1` or as shown in Epicor’s REST help for your environment).
- **`username` / `password`**: use the same account that can call the REST API (Cloud often uses **Epicor IdP** or **Microsoft Entra ID**; if SSO/MFA is required, username/password Basic auth to business services may be disabled—in that case use **TokenResource.svc** to obtain a **Bearer** access token and we can extend the client to attach that instead of Basic).

Do not use the API key value as a Bearer token; Bearer must be an OAuth/access token from the token service, not the API key.
