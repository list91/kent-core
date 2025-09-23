from vl53l5cx.vl53l5cx import VL53L5CX
import inspect

sensor = VL53L5CX()
sensor.init()

# Get ranging data structure
sensor.start_ranging()
import time
time.sleep(1)

data = sensor.get_ranging_data()
sensor.stop_ranging()

print("=== VL53L5CXResultsData Structure ===")
print(f"Type: {type(data)}")
print(f"Attributes:")
for attr in dir(data):
    if not attr.startswith("_"):
        value = getattr(data, attr)
        if hasattr(value, "__len__") and not isinstance(value, str):
            print(f"  {attr}: length={len(value)}, type={type(value)}")
            if len(value) <= 20:
                print(f"    Values: {value}")
            else:
                print(f"    First 10: {value[:10]}")
                print(f"    Last 10: {value[-10:]}")
        else:
            print(f"  {attr}: {value} (type: {type(value)})")

print("\n=== Analyzing distance_mm array ===")
distances = data.distance_mm
print(f"Total length: {len(distances)}")

# Count zeros and non-zeros
non_zero_count = sum(1 for x in distances if x != 0.0)
zero_count = len(distances) - non_zero_count

print(f"Non-zero values: {non_zero_count}")
print(f"Zero values: {zero_count}")

# Find where non-zero values are located
non_zero_indices = [i for i, x in enumerate(distances) if x != 0.0]
print(f"Non-zero indices: {non_zero_indices}")

# Try different reshape patterns
print("\n=== Testing reshape patterns ===")
import numpy as np

if non_zero_count == 16:
    print("Found exactly 16 non-zero values - trying to extract 4x4:")
    non_zero_values = [distances[i] for i in non_zero_indices]
    matrix_4x4 = np.array(non_zero_values).reshape(4, 4)
    print("4x4 from non-zero values:")
    print(matrix_4x4)

print("\nFirst 16 values as 4x4:")
first_16 = np.array(distances[:16]).reshape(4, 4)
print(first_16)

# Check for different patterns
print("\n=== Checking for patterns ===")
# Maybe 4x4 data is in specific positions within 8x8
full_8x8 = np.array(distances).reshape(8, 8)
print("Full 8x8 matrix:")
print(full_8x8)

print("\nTop-left 4x4 quadrant:")
print(full_8x8[:4, :4])

print("\nEvery other row/col (decimated):")
decimated = full_8x8[::2, ::2]
print(decimated)
