# epictl

This is a command-line interface for managing Directives and BPMs of various Epicor environments through their REST API. With epictl you can create, edit, validate, and update your BPMs

Epictl provides a comprehensive set of features that streamline the development and maintenance of Epicor BPMs.

### Environment Configuration

Connect to one or more Epicor environments and switch between them as needed.

- Create and store environment credentials locally
- List, activate, and delete saved configs
- View the currently active environment
- Test authentication against the active config

### Browse Directives and BPMs

Query Method and Data Directives and inspect individual BPMs from the terminal.

- List Business Object Methods (BOMs) and Tables
- Describe individual BOMs, Tables, and BPMs
- Expand directive details and associated BPM metadata
- Optionally include server-side BPM code in describe output
- Table or JSON output for scripting and tooling

### Manifest Management

Create and maintain BPM manifest and their code files.

- Initialize new BPM manifests from a parent BOM or Table
- Clone existing BPMs into local manifests and code files
- Associate local `.cs` code files with BPMs
- Drive update, apply, and delete operations from the manifest

### Local Code Integration

Edit a BPM's custom code locally and sync changes back to Epicor.

- Update BPM fields (name, description, enabled state, group, order, and more)
- Link a local body code file through the manifest
- Apply local changes to the Epicor environment
- Delete BPMs using their associated manifest

### Code Validation

Validate BPM custom code against Epicor before applying changes.

- Validate from a manifest and local code file
- View compiler diagnostics and error reporting
- Table or JSON output for integration with editors and CI

### Multi-Environment Support

Manage connections across multiple Epicor tenants or environments.

- Store multiple configs in `~/.epictl.json`
- Switch the active config without re-entering credentials

## Usage

Epictl supports the end-to-end development of Epicor BPMs from the command line. Most workflows follow the same pattern: configure an environment, create or clone a manifest, edit local code, validate, then apply.

### Configuring your Environment

Create a connection to your Epicor environment

```bash
epictl config-create \
  --base-url "https://<your-host>/api/v1" \
  --username "<username>" \
  --password "<password>" \
  --api-key "<api-key>" \
  --company "<company-id>"
```

Manage configs with the following commands:

- `epictl config-get` — list saved configs
- `epictl config-active` — show the active config
- `epictl config-set <config_id>` — set the active config
- `epictl config-delete <config_id>` — delete a saved config
- `epictl auth-test` — verify credentials for the active config

REST calls require an **X-API-Key** from Epicor plus valid user credentials. `base_url` should be your tenant API root (for example `https://<your-host>/api/v1`). Do not use the API key as a Bearer token; Bearer must be an OAuth/access token from the token service when that auth mode is used.

### Browsing Directives and BPMs

List Method or Data Directives:

```bash
epictl get boms
epictl get tables
```

Describe a directive or BPM:

```bash
epictl describe bom --entity-id <SysRowID>
epictl describe table --entity-id <SysRowID>
epictl describe bpm --file <manifest.json>
epictl describe bpm --parent-type bom --parent-id <SysRowID> --entity-id <DirectiveID>
```

Use `--output json` for machine-readable output, or `--with-code` / `--code` when inspecting BPM body code.

### Creating a new BPM Manifest

1. Initialize a new manifest for a BOM or Table Directive:

```bash
epictl init-manifest bom <parent_SysRowID>
epictl init-manifest table <parent_SysRowID> --file ./manifests/my-bpm.json --directive-type 0
```

2. Set preliminary fields in the manifest, then apply to create the BPM on the server.

For a new table (data) directive, select `0` for Standard or `1` for
In-Transaction. If you omit the option during initialization, the table
manifest leaves `bpmConfig.DirectiveType` unset, so you must select it before
creating the directive. For a new BOM (method) directive, `1` is Pre (default),
`2` is Base, and `3` is Post.

### Cloning an existing BPM

Clone an existing BPM into a local manifest and optional code file:

```bash
epictl clone-manifest bom <DirectiveID> <parent_SysRowID> \
  --manifest-file ./manifests/cloned.json \
  --code-file ./code/cloned.cs
```

Immediately gain access to the BPM's data and associated code file. Update and apply changes directly from your workspace.

### Updating and applying BPM edits

Update BPM fields from a manifest:

```bash
epictl update bpm --file ./manifests/my-bpm.json \
  --name "New BPM Name" \
  --description "Updated description" \
  --enabled \
  --bodyFile ./code/my-bpm.cs
```

Supported update fields include name, description, body code file, enabled/disabled, group, order, source, reenter max, prevent deadloops, visibility scope, company, directive group, and related metadata.

Apply local changes to Epicor:

```bash
epictl apply bpm --file ./manifests/my-bpm.json --bodyfile ./code/my-bpm.cs
```

An optional `--directive-type` on `apply` overrides the manifest's choice for
a new directive. Applying changes to an existing directive preserves the
server's directive type, even if the local manifest has a different value.

### Validating a BPM's Code File

Validate custom code against Epicor before applying:

```bash
epictl validate-code bpm <manifest.json> <body_code.cs>
```

Use `--output json` to consume diagnostics programmatically (for example from epictl-vscode).

### Deleting a BPM

```bash
epictl delete bpm --file ./manifests/my-bpm.json
```

### Output Formats

Most commands accept `--output table` (default) or `--output json`. JSON output is intended for extensions, scripts, and CI pipelines.

## Troubleshooting

- If authentication fails, run `epictl auth-test` and confirm the active config with `epictl config-active` / `epictl config-get`.
- If API calls hit the wrong tenant data or 404 on OData paths, confirm `company` on the active config matches the Epicor company ID you intend to use.
- If an update or apply fails, re-describe the BPM from Epicor (`epictl describe bpm --file <manifest>`) to restore awareness of current server values, then retry.
- Ensure the manifest's `epictl.parent_type` matches the entity you are working with (`bom` or `table`).
- Ensure body code paths exist and point to valid `.cs` files before validate or apply.

## Known Limitations

Currently epictl only supports the modification of Data and Method Directive BPMs. In the future there may be support for managing functions as well.

Once initialized, a BPM is permanently attached to the BOM or Table it was created for.

## Requirements

- Python 3.9–3.12
- Access to an Epicor / Kinetic environment with REST API credentials (base URL, username, password, API key, company ID)
- uv (for development installs) or a built epictl binary

## Configuration

Epictl stores environment connections in `~/.epictl.json`.

| Setting         | Description                                                  |
| --------------- | ------------------------------------------------------------ |
| `base_url`      | Epicor REST API root for the environment                     |
| `username`      | Username for Basic (or equivalent) authentication            |
| `password`      | Password for the configured user                             |
| `api_key`       | Epicor API key sent as `X-API-Key`                           |
| `company`       | Epicor company ID used in OData paths and BPM company fields |
| `active_config` | ID of the currently selected environment config              |

## Release Notes

### 0.1.1

- Require `--company` on `config-create` and store it in `~/.epictl.json`
- Use the active config's company ID in REST OData paths and BPM payloads (no hardcoded company)

### 0.1.0

Initial release of epictl.

- Managing connections to environments
- Browsing existing code on Epicor environments
- Cloning code down
- Pushing revised code up
- Validating custom code from the CLI
- Manifest initialize, update, apply, and delete workflows
- Table and JSON output for human and machine consumption
