SAMPLE_RATE = 44_100
# A longer window gives the low E string enough frequency resolution.
BUFFER_SIZE = 16_384
A4_HZ = 440.0

# Standard guitar tuning, from the thickest string to the thinnest.
GUITAR_STRINGS = {
    "Low E": ("E2", 82.41),
    "A": ("A2", 110.00),
    "D": ("D3", 146.83),
    "G": ("G3", 196.00),
    "B": ("B3", 246.94),
    "High E": ("E4", 329.63),
}

