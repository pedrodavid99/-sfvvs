import pandas as pd
import numpy as np
from scipy import stats
from typing import Dict, Tuple, List


def compare_lr_test_glm(model_unrestricted, model_restricted):
    """
    Likelihood ratio test for nested GLM models.
    
    Formula: LR = -2 * (LL_restricted - LL_unrestricted)
    where LR ~ Chi-square(df_diff)
    
    Parameters:
        model_unrestricted: Fitted GLM model with more parameters
        model_restricted: Fitted GLM model with fewer parameters (nested)
    
    Returns:
        lr_stat: Likelihood ratio statistic (chi-square distributed)
        p_value: P-value from chi-square distribution  
        df_diff: Degrees of freedom for the test
    """
    # Get log-likelihoods
    llf_unrestricted = model_unrestricted.llf
    llf_restricted = model_restricted.llf
    
    # LR statistic = -2 * (LL_restricted - LL_unrestricted)
    # This follows chi-square distribution
    lr_stat = -2 * (llf_restricted - llf_unrestricted)
    
    # Degrees of freedom = difference in number of parameters
    # df_resid = n - p, so smaller df_resid means more parameters
    df_diff = model_restricted.df_resid - model_unrestricted.df_resid
    
    # P-value from chi-square distribution (survival function)
    p_value = stats.chi2.sf(lr_stat, df_diff)
    
    return lr_stat, p_value, df_diff


def create_bands_from_quantiles(series: pd.Series, n_quantiles: int = 4) -> Dict[str, Tuple[float, float]]:
    """
    Create bands based on quantiles of a numeric variable.
    Follows rating JSON format: 'x-y', '0-y', 'x-inf' (uses 0 instead of -inf for lower bounds)
    
    Parameters:
        series: Numeric series to band
        n_quantiles: Number of quantiles (4 = quartiles, 5 = quintiles)
    
    Returns:
        Dictionary with band labels as keys and (min, max) tuples as values
    """
    # Get quantile cut points
    quantiles = np.linspace(0, 1, n_quantiles + 1)
    cuts = series.quantile(quantiles).values
    
    # Round and make unique
    cuts = np.unique(np.round(cuts, 0))
    
    # Create bands dictionary following rating JSON format
    bands = {}
    for i in range(len(cuts) - 1):
        if i == 0:
            # First band: 0 to first cut
            label = f"0-{cuts[i+1]:.0f}"
            bands[label] = (0, cuts[i+1])
        elif i == len(cuts) - 2:
            # Last band: last cut to inf
            label = f"{cuts[i]:.0f}-inf"
            bands[label] = (cuts[i], float('inf'))
        else:
            # Middle bands: cut to cut
            label = f"{cuts[i]:.0f}-{cuts[i+1]:.0f}"
            bands[label] = (cuts[i], cuts[i+1])
    
    return bands


def apply_bands(series: pd.Series, bands: Dict[str, Tuple[float, float]]) -> pd.Series:
    """
    Apply bands to a numeric series.
    
    Parameters:
        series: Numeric series to band
        bands: Dictionary with band labels and (min, max) tuples
    
    Returns:
        Categorical series with band labels
    """
    result = pd.Series(index=series.index, dtype='object')
    
    for label, (min_val, max_val) in bands.items():
        if max_val == float('inf'):
            # Last band: include min_val and everything above
            mask = series >= min_val
        else:
            # All other bands: include min_val, exclude max_val (except for exact matches at series max)
            mask = (series >= min_val) & (series < max_val)
            # Special case: include values that equal max_val if it's the actual maximum in the series
            if max_val == series.max():
                mask = mask | (series == max_val)
        
        result[mask] = label
    
    return pd.Categorical(result, categories=list(bands.keys()), ordered=True)


def band_numeric_variables(df: pd.DataFrame, numeric_vars: List[str], n_quantiles: int = 4) -> Tuple[pd.DataFrame, Dict[str, Dict[str, Tuple[float, float]]]]:
    """
    Apply banding to all numeric variables in a dataframe.
    
    Parameters:
        df: DataFrame to modify
        numeric_vars: List of numeric variable names to band
        n_quantiles: Number of quantiles for banding
    
    Returns:
        Tuple of (DataFrame with new banded columns, dictionary of bands per variable)
    """
    df_result = df.copy()
    bands_dict = {}
    
    for var in numeric_vars:
        if var in df.columns:
            # Create bands
            bands = create_bands_from_quantiles(df[var], n_quantiles)
            bands_dict[var] = bands
            
            # Apply bands
            df_result[f'{var}_band'] = apply_bands(df[var], bands)
    
    return df_result, bands_dict


def compare_add_one_variable(baseline_model, baseline_formula: str, variables_to_test: List[str], 
                             data: pd.DataFrame, family, offset=None) -> pd.DataFrame:
    """
    Test adding each variable individually to baseline model and return LR test table.
    
    Parameters:
        baseline_model: Fitted baseline GLM model
        baseline_formula: Formula string of baseline model  
        variables_to_test: List of variables to test
        data: DataFrame with the data
        family: GLM family
        offset: Model offset (optional)
    
    Returns:
        DataFrame with variables sorted by significance
    """
    import statsmodels.formula.api as smf
    
    results = []
    baseline_deviance = baseline_model.deviance
    
    for var in variables_to_test:
        # Build extended formula
        if baseline_formula.endswith("~ 1"):
            extended_formula = baseline_formula.replace("~ 1", f"~ C({var})")
        else:
            extended_formula = baseline_formula + f" + C({var})"
        
        try:
            # Fit extended model
            extended_model = smf.glm(
                formula=extended_formula,
                data=data,
                family=family,
                offset=offset
            ).fit()
            
            # Run LR test
            lr_stat, p_value, df = compare_lr_test_glm(extended_model, baseline_model)
            
            results.append({
                'Variable': var,
                'Deviance_Reduction': baseline_deviance - extended_model.deviance,
                'DF': df,
                'P_Value': p_value
            })
        except:
            pass
    
    if results:
        df_results = pd.DataFrame(results).sort_values('P_Value')
        df_results['P_Value'] = df_results['P_Value'].apply(
            lambda x: f"{x:.4e}" if x < 0.0001 else f"{x:.4f}"
        )
        return df_results
    
    return pd.DataFrame()


def calculate_observed_vs_predicted(data: pd.DataFrame, group_var: str, 
                                   observed_col: str, predicted_col: str, 
                                   offset_col: str) -> pd.DataFrame:
    """
    Calculate observed and predicted rates by group.
    
    Parameters:
        data: DataFrame with observations
        group_var: Variable to group by
        observed_col: Name of observed response column
        predicted_col: Name of predicted response column  
        offset_col: Name of offset column (exposure or claim_counts)
    
    Returns:
        DataFrame with observed rate, predicted rate, and offset sum by group
    """
    grouped = data.groupby(group_var, observed=True).agg({
        observed_col: 'sum',
        predicted_col: 'sum',
        offset_col: 'sum'
    }).reset_index()
    
    # Calculate rates
    grouped['observed_rate'] = grouped[observed_col] / grouped[offset_col]
    grouped['predicted_rate'] = grouped[predicted_col] / grouped[offset_col]
    
    # Rename columns for clarity
    grouped.columns = [group_var, 'observed_sum', 'predicted_sum', 'offset_sum', 
                       'observed_rate', 'predicted_rate']
    
    return grouped


def create_manual_bands(data: pd.DataFrame, variable: str, cutpoints: List[float]) -> Tuple[pd.DataFrame, Dict[str, Tuple[float, float]]]:
    """
    Create bands manually using specified cutoff points.
    
    Parameters:
        data: DataFrame containing the data
        variable: Name of the variable to band
        cutpoints: List of cutoff points (e.g., [30, 45, 60] creates 4 bands: 0-30, 30-45, 45-60, 60-inf)
    
    Returns:
        Tuple of (DataFrame with updated/created band column, dictionary of band definitions)
    """
    # Ensure cutpoints are sorted
    cutpoints = sorted(cutpoints)
    
    # Create bands dictionary following rating JSON format
    bands = {}
    
    # First band: 0 to first cutpoint
    bands[f"0-{cutpoints[0]:.0f}"] = (0, cutpoints[0])
    
    # Middle bands
    for i in range(len(cutpoints) - 1):
        bands[f"{cutpoints[i]:.0f}-{cutpoints[i+1]:.0f}"] = (cutpoints[i], cutpoints[i+1])
    
    # Last band: last cutpoint to inf
    bands[f"{cutpoints[-1]:.0f}-inf"] = (cutpoints[-1], float('inf'))
    
    # Apply bands to create or update the band column
    band_col_name = f'{variable}_band'
    data[band_col_name] = apply_bands(data[variable], bands)
    
    # Print summary
    print(f"Created {len(bands)} bands for {variable}:")
    for band_label in bands.keys():
        count = (data[band_col_name] == band_label).sum()
        pct = (count / len(data) * 100)
        print(f"  {band_label}: {count:,} policies ({pct:.1f}%)")
    
    return data, bands


def extract_relativities_table(model, selected_vars: List[str], data: pd.DataFrame) -> Tuple[pd.DataFrame, Dict[str, str]]:
    """
    Extract relativities table from a fitted GLM model and identify base levels.
    
    Parameters:
        model: Fitted GLM model
        selected_vars: List of variables in the model
        data: DataFrame containing the data (to find all levels)
    
    Returns:
        Tuple of (DataFrame with relativities and CIs, Dictionary of base levels)
    """
    # Extract relativities and confidence intervals
    relativities = np.exp(model.params)
    ci_lower = np.exp(model.conf_int()[0])
    ci_upper = np.exp(model.conf_int()[1])
    
    # Create DataFrame
    relativities_df = pd.DataFrame({
        'Parameter': relativities.index,
        'Relativity': relativities.values,
        'CI_Lower': ci_lower.values,
        'CI_Upper': ci_upper.values
    })
    
    # Identify base levels
    base_levels = {}
    for var in selected_vars:
        # Check if this variable has parameters in the model
        var_params = [p for p in relativities.index if f'C({var})' in p]
        
        if var_params:
            # Extract the levels that appear in parameters
            param_levels = [p.split('[T.')[-1].replace(']', '') for p in var_params]
            
            # Find the base level
            if var in data.columns:
                all_levels = data[var].unique()
                base_level_list = [level for level in all_levels if str(level) not in param_levels]
                if base_level_list:
                    base_levels[var] = str(base_level_list[0])
    
    return relativities_df, base_levels


def band_numeric_variables(data: pd.DataFrame, numeric_vars: List[str], n_quantiles: int = 4, weight_col: str = 'exposure') -> Tuple[pd.DataFrame, Dict]:
    """
    Band multiple numeric variables at once using weighted quantiles.
    
    Parameters:
        data: DataFrame containing the variables to band
        numeric_vars: List of numeric variable names to band
        n_quantiles: Number of quantiles for banding (4 = quartiles, 5 = quintiles, etc.)
        weight_col: Column to use for weighting ('exposure' for frequency, 'claim_counts' for severity)
    
    Returns:
        Tuple of (modified DataFrame with _band columns, dictionary of bands for each variable)
    """
    data_copy = data.copy()
    all_bands = {}
    
    for var in numeric_vars:
        if var in data_copy.columns and weight_col in data_copy.columns:
            # Create weighted quantiles
            # Sort by the variable and get cumulative weights
            sorted_data = data_copy.sort_values(var)
            cumulative_weights = sorted_data[weight_col].cumsum()
            total_weight = cumulative_weights.iloc[-1]
            
            # Find quantile cut points based on weighted distribution
            quantile_points = []
            for i in range(1, n_quantiles):
                target_weight = (i / n_quantiles) * total_weight
                # Find the value where cumulative weight reaches target
                idx = (cumulative_weights >= target_weight).idxmax()
                quantile_points.append(sorted_data.loc[idx, var])
            
            # Create bands using the quantile points
            quantile_points = sorted(list(set(quantile_points)))  # Remove duplicates and sort
            
            # Build cuts array including min and max
            cuts = [data_copy[var].min()] + quantile_points + [data_copy[var].max()]
            cuts = sorted(list(set(cuts)))  # Remove duplicates
            
            # Create bands dictionary
            bands = {}
            for i in range(len(cuts) - 1):
                if i == 0:
                    # First band: Always start from 0 for user-friendly classification
                    # Use the first quantile cutoff as the upper bound
                    upper_bound = cuts[i+1]
                    label = f"0-{upper_bound:.0f}"
                    bands[label] = (0, upper_bound)
                elif i == len(cuts) - 2:
                    # Last band: last cut to inf
                    label = f"{cuts[i]:.0f}-inf"
                    bands[label] = (cuts[i], float('inf'))
                else:
                    # Middle bands: cut to cut
                    label = f"{cuts[i]:.0f}-{cuts[i+1]:.0f}"
                    bands[label] = (cuts[i], cuts[i+1])
            
            # Apply bands to create the _band column
            band_col = f"{var}_band"
            data_copy[band_col] = apply_bands(data_copy[var], bands)
            all_bands[var] = bands
            
            print(f"Created {band_col} with {len(bands)} bands")
    
    return data_copy, all_bands


def get_base_level_by_weight(data: pd.DataFrame, variable: str, weight_col: str = 'exposure') -> str:
    """
    Find the base level for a variable based on highest weight (exposure or claim counts).
    
    Parameters:
        data: DataFrame containing the variable and weight column
        variable: Variable name to find base level for
        weight_col: Weight column ('exposure', 'claim_counts', etc.)
    
    Returns:
        Base level (string) with highest total weight
    """
    if variable not in data.columns or weight_col not in data.columns:
        return None
    
    # Group by variable and sum the weight
    weight_by_level = data.groupby(variable, observed=True)[weight_col].sum().sort_values(ascending=False)
    base_level = str(weight_by_level.index[0])
    
    print(f"Base level for {variable}: {base_level} (weight: {weight_by_level.iloc[0]:,.0f})")
    
    return base_level


def build_glm_formula(response_var: str, 
                     risk_variables: List[str], 
                     data: pd.DataFrame,
                     offset_col: str = 'exposure',
                     reference_level: str = 'highest_weight') -> str:
    """
    Build GLM formula string with proper base level specification.
    
    Parameters:
        response_var: Response variable name (e.g., 'claim_counts', 'loss_amt', 'predicted_pure_premium')
        risk_variables: List of risk variables to include in the model
        data: DataFrame containing the variables
        offset_col: Offset column to determine base levels ('exposure', 'claim_counts', etc.)
        reference_level: Method for selecting reference levels ('highest_weight' only supported for now)
    
    Returns:
        Complete GLM formula string ready for statsmodels
    
    Examples:
        >>> build_glm_formula('claim_counts', ['driver_age_band', 'horsepower_band'], df, 'exposure')
        'claim_counts ~ C(driver_age_band, Treatment(reference="35-44")) + C(horsepower_band, Treatment(reference="106-132"))'
        
        >>> build_glm_formula('loss_amt', [], df)  # No variables
        'loss_amt ~ 1'
    """
    # Validate reference level method
    if reference_level != 'highest_weight':
        raise ValueError(f"reference_level '{reference_level}' not supported. Only 'highest_weight' is currently available.")
    
    # Handle intercept-only model
    if not risk_variables:
        return f"{response_var} ~ 1"
    
    # Filter variables that exist in the data
    available_vars = [var for var in risk_variables if var in data.columns]
    
    if not available_vars:
        print(f"Warning: None of the specified variables {risk_variables} found in data. Using intercept-only model.")
        return f"{response_var} ~ 1"
    
    # Build formula terms with base levels
    formula_parts = []
    
    for var in available_vars:
        if reference_level == 'highest_weight':
            # Get base level with highest offset
            base_level = get_base_level_by_weight(data, var, offset_col)
            
            if base_level:
                # Create factor with explicit base level
                formula_parts.append(f"C({var}, Treatment(reference='{base_level}'))")
            else:
                # Fallback to regular categorical
                formula_parts.append(f"C({var})")
    
    # Combine into full formula
    formula_terms = " + ".join(formula_parts)
    formula = f"{response_var} ~ {formula_terms}"
    
    print(f"GLM formula: {formula}")
    
    return formula


def apply_bands_from_other_dataset(target_data: pd.DataFrame, source_bands: Dict[str, Dict[str, Tuple[float, float]]], suffix: str = '_sev') -> pd.DataFrame:
    """
    Apply bands from another dataset to the target dataset.
    This is useful when you want to use severity bands on frequency dataset for prediction.
    
    Parameters:
        target_data: DataFrame to add bands to (e.g., frequency_dataset)
        source_bands: Band definitions from another dataset (e.g., sev_bands)
        suffix: Suffix to add to band column names (e.g., '_sev' creates 'driver_age_sev_band')
    
    Returns:
        DataFrame with new band columns added
    """
    result_data = target_data.copy()
    
    print(f"🔄 Transferring bands to target dataset with suffix '{suffix}':")
    
    for variable, bands in source_bands.items():
        if variable in result_data.columns:
            # Create new band column name with suffix
            band_col_name = f'{variable}{suffix}_band'
            
            # Apply the bands to the target dataset
            result_data[band_col_name] = apply_bands(result_data[variable], bands)
            
            print(f"  ✅ Created {band_col_name} from {variable}")
            
            # Show sample distribution
            print(f"     Sample distribution:")
            for band_label, count in result_data[band_col_name].value_counts().head(3).items():
                pct = count / len(result_data) * 100
                print(f"       {band_label}: {count:,} ({pct:.1f}%)")
        else:
            print(f"  ⚠️  Variable {variable} not found in target dataset, skipping")
    
    return result_data