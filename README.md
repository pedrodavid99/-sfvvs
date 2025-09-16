# Pricing Game Solution Template

Welcome to the Pricing Game solution template! This repository provides an interactive workflow for analyzing loss data, developing rating structures, and optimizing commercial premiums.

## Quick Start

1.  **Setup Environment**: Follow the [SETUP.md](SETUP.md) guide for installation
2.  **Place Input Files**: Add your data to the `files/` directory
3.  **Run Workflow**: Open `workflow.qmd` in Positron or run `make render`
4.  **Export Solution**: Your final rating structure saves to `solution/`

## About the Pricing Game

For complete rules, objectives, and scoring details, see [Pricing-Game-2025.md](Pricing-Game-2025.md).

## Repository Structure

```         
pricing-game-solution/
│
├── workflow.qmd           # 🎯 Main interactive notebook (start here!)
├── files/                 # 📥 Input directory
│   ├── loss_data.csv     # Your loss data (place here)
│   └── rating_structure.json  # Initial rating structure (place here)
│
├── solution/             # 📤 Output directory
│   └── rating_structure.json  # Your final solution (generated)
│
├── pg_utils/             # 🔧 Helper functions
│   ├── __init__.py
│   └── methods.py        # Scoring and validation utilities
│
├── SETUP.md              # Installation and environment setup
├── README.md             # This file
├── Pricing-Game-2025.md  # Game rules and objectives
├── requirements.txt      # Python dependencies
├── Makefile             # Automation commands
└── _quarto.yml          # Quarto configuration
```

## The Workflow Notebook

The `workflow.qmd` file is your main workspace. It guides you through:

### 1. **Data Loading**

-   Reads `loss_data.csv` containing historical claims and exposures
-   Loads `rating_structure.json` with rating factors and base rates
-   Validates data integrity and displays key statistics

### 2. **Exploratory Analysis**

-   Univariate analysis: Distribution of key rating variables
-   Loss patterns: Pure premium by segment
-   Exposure analysis: Portfolio composition
-   Interactive Plotly visualizations

### 3. **Rating Structure Development**

-   Score commercial premiums using your rating structure
-   Calculate loss ratios by segment
-   Identify profitable and unprofitable segments
-   Test different factor combinations

### 4. **Multivariate Analysis**

-   Variable selection tools
-   Band optimization utilities
-   Cross-validation of rating factors
-   Interaction effects analysis

### 5. **Retention Modeling**

-   Re-score portfolio with new rates
-   Calculate premium changes (delta%)
-   Project retention impacts
-   Optimize for profitability vs. retention

### 6. **Solution Export**

-   Validate your final rating structure
-   Ensure JSON schema compliance
-   Export to `solution/rating_structure.json`
-   Generate profitability summary

## Working with Files

### Input Files (`files/`)

**loss_data.csv** - Contains policy-level loss and exposure data - Key columns: `exposure`, `loss_amt`, `claim_counts`, `commercial_premium` - Rating variables: `driver_age`, `vehicle_age`, `province`, `vehicle_make`, `body_type`, `horsepower`, `vehicle_color`, `vehicle_transmission` - Used to evaluate your rating structure performance

**rating_structure.json** - Defines base rates and multiplicative factors - Structure: base rates + factor tables by variable - Your starting point for optimization

### Output Files (`solution/`)

**rating_structure.json** - Your final optimized rating structure - Must maintain the same JSON schema as input - This file is submitted for scoring

## Helper Utilities (`pg_utils/`)

The `pg_utils.methods` module provides:

-   `parse_json()`: Load and validate JSON files
-   `get_band_factor()`: Extract factors for banded variables
-   `score_rating_premium()`: Calculate commercial premiums
-   `validate_rating_structure()`: Check JSON schema compliance
-   `calculate_means_with_factors()`: Apply multiplicative rating

## Rendering Options

### Interactive Mode (Positron)

Best for development and exploration: 1. Open `workflow.qmd` in Positron 2. Run cells individually 3. Modify parameters on the fly 4. See results immediately

### Batch Mode (CLI)

Best for final runs and automation:

``` bash
make render
# or
quarto render workflow.qmd
```

### Custom Parameters

Override default file paths in `workflow.qmd` header:

``` yaml
params:
  loss_data: "files/custom_loss.csv"
  rating_structure: "files/custom_rating.json"
  solution_out: "solution/final.json"
```

## Key Concepts

### Commercial Premium Calculation

-   Premium = Base Rate × Factor₁ × Factor₂ × ... × Factorₙ
-   Factors are multiplicative (e.g., 1.2 = 20% increase)
-   Final premium rounded to 4 decimal places per exposure

### Rating Variables

-   **Categorical**: Discrete levels with specific factors (e.g., `province`, `vehicle_make`, `body_type`)
-   **Continuous**: Can be banded into ranges (e.g., `driver_age`, `vehicle_age`, `horsepower`)
-   **Special bands**: Support for "0", "inf" boundaries for continuous variables (uses 0 instead of -inf)

### Loss Ratio

-   Loss Ratio = Losses / Premium
-   Target varies by segment and overall portfolio goals
-   Balance profitability with competitive positioning

### Validation Rules

-   All variables in data must have corresponding factors
-   Bands must cover all possible values
-   No overlapping bands allowed
-   Factors must be positive numbers

## Tips for Success

1.  **Start Simple**: Begin with univariate analysis before complex models
2.  **Validate Often**: Check loss ratios after each change
3.  **Use Visualizations**: Plotly charts reveal patterns quickly
4.  **Test Edge Cases**: Ensure bands cover all data points
5.  **Document Changes**: Track your optimization strategy
6.  **Monitor Retention**: Large rate changes impact volume

## Common Commands

``` bash
# Setup environment
make install

# Run the workflow
make render

# Clean generated files
make clean

# Manual Python environment
source .venv/bin/activate
python -m pip install -r requirements.txt
```

## Need Help?

-   **Setup Issues**: See [SETUP.md](SETUP.md)
-   **Game Rules**: See [Pricing-Game-2025.md](Pricing-Game-2025.md)
-   **Technical Details**: Check `pg_utils/methods.py` docstrings
-   **Workflow Questions**: Comments in `workflow.qmd`

## Output Format

Your final `solution/rating_structure.json` should maintain this structure:

``` json
{
  "base_values": {
    "value": 250.0
  },
  "relativities": {
    "province": {
      "RI": 1.0,
      "AS": 1.75,
      "BA": 0.85,
      ...
    },
    "body_type": {
      "sedan": 1.0,
      "4x4": 3.0,
      "pickup": 1.8,
      ...
    },
    "driver_age": {
      "18-25": 1.5,
      "26-35": 1.2,
      "36-50": 1.0,
      ...
    }
  }
}
```

Good luck with your pricing strategy!