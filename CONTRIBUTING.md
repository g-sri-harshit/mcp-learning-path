# Contributing

Thank you for helping improve this project.

## How to contribute

1. Fork the repository.
2. Create a feature branch.
3. Make focused, well-documented changes.
4. Run the validation checks locally.
5. Open a pull request with a clear summary.

## Development checklist

- Keep application behavior unchanged unless explicitly requested.
- Prefer small, reviewable changes.
- Update documentation when behavior or architecture changes.
- Ensure Python files still compile and import correctly.

## Validation

Run the following before submitting a pull request:

```bash
python -m compileall .
python -m pip install flake8
flake8 . --exclude=.venv,venv,__pycache__,.git --max-line-length=120
```
