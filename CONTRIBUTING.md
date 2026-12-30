# Contributing to Plotloom

Open a GitHub issue for a bug or proposed change. Include the Plotloom revision, host, command or skill used, and the smallest example that demonstrates the problem. Use sample or redacted prose. For writing feedback, include the prompt, the passage, and the effect you expected.

## Set up for development

Clone the repository and create and activate a virtual environment using the [installation guide](docs/INSTALLATION.md). From the checkout run these commands.

```sh
python -m pip install -e . pytest
python -m pytest -q
```

Edit the skill source in `src/plotloom/installer.py` for the entry skill and playbooks, `src/plotloom/skills.py` for craft skills and references, or `src/plotloom/craft.py` for shared writer guidance. Regenerate the committed files after changing skill content.

```sh
python scripts/build_skills.py
python -m pytest -q
git diff --check
```

Use a separate manuscript folder for manual experiments. Include the relevant test or reproduction in your pull request. For examples produced by a model, identify the model and any manual revisions so readers can interpret the result. The repository uses the [MIT License](LICENSE).
