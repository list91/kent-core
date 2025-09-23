from vl53l5cx.vl53l5cx import VL53L5CX
import inspect

# Create sensor instance
sensor = VL53L5CX()

# Get all methods and attributes
print("=== VL53L5CX Methods and Attributes ===")
for name in dir(sensor):
    if not name.startswith("_"):
        attr = getattr(sensor, name)
        if callable(attr):
            print(f"METHOD: {name}()")
            try:
                # Try to get method signature
                sig = inspect.signature(attr)
                print(f"  Signature: {name}{sig}")
            except:
                print(f"  (No signature available)")
        else:
            print(f"ATTRIBUTE: {name} = {attr}")

print("\n=== Looking for resolution/zone related methods ===")
for name in dir(sensor):
    if any(keyword in name.lower() for keyword in ["resolution", "zone", "grid", "matrix", "size", "format"]):
        print(f"{name}: {type(getattr(sensor, name))}")

print("\n=== Testing sensor without init ===")
try:
    print(f"Default resolution (before init): {sensor.get_resolution()}")
except Exception as e:
    print(f"Error getting resolution before init: {e}")
