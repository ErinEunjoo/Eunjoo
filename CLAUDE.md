# CLAUDE.md - AI Assistant Guide for Eunjoo Repository

> **Last Updated**: 2026-01-24
> **Repository**: ErinEunjoo/Eunjoo
> **Purpose**: Guide for AI assistants working on this codebase

---

## Table of Contents

1. [Overview](#overview)
2. [Repository Status](#repository-status)
3. [Development Workflow](#development-workflow)
4. [Git Operations & Branching Strategy](#git-operations--branching-strategy)
5. [Code Structure](#code-structure)
6. [Coding Conventions](#coding-conventions)
7. [Testing Guidelines](#testing-guidelines)
8. [Deployment](#deployment)
9. [AI Assistant Best Practices](#ai-assistant-best-practices)
10. [Common Tasks](#common-tasks)

---

## Overview

### Purpose
This document provides AI assistants with comprehensive context about the Eunjoo repository, including structure, conventions, workflows, and best practices.

### Current State
This repository is newly initialized and ready for initial development. As the codebase grows, this document should be updated to reflect the current architecture and conventions.

---

## Repository Status

**Current State**: Empty repository (initialized but no commits)

- **Remote URL**: `http://local_proxy@127.0.0.1:22422/git/ErinEunjoo/Eunjoo`
- **Primary Language**: *To be determined*
- **Framework**: *To be determined*
- **Build System**: *To be determined*

### Key Files to Watch For
As this repository develops, pay attention to these configuration files:
- `package.json` / `requirements.txt` / `go.mod` - Dependency management
- `.gitignore` - Files to exclude from version control
- `README.md` - User-facing documentation
- Build configuration files (webpack, tsconfig, etc.)
- CI/CD configuration (.github/workflows, .gitlab-ci.yml, etc.)

---

## Development Workflow

### Branch Strategy

**CRITICAL**: All development must occur on feature branches with specific naming conventions.

#### Branch Naming Convention
- Feature branches MUST start with `claude/`
- Feature branches MUST end with a matching session ID
- Format: `claude/<description>-<sessionId>`
- Example: `claude/add-claude-documentation-Kf1Xf`

#### Current Working Branch
```
claude/add-claude-documentation-Kf1Xf
```

### Git Operations Best Practices

#### Pushing Changes
```bash
# Always use the -u flag for initial push
git push -u origin <branch-name>

# CRITICAL: Branch name must match the pattern claude/*-<sessionId>
# Failure to match will result in 403 HTTP error
```

**Retry Logic for Network Errors**:
- Retry up to 4 times with exponential backoff
- Wait times: 2s, 4s, 8s, 16s
- Only retry on network errors, not permission errors

#### Fetching/Pulling Changes
```bash
# Prefer fetching specific branches
git fetch origin <branch-name>

# For pulls
git pull origin <branch-name>

# Apply same retry logic as push operations
```

### Commit Guidelines

#### Commit Message Format
```
<type>: <short description>

<optional detailed description>

<optional footer>
```

**Types**:
- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation changes
- `refactor`: Code refactoring
- `test`: Adding or updating tests
- `chore`: Maintenance tasks
- `perf`: Performance improvements

#### Example Commit Messages
```
feat: add user authentication module

Implements JWT-based authentication with refresh tokens.
Includes login, logout, and token refresh endpoints.

fix: resolve race condition in data processing

The concurrent write operation was causing intermittent failures.
Added mutex locks to ensure thread safety.
```

### Pull Request Workflow

When creating pull requests:
1. Ensure all changes are committed and pushed to the feature branch
2. Run all tests and ensure they pass
3. Update documentation if needed
4. Create PR with descriptive title and body
5. Include test plan and verification steps

---

## Code Structure

### Directory Layout

*This section will be populated as the codebase structure is established.*

Example structure to follow:
```
/
├── src/              # Source code
│   ├── components/   # Reusable components
│   ├── services/     # Business logic
│   ├── utils/        # Helper functions
│   └── types/        # Type definitions
├── tests/            # Test files
├── docs/             # Documentation
├── config/           # Configuration files
└── scripts/          # Build and deployment scripts
```

### Module Organization

*Guidelines for organizing code modules will be added as patterns emerge.*

**Principles to follow**:
- Keep related functionality together
- Minimize circular dependencies
- Use clear, descriptive names
- Follow single responsibility principle

---

## Coding Conventions

### General Principles

1. **Simplicity First**: Avoid over-engineering
   - Don't add features beyond what's requested
   - Don't create abstractions for one-time operations
   - Keep solutions focused and minimal

2. **Security**: Always consider security implications
   - Avoid command injection vulnerabilities
   - Prevent XSS attacks
   - Guard against SQL injection
   - Follow OWASP Top 10 guidelines

3. **Error Handling**: Only where necessary
   - Validate at system boundaries (user input, external APIs)
   - Trust internal code and framework guarantees
   - Don't add error handling for scenarios that can't happen

4. **Code Quality**:
   - Write self-documenting code
   - Add comments only where logic isn't self-evident
   - Don't add comments to unchanged code
   - Remove unused code completely (no backwards-compatibility hacks)

### Language-Specific Conventions

*This section will be populated based on the chosen technology stack.*

#### JavaScript/TypeScript
- Use modern ES6+ syntax
- Prefer const over let, avoid var
- Use async/await over callbacks
- Follow consistent naming (camelCase for variables, PascalCase for classes)

#### Python
- Follow PEP 8 style guide
- Use type hints where appropriate
- Keep functions focused and small
- Use list comprehensions when they improve readability

#### Other Languages
*Add conventions as languages are adopted*

---

## Testing Guidelines

### Testing Philosophy

- Write tests for critical business logic
- Test at appropriate levels (unit, integration, e2e)
- Keep tests simple and maintainable
- Mock external dependencies appropriately

### Test Structure

*This section will be populated when testing framework is chosen.*

**Recommended practices**:
- Arrange-Act-Assert pattern
- Descriptive test names
- One assertion per test (when reasonable)
- Isolated tests (no shared state)

### Running Tests

```bash
# Commands will be added when testing is set up
# npm test
# pytest
# go test ./...
```

---

## Deployment

### Build Process

*Build commands and processes will be documented here.*

### Deployment Steps

*Deployment procedures will be added as infrastructure is configured.*

### Environment Variables

*Document required environment variables as they're added.*

---

## AI Assistant Best Practices

### Before Making Changes

1. **Always read files before modifying them**
   - Never propose changes to code you haven't read
   - Understand existing patterns and conventions

2. **Plan complex tasks**
   - Use TodoWrite tool for multi-step tasks
   - Break down large features into manageable pieces
   - Track progress systematically

3. **Research first**
   - Use Explore agent for understanding codebase structure
   - Search for existing implementations
   - Check for similar patterns in the code

### Making Changes

1. **Minimal, focused changes**
   - Only change what's necessary for the task
   - Don't refactor unrelated code
   - Don't add extra features "for the future"

2. **Follow existing patterns**
   - Match the style of surrounding code
   - Use established conventions
   - Maintain consistency

3. **Security considerations**
   - Review code for common vulnerabilities
   - Validate user input at boundaries
   - Use parameterized queries for databases
   - Sanitize output to prevent XSS

### After Making Changes

1. **Test your changes**
   - Run relevant tests
   - Verify the fix/feature works
   - Check for regressions

2. **Clean up**
   - Remove debugging code
   - Delete unused imports
   - Ensure formatting is consistent

3. **Commit appropriately**
   - Write clear commit messages
   - Commit related changes together
   - Don't commit unrelated changes

### Tool Usage Guidelines

1. **Use specialized tools**:
   - Read tool for file contents (not cat)
   - Edit tool for modifications (not sed)
   - Write tool for new files (not echo/heredoc)
   - Grep for searching (not bash grep)
   - Glob for finding files (not find)

2. **Parallel execution**:
   - Run independent operations in parallel
   - Use multiple tool calls in one message when possible
   - Sequential only when operations depend on each other

3. **Task tool usage**:
   - Use Explore agent for codebase discovery
   - Use general-purpose agent for complex searches
   - Use specialized agents for their specific purposes

---

## Common Tasks

### Adding a New Feature

1. Create/switch to feature branch
2. Read existing related code
3. Plan implementation with TodoWrite
4. Implement minimal solution
5. Test thoroughly
6. Commit with clear message
7. Push to feature branch

### Fixing a Bug

1. Read the problematic code
2. Understand the root cause
3. Write a test that reproduces the bug (if applicable)
4. Implement the fix
5. Verify the test passes
6. Commit the fix

### Refactoring Code

1. Only refactor when explicitly requested
2. Understand the current implementation completely
3. Maintain existing behavior
4. Test thoroughly
5. Keep changes focused

### Updating Documentation

1. Keep documentation in sync with code
2. Update this CLAUDE.md as the project evolves
3. Document conventions as they're established
4. Include examples where helpful

---

## Project-Specific Notes

### Current Development Focus

*This section should be updated with current priorities and ongoing work.*

### Known Issues

*Document known issues and technical debt here.*

### Future Considerations

*Note planned improvements and architectural decisions to be made.*

---

## Updating This Document

**This document should be updated whenever**:
- Project structure changes significantly
- New conventions are established
- New tools or frameworks are added
- Deployment processes change
- Common issues or patterns emerge

**How to update**:
1. Read the current CLAUDE.md completely
2. Make necessary updates while preserving useful information
3. Update the "Last Updated" date at the top
4. Commit with message: `docs: update CLAUDE.md`

---

## Additional Resources

### External Documentation
*Links to relevant external resources will be added here.*

### Team Conventions
*Document team-specific preferences and decisions.*

### Learning Resources
*Helpful resources for understanding the tech stack.*

---

**Remember**: This document exists to help AI assistants work effectively on this codebase. Keep it accurate, concise, and up-to-date.
