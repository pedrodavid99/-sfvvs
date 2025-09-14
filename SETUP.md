# Setup Guide

This guide covers the technical setup and environment configuration for the Pricing Game solution template.

## Prerequisites

- **Python 3.10+** (required)
- **Positron IDE** (recommended) or **Quarto CLI** for rendering notebooks
- **Make** (optional, for simplified setup commands)

## Quick Setup (Recommended)

If you have `make` installed, use the provided Makefile targets:

```bash
# Create virtual environment and install dependencies
make install

# Render the workflow notebook
make render

# Clean generated files
make clean
```

## Manual Setup

If you prefer manual setup or don't have `make`:

### 1. Create Virtual Environment

```bash
python3 -m venv .venv
```

### 2. Activate Virtual Environment

**On macOS/Linux:**
```bash
source .venv/bin/activate
```

**On Windows:**
```bash
.venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -U pip
pip install -r requirements.txt
```

## Input File Placement

Before running the workflow, place your input files in the correct locations:

1. **Loss Data**: Place `loss_data.csv` in the `files/` directory
2. **Rating Structure**: Place `rating_structure.json` in the `files/` directory

The expected structure:
```
pricing-game-solution/
  files/
    loss_data.csv          # Your loss data file
    rating_structure.json  # Your initial rating structure
```

## Running the Workflow

### Option 1: Using Positron IDE (Recommended)

1. Open the `pricing-game-solution` folder in Positron
2. Select the `.venv` Python interpreter in the IDE
3. Open `workflow.qmd`
4. Click "Render" or run cells interactively

### Option 2: Using Quarto CLI

Ensure Quarto CLI is installed, then:

```bash
# With make
make render

# Or manually with activated venv
quarto render workflow.qmd

# Or specify Python path explicitly
QUARTO_PYTHON=.venv/bin/python quarto render workflow.qmd
```

### Option 3: Using Jupyter

If you prefer Jupyter notebooks:

```bash
# Install Jupyter in your venv
pip install jupyter

# Launch Jupyter
jupyter notebook

# Open workflow.qmd and run cells
```

## Environment Variables

The workflow supports parameter overrides via the `workflow.qmd` header:

- `loss_data`: Path to loss data CSV (default: `files/loss_data.csv`)
- `rating_structure`: Path to rating structure JSON (default: `files/rating_structure.json`)
- `solution_out`: Output path for solution (default: `solution/rating_structure.json`)

## Troubleshooting

### Virtual Environment Issues

If the virtual environment isn't recognized:
- Ensure you've activated it before running commands
- In Positron, manually select the `.venv/bin/python` interpreter
- For Quarto CLI, export `QUARTO_PYTHON=.venv/bin/python`

### Missing Dependencies

If imports fail:
- Verify the virtual environment is activated
- Re-run `pip install -r requirements.txt`
- Check Python version: `python --version` (must be 3.10+)

### Quarto Rendering Issues

If Quarto fails to render:
- Ensure Quarto CLI is installed: `quarto --version`
- Check that the Python kernel is properly configured
- Try specifying the Python path explicitly: `QUARTO_PYTHON=.venv/bin/python`

### File Not Found Errors

- Verify input files are in `files/` directory
- Check file names match exactly (case-sensitive)
- Ensure you're running from the repository root directory

## IDE-Specific Notes

### Positron
- Positron includes Quarto support built-in
- No additional Quarto CLI installation needed
- Ensure the Python interpreter points to `.venv/bin/python`

### VS Code
- Install the Quarto extension
- Install the Python extension
- Select the `.venv` interpreter from the command palette

### PyCharm
- Configure the project interpreter to use `.venv`
- Install Quarto CLI separately for rendering

## Next Steps

Once setup is complete, refer to the [README.md](README.md) for instructions on navigating the repository and using the workflow notebook.