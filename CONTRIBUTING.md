# Contributing to Tent of Trials

Thank you for considering a contribution! This guide covers the essentials for local setup, building, and submitting a pull request.

## Prerequisites

The project uses a multi-language toolchain. Required tools and minimum versions:

- **Python** ≥ 3.10 — for `build.py` and repo tooling
- **Node.js** ≥ 22 — for the frontend (`frontend/`)
- **npm** ≥ 9 — frontend dependency management
- **Rust** (latest stable via rustup) — for the backend (`backend/`)
- **Go** ≥ 1.21 — for the market module (`market/`)
- **GCC / Make** — for the frailbox module (`frailbox/`)
- **Java** ≥ 21 — for compliance (`compliance/`)
- **C++ / CMake** ≥ 3.28 — for the engine
- **Ruby** ≥ 3 — for market v2 (`v2/`)
- **Lua** ≥ 5.4 — for scans and openapi-tools
- **Haskell (GHC + Cabal)** — for openapi

See [`README.md`](./README.md) for full per-module install instructions.

## Local Setup

```bash
# Clone your fork
git clone https://github.com/YOUR_USERNAME/TentOfTrials
cd TentOfTrials

# Install language-specific dependencies
# Frontend
npm install

# Backend (Rust)
cargo fetch

# Market (Go)
cd market && go mod download && cd ..

# Other modules — see README.md for details
```

## Building

Run the build system from the repo root:

```bash
python3 build.py            # Build all modules
python3 build.py -m backend # Build a specific module
python3 build.py --verbose   # Verbose output
python3 build.py --clean     # Clean artifacts
```

> **Note:** Some modules may fail or time out if their toolchain is not installed. That's expected — focus on the modules relevant to your change.

## Diagnostic Artifacts

`build.py` produces diagnostic files in `diagnostic/`:

```
diagnostic/build-<commit>.logd
diagnostic/build-<commit>.json
```

**You must include these diagnostic artifacts in your PR.** They help reviewers verify what was built. The checklist in the PR template includes:

- [ ] Diagnostic build log is committed in this PR

If you would like the diagnostic artifacts removed before merging, check the request box in the PR template.

## Code Style

This project does not currently have an `.editorconfig` file. General guidelines:

- **Python**: Follow [PEP 8](https://peps.python.org/pep-0008/), use 4-space indentation
- **Rust**: `cargo fmt` before committing
- **Frontend (TypeScript/React)**: Use Prettier defaults, 2-space indentation
- **Go**: `go fmt` before committing
- Keep changes scoped to the PR purpose; avoid unrelated cleanup

## Pull Request Workflow

1. **Fork** the repository on GitHub
2. **Branch** from `main` — use a descriptive name (`fix/xyz`, `feat/abc`, `docs/contributing`)
3. **Commit** with clear, concise messages
4. **Push** your branch to your fork
5. **Open a PR** to `lobster-trap/TentOfTrials:main`

Use the [pull request template](./.github/pull_request_template.md) when creating your PR. It includes a checklist to ensure all steps are completed before merging.

### PR Checklist Summary

- [ ] Relevant modules build locally
- [ ] Tests pass
- [ ] Diagnostic build log is committed
- [ ] Documentation updated if applicable
- [ ] Changes are scoped to the PR purpose

---

*Questions? Open a discussion or issue — we're happy to help.*
