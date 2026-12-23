# IESCO residential energy rates — February 2026
# Source: https://www.iesco.com.pk/tariff-guide

PROTECTED_RATES = {
    100: 10.54,
    200: 13.01
}

UNPROTECTED_RATES = {
    100: 22.44,
    200: 28.91,
    300: 33.10,
    400: 36.46,
    500: 38.95,
    600: 40.22,
    700: 41.85,
    float("inf"): 47.20
}
PROTECTED_FIXED = {100: 200, 200: 300}
UNPROTECTED_FIXED = {
    100: 275, 200: 300, 300: 350, 400: 400, 500: 500, float("inf"): 675
}
