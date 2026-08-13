# Security Policy

TraceRAG Inspector is a local prototype over fictional Markdown files. It does
not require secrets, API keys, or external model credentials.

## Reporting a Vulnerability

Please report security issues privately through the repository maintainers'
preferred security contact once one is configured. Until then, do not post
exploit details in a public issue.

Include:

- affected version or commit;
- steps to reproduce;
- impact;
- suggested mitigation, if known.

## Supported Versions

Only the latest `main` branch state is expected to receive security fixes while
the project is in prototype status.

## Boundaries

The demo should not be used with sensitive documents without a security review.
Production deployment would require authentication, authorization, logging
controls, dependency monitoring, and hosting-specific hardening.
