"""Central engineering constants for Package-2 analytics engines."""

ARCHITECTURE_VERSION = "1.3.0"
ARCHITECTURE_STATUS = "FROZEN"

DEFAULT_DIVERSITY_FACTOR = 0.80
AIR_SIMULTANEITY_FACTOR = 0.85
WATER_DIVERSITY_FACTOR = 0.75

TRANSFORMER_POWER_FACTOR = 0.90
DG_POWER_FACTOR = 0.80

CFM_PER_CMH = 1.0 / 1.69901082
LITERS_PER_KL = 1000.0
LITERS_PER_DAY_PER_LPH = 24.0
LITERS_PER_DAY_PER_LPM = 1440.0
LPM_FROM_LPD = 1.0 / LITERS_PER_DAY_PER_LPM
SQM_PER_SQFT = 0.09290304

SPACE_UTILIZATION_THRESHOLDS = {
    "under_utilized_max": 40.0,
    "normal_max": 75.0,
    "highly_utilized_max": 90.0,
}

CAPEX_INVESTMENT_THRESHOLDS_INR = {
    "low_max": 10000000,
    "medium_max": 25000000,
    "high_max": 50000000,
}

LIFECYCLE_REPLACEMENT_THRESHOLDS_PERCENT = {
    "healthy_max": 40.0,
    "monitor_max": 70.0,
    "plan_replacement_max": 90.0,
}

LIFECYCLE_RISK_THRESHOLDS_PERCENT = {
    "low_max": 10.0,
    "medium_max": 25.0,
    "high_max": 50.0,
}

FACTORY_HEALTH_WEIGHTS = {
    "utilities": 0.20,
    "space": 0.20,
    "capex": 0.20,
    "lifecycle": 0.20,
    "data_quality": 0.20,
}

ELECTRICAL_STANDARD_TRANSFORMER_RATINGS = (
    63,
    100,
    160,
    200,
    250,
    315,
    400,
    500,
    630,
    800,
    1000,
    1250,
    1600,
    2000,
    2500,
    3150,
    4000,
)

ELECTRICAL_STANDARD_DG_RATINGS = (
    62.5,
    100,
    125,
    160,
    250,
    320,
    400,
    500,
    625,
    750,
    1000,
    1250,
    1600,
    2000,
    2500,
    3150,
    4000,
)

STANDARD_COMPRESSOR_RATINGS_CFM = (
    500,
    1000,
    1500,
    2000,
    3000,
    4000,
    5000,
    7500,
    10000,
    15000,
    20000,
    30000,
    40000,
    50000,
    60000,
    75000,
    100000,
)
