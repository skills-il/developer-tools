# JFrog REST API Quick Reference

## Authentication Methods

| Method | Header | Notes |
|--------|--------|-------|
| Access Token (recommended) | Authorization: Bearer TOKEN | Platform-wide, scoped |
| API Key (end of life) | X-JFrog-Art-Api: KEY | Creation disabled in Artifactory 7.98; usage disabled since Q4 2024. Migrate to access or reference tokens |
| Basic Auth | Authorization: Basic base64(user:pass) | Least preferred |

## Artifactory API Endpoints

### System
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | /api/system/ping | Health check |
| GET | /api/system/version | Version info |
| GET | /api/storageinfo | Storage summary |

### Repositories
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | /api/repositories | List all repos |
| GET | /api/repositories?type=local | Filter by type |
| PUT | /api/repositories/{key} | Create/update repo |
| DELETE | /api/repositories/{key} | Delete repo |

### Artifacts
| Method | Endpoint | Description |
|--------|----------|-------------|
| PUT | /{repo}/{path} | Deploy artifact |
| GET | /{repo}/{path} | Download artifact |
| DELETE | /{repo}/{path} | Delete artifact |
| POST | /api/copy/{src}?to=/{dest} | Copy artifact |
| POST | /api/move/{src}?to=/{dest} | Move artifact |

### Search
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | /api/search/artifact?name=X | Quick search |
| GET | /api/search/gavc?g=X&a=Y&v=Z | Maven GAVC search |
| POST | /api/search/aql | AQL query |
| GET | /api/search/dates?dateFields=created&from=X | Date search |

### Properties
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | /api/storage/{repo}/{path}?properties | Get properties |
| PUT | /api/storage/{repo}/{path}?properties=k=v | Set properties |
| DELETE | /api/storage/{repo}/{path}?properties=k | Delete property |

### Build Info
| Method | Endpoint | Description |
|--------|----------|-------------|
| PUT | /api/build | Publish build info |
| GET | /api/build/{name} | List build runs |
| GET | /api/build/{name}/{number} | Get build details |
| POST | /api/build/promote/{name}/{number} | Promote build |

## Xray API Endpoints

### Scanning
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | /api/v1/scanArtifact | Scan artifact |
| POST | /api/v1/artifact/status | Scan status for a specific artifact (requires Read). There is no id-keyed `/scan/status/{id}` endpoint: `scanArtifact` is fire-and-forget and returns no scan id |
| POST | /api/v2/summary/artifact | Vulnerability summary |
| POST | /api/v2/component/exportDetails | Export SBOM (SPDX or CycloneDX). The only programmatic SPDX path |

### Policies and Watches
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | /api/v2/policies | Create policy |
| GET | /api/v2/policies | List policies |
| POST | /api/v2/watches | Create watch |
| GET | /api/v2/watches | List watches |

### Violations and Reports
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | /api/v1/violations | Search violations |
| POST | /api/v1/reports/vulnerabilities | Generate report |
| GET | /api/v1/reports/{id} | Get report |

## JFrog CLI (jf) Quick Reference

### Setup
```bash
# stdin keeps the token out of the process list and shell history
printf '%s' "$JF_ACCESS_TOKEN" | jf config add SERVER --url=URL --access-token-stdin --interactive=false
jf rt ping
```

### Artifacts
```bash
jf rt upload "*.jar" repo-local/path/
jf rt download "repo-local/path/*.jar" ./local/
jf rt search "repo-local/path/"
# Review the dry run, then rerun without --dry-run; in CI there is no confirmation prompt.
# In a Federated repository, a delete is replicated to the other members.
jf rt delete "repo-local/path/old-*.jar" --dry-run
```

### Docker
```bash
jf docker push server.jfrog.io/docker-local/image:tag --build-name=X --build-number=Y
jf docker pull server.jfrog.io/docker-remote/image:tag
jf docker scan server.jfrog.io/docker-local/image:tag
```

### Build
```bash
jf rt build-collect-env BUILD_NAME BUILD_NUMBER
jf rt upload "*.jar" repo/ --build-name=X --build-number=Y
jf rt build-publish BUILD_NAME BUILD_NUMBER
# Without --copy, promotion moves the artifacts out of the source repo
jf rt build-promote BUILD_NAME BUILD_NUMBER target-repo --status=released --copy
```

### Security
```bash
jf audit

# Real CI gate: policy comes from a watch. --fail already defaults to true, and
# --min-severity only filters displayed output, so it gates nothing on its own.
jf audit --watches=prod-security-watch --fail=true

jf xr scan path/to/artifact
jf scan --format=cyclonedx --sbom "build/libs/*.jar"   # CycloneDX only; no spdx value
jf sbom-enrich ./sbom.cdx.json                          # enrich an external CycloneDX SBOM
jf curation-audit                                       # why did this package install 403?
jf malicious-scan --working-dirs=./models               # malicious ML model files (beta)
```

## AQL Query Patterns

```
# Find by name
items.find({"name": {"$match": "*.jar"}})

# Find in repo
items.find({"repo": "libs-release-local"})

# Find recent
items.find({"created": {"$last": "7d"}})

# Find large files
items.find({"size": {"$gt": 104857600}})

# Find by property
items.find({"@build.name": "myapp"})

# Combine conditions
items.find({
    "$and": [
        {"repo": "libs-release-local"},
        {"created": {"$last": "30d"}},
        {"name": {"$match": "*.jar"}}
    ]
}).include("name", "repo", "path", "size", "created").sort({"$desc": ["created"]}).limit(50)
```

## Repository Types

| Type | Purpose | Example |
|------|---------|---------|
| local | Store your artifacts | libs-release-local |
| remote | Proxy external repos | maven-central-remote |
| virtual | Aggregate repos | libs (combines local + remote) |
| federated | Multi-site sync (deletes are replicated too) | libs-federated |

## Common Repository Layout

```
libs-snapshot-local     -> Development builds
libs-staging-local      -> QA-approved builds
libs-release-local      -> Production releases
docker-local            -> Docker images (internal)
docker-remote           -> Docker Hub proxy
docker                  -> Virtual (aggregates local + remote)
npm-local               -> Internal npm packages
npm-remote              -> npmjs.org proxy
```
