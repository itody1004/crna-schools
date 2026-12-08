# Contributing

Thanks for helping improve CRNA Schools.

## Data corrections

Requirements change every admission cycle. If a program's data is wrong or outdated, open an issue with:

- the program name
- the field that is wrong and the correct value
- a link to the official school page that shows it

## Code changes

1. Fork the repository and create a branch.
2. Follow the quick start in the README to run the API and web app.
3. Add or update tests under `tests/` and make sure `pytest` passes.
4. Open a pull request describing what changed and why.

Please keep secrets out of commits: put database URLs and passwords in `.env.local`, which is ignored by git.
