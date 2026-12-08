# Contributing to astar-pathfinder

Thanks for taking the time to look at this project.

## Workflow

1. Open an issue describing the behaviour you want to change.
2. Fork the repository and create a branch with a short, explicit name.
3. Keep the patch focused: one behaviour per pull request.
4. Add or update a test that fails before your change and passes after.
5. Describe the reasoning in the commit message, not just the code.

## Local checks

Run the test suite before opening a pull request. It runs offline and does not
need any service to be started.

## Style

- Prefer explicit names over comments.
- Keep functions small and total: validate input, then act.
- Never commit generated files, secrets, or editor state.

## Changelog

User-visible changes are recorded in [CHANGELOG.md](CHANGELOG.md).
