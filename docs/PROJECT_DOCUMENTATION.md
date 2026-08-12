# Project documentation

## Overview

DocuMind is a mixed Python and JavaScript project with package metadata, a `src/` directory, configuration files, and tests. The repository also includes an installation guide that should remain synchronized with this document.

## Development

Install the Python dependencies from `requirements.txt` and the JavaScript dependencies with the package manager specified by `package-lock.json`. Run the project using the documented development entry point in `src/` and use the existing test directory for regression checks.

## Configuration

Review `config/` and `INSTALLATION.md` for required settings. Keep provider keys, database credentials, and local paths in environment variables or ignored configuration files.

## Documentation maintenance

When adding a document-processing feature, document accepted file types, extraction behavior, error handling, output schema, and test fixtures.
