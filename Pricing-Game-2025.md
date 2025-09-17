# Pricing Game 2025

## Context

In this edition of the Pricing Game, you are the actuary of an insurance company competing in a motor Third-Party Liability insurance market.
- All participating teams make up 100% of the market share, and each is randomly assigned a portfolio of customers.
- The market overall is unprofitable, with a loss ratio above 100%.
- Existing policyholders first receive a renewal premium offer from their current insurer. If they decline, they get quotes from every company.

Game structure:

1. Technical Pricing - Derive a technical rating structure based on GLMs to improve profitability.
2. Renewal Pricing – Refine the technical rating structure based on renewal premium increases to retain insureds.
3. New Business – Quote insureds that leave other companies to gain market share while mantaining profitable business.

## Market Report

- Total number of insureds: 150,000
- player_1: 34,337 (22.9%)
- player_2: 30,306 (20.2%)
- player_3: 30,980 (20.7%)
- player_4: 33,409 (22.3%)
- player_5: 20,968 (14.0%)

| Player | Policies | Market Share | Premium | Losses | LR | Avg Comm Prem/Policy | Loss/Exposure |
|--------|----------:|-------------:|--------:|-------:|----:|---------------------:|--------------:|
| 1 | 34,337 | 22.9% | $17,511,096 | $18,264,118 | 104.3% | $509.98 | $560.58 |
| 2 | 30,306 | 20.2% | $15,508,174 | $16,444,553 | 106.0% | $511.72 | $571.48 |
| 3 | 30,980 | 20.7% | $15,420,153 | $16,658,489 | 108.0% | $497.75 | $566.72 |
| 4 | 33,409 | 22.3% | $18,791,244 | $19,326,902 | 102.9% | $562.46 | $609.17 |
| 5 | 20,968 | 14.0% | $10,979,059 | $11,820,886 | 107.7% | $523.61 | $594.03 |

## Competition Scoring

Final Performance:
- Profitability Ranking: 3/2/1/0 points

Improvement Achievement Score:
- LR Improvement: +1/-1 points per 1% Loss Ratio decrease/increase
- Market Share Improvement: +1/-1 point per 1% market share growth/shrink, with a low cap of -5 points 

## Goals

- Focus on making your own portfolio profitable
- Do not lose significant amount of business, i.e., avoid retention levels below 60%
- Consider your initial position in the market before launching your strategy

## Data Description

Each team receives a `loss_data.csv` file containing their assigned portfolio of motor TPL policies and a `rating_structure.json` that represents its current rating structure that was applied for existing customers.

### Data (`loss_data.csv`)

#### Policy Information
- **policy_id**: Unique identifier for each policy
- **effective_date** / **expiration_date**: Policy period dates
- **cancellation_date**: Date of early cancellation (if applicable)
- **in_force**: Boolean flag indicating active policies (excludes historical cancellations)
- **exposure**: Policy exposure (typically fractional based on policy duration)
- **player_id**: Team assignment identifier
- **commercial_premium**: Current premium charged to the customer

#### Loss Information
- **claim_counts**: Number of claims per policy
- **loss_amt**: Total loss amount per policy

#### Risk Variables

**Ordinal Variables** (continuous ranges):
- **driver_age**: Driver age (18-100 years)
- **vehicle_age**: Vehicle age (0-30 years) 
- **horsepower**: Engine horsepower (40-300 HP)

**Nominal Variables** (categorical levels):
- **province**: Geographic region (13 provinces: RI, NJ, SH, MK, AS, JZ, BA, MD, QS, HA, HS, JF, TB)
- **vehicle_make**: Vehicle manufacturer (Toyota, Chevrolet, Ford, Hyundai, Isuzu, KIA, Mercedes, other)
- **body_type**: Vehicle type (sedan, heavycomm, lightcomm, pickup, 4x4)
- **vehicle_color**: Vehicle color (white, black, blue, silver, grey, red, other)
- **vehicle_transmission**: Transmission type (manual, automatic)

### Rating Structure (`rating_structure.json`)

#### Structure Format
```json
{
  "base_values": {
    "value": 525.03
  },
  "relativities": {
    "driver_age": {
      "18-25": 1.2500,
      "26-35": 1.0000,
      "36-50": 0.9500,
      "51-inf": 0.8500
    },
    "province": {
      "RI": 1.0000,
      "NJ": 1.1200,
      "SH": 0.9800
    }
  },
  "base_group": "driver_age: 26-35, province: RI, ..."
}
```

#### Premium Calculation Examples

**Example 1: Base Group**
- Driver age: 28 years (26-35 group) → Relativity: 1.0000
- Province: RI → Relativity: 1.0000
- **Premium Calculation**: $525.03 × 1.0000 × 1.0000 = **$525.03**

**Example 2: High-Risk Profile**
- Driver age: 22 years (18-25 group) → Relativity: 1.2500  
- Province: NJ → Relativity: 1.1200
- **Premium Calculation**: $525.03 × 1.2500 × 1.1200 = **$735.04**

## Submission Guidelines

- Each team is required to submit a single rating structure file (`new_rating_structure.json`). This file will be used to price both renewal and new policies.

---
