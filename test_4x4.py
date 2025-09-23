from vl53l5cx.vl53l5cx import VL53L5CX
import numpy as np

sensor = VL53L5CX()
sensor.init()

print(f"Default resolution: {sensor.get_resolution()}")

# Set to 4x4
sensor.set_resolution(16)
print(f"After set to 16: {sensor.get_resolution()}")

sensor.start_ranging()
import time
time.sleep(1)

data = sensor.get_ranging_data()
distances = data.distance_mm

print(f"Data array length: {len(distances)}")
print(f"Data: {distances}")

# Try reshape 4x4
if len(distances) == 16:
    matrix_4x4 = np.array(distances).reshape(4, 4)
    print("4x4 matrix:")
    print(matrix_4x4)
elif len(distances) == 64:
    print("Still getting 64 points! Sensor didnt switch to 4x4")
    matrix_8x8 = np.array(distances).reshape(8, 8)
    print("8x8 matrix:")
    print(matrix_8x8)

sensor.stop_ranging()
