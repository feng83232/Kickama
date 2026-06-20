# Pre-commit Hook

This repository includes an optional pre-commit hook that automatically runs
diagnostic generation before every commit.

## Installation

```bash
make install-hooks
```

Or manually:

```bash
ln -sf ../../tools/pre-commit .git/hooks/pre-commit
```

## What it does

1. Runs `python3 build.py --module frontend` to generate diagnostic artifacts
2. Shows elapsed time and remaining timeout while building
3. Aborts the commit with a clear message if the build fails
4. Notes whether diagnostics were updated

## Requirements

- Python 3.10+
- Node.js and npm (for frontend module build)

## Skipping the hook

If you need to skip the hook for a particular commit (e.g., documentation-only
changes), use:

```bash
git commit --no-verify
```

## Troubleshooting

- **Build times out**: The hook uses a 5-minute timeout. If your machine is
  slow, you can modify `BUILD_TIMEOUT` at the top of `tools/pre-commit`.
- **Hook not running after installation**: Ensure the hook file is executable:
  `chmod +x tools/pre-commit` then re-install.
