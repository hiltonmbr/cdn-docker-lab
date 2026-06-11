# Contributing to Docker Lab

Thank you for your interest in contributing! 🐳

This is an open-source educational project. All contributions are welcome — from typo fixes to creating new labs.

## Code of Conduct

By contributing, you agree to maintain a respectful and collaborative environment. Inappropriate comments or behavior will not be tolerated.

## How to Contribute

### 🔍 Reporting Issues

Before opening an issue, check if a similar issue already exists.

When opening an issue:
- Use a clear and descriptive title
- Describe the problem in detail
- Inform the environment (OS, Docker version)
- If applicable, include logs or screenshots

### 💡 Suggesting Improvements

Suggestions for new labs, topics, or documentation improvements are very welcome. Open an issue with the `enhancement` label describing your proposal.

### 📝 Contributing Code

#### 1. Fork and Branch

Fork the repository and create a branch from `main`:

```bash
git checkout -b feat/your-feature-name
```

Use the following prefixes:
- `feat/` — new features or labs
- `fix/` — bug fixes
- `docs/` — documentation changes
- `refactor/` — refactoring without behavior change

#### 2. Commit Pattern

Use semantic commits in the format `type: description`:

```
feat: add lab on docker swarm
fix: fix docker run command in lab-01
docs: update README with prerequisites
```

#### 3. Code Standards

- **Documentation:** Write in English, didactic and accessible tone
- **Markdown:** Use consistent formatting with existing files
- **Dockerfiles:** Follow best practices (multi-stage build, official images, optimized layers)
- **Python:** Follow PEP 8; use type hints
- **docker-compose.yml:** Use version 3.8+ and snake_case for service names

#### 4. Structure

- **New labs:** Create in `labs/lab-NN-lab-name/` following sequential numbering
- **New documentation:** Add to `docs/` following sequential numbering
- Each lab must have its own `README.md` with clear instructions

#### 5. Verification

Before opening a PR:

```bash
# Check that Docker commands work
docker compose up -d --build
docker compose down

# Check that documentation is well formatted
# (render markdown locally if possible)
```

#### 6. Pull Request

- Open the PR against the `main` branch
- Clearly describe what was changed and why
- Reference the related issue, if any
- Keep the PR focused on a single change

## Development Environment

You only need Docker installed to develop and test. See the [prerequisites](README.md#%EF%B8%8F-prerequisites) in the README.

## License

By contributing, you agree that your contributions will be licensed under the [MIT License](LICENSE).
