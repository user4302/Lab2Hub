# Lab2Hub Security Policy

## Supported Versions

| Version | Supported |
|---------|-----------|
| 1.0.x   | Yes       |

## Reporting a Vulnerability

For security-related issues, please follow these guidelines:

### How to Report

**Do not open public issues** for security vulnerabilities.

Instead, report security issues privately:
1. **Create a private issue** on GitLab: https://gitlab.com/user4302_Projects/coding/python/gitlab-mirror-to-github/-/issues
2. **Add the "Security" label** to the issue
3. **Provide detailed information** about the vulnerability
4. **Wait for confirmation** before disclosing publicly

### What to Include

Please include the following in your report:
- **Description** of the vulnerability
- **Steps to reproduce** the issue
- **Potential impact** of the vulnerability
- **Any proof-of-concept** code or screenshots
- **Environment details** (version, OS, etc.)

### Response Timeline

- **Initial response**: Within 48 hours
- **Detailed assessment**: Within 7 days
- **Patch release**: As soon as feasible, based on severity

### Security Best Practices

#### Token Security
- **Never commit tokens** to version control
- **Use environment variables** for sensitive data
- **Rotate tokens regularly**
- **Use minimal required scopes** for tokens

#### Recommended Token Scopes
- **GitLab Token**: Use only `api` scope if needed
- **GitHub Token**: Use only `repo` scope if needed

#### Environment Variables
Store sensitive data in environment variables:
```bash
# .env file (never commit)
GITLAB_TOKEN=your_token_here
GITHUB_TOKEN=your_token_here
```

### Security Features

This tool includes several security features:
- **Token validation** before use
- **Read-only mode** for safe operations
- **No credential storage** in configuration files
- **Environment-based configuration**

### Security Updates

- **Monitor** for security advisories
- **Update dependencies** regularly
- **Review** token permissions periodically
- **Audit** access logs if available

## Security Questions

For security-related questions:
- **Open a private issue** on GitLab
- **Mark as "Security"** for confidential handling
- **Do not discuss** security issues in public forums

## Responsible Disclosure

We follow responsible disclosure principles:
- **Private reporting** for vulnerabilities
- **Coordinated disclosure** timeline
- **Credit** for security researchers
- **Patch before disclosure** when possible

Thank you for helping keep this project secure!
