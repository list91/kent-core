#!/bin/bash

# Force restart script for Kent Core Sensor Service
# This script completely kills all existing processes and starts fresh ones

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"

echo "=== Force Restart Kent Core Sensor Service ==="
echo ""
echo "Step 1: Killing ALL existing sensor and camera processes..."

# Kill all python processes related to the project
pkill -f "kent-core/main.py" || true
pkill -f "sensor_service/reader.py" || true
pkill -f "sensor_service/listener.py" || true
pkill -f "SensorReader" || true
pkill -f "SensorListener" || true
pkill -f "vl53l5cx" || true

# Kill all libcamera processes
echo "Killing libcamera processes..."
pkill -f "libcamera" || true
pkill -f "raspistill" || true
pkill -f "raspivid" || true
pkill -f "rpicam" || true

# Give processes time to die gracefully
sleep 2

# Force kill if any still alive
echo "Force killing any remaining processes..."
pkill -9 -f "kent-core/main.py" || true
pkill -9 -f "sensor_service/reader.py" || true
pkill -9 -f "sensor_service/listener.py" || true
pkill -9 -f "libcamera" || true

# Kill any process using port 5555
echo "Step 2: Freeing port 5555..."
fuser -k 5555/tcp 2>/dev/null || true

# Clean up PID files
rm -f /tmp/kent-sensor-service/*.pid

# Clean up lock files
rm -f /tmp/sensor_*.lock
rm -f /var/lock/i2c-* 2>/dev/null || true

# Clean up shared memory segments (camera related)
echo "Step 3: Cleaning up shared memory..."
rm -f /dev/shm/libcamera* 2>/dev/null || true

echo "All old processes and resources cleaned"
echo ""

# Wait to ensure all resources are released
echo "Waiting for resources to be fully released..."
sleep 3

# Check if port is really free
if lsof -i:5555 >/dev/null 2>&1; then
    echo "WARNING: Port 5555 still in use, forcing cleanup..."
    lsof -ti:5555 | xargs kill -9 2>/dev/null || true
    sleep 2
fi

# Reset I2C bus if needed (for sensor)
echo "Step 4: Resetting I2C bus..."
if [ -e /sys/class/i2c-adapter/i2c-1 ]; then
    echo 1 > /sys/class/i2c-adapter/i2c-1/delete_device 2>/dev/null || true
    sleep 1
fi

echo "Starting fresh service..."
echo ""

# Now start fresh using main.py
cd "$PROJECT_DIR"
nohup "$PROJECT_DIR/venv/bin/python3" "$PROJECT_DIR/main.py" > "$PROJECT_DIR/logs/main_nohup.log" 2>&1 &
PID=$!
echo "Service started with PID: $PID"
echo ""

# Wait and verify it's running
sleep 3
if kill -0 $PID 2>/dev/null; then
    echo "✓ Service is running successfully"
    echo ""
    echo "To monitor logs:"
    echo "  tail -f $PROJECT_DIR/logs/sensor_reader.log"
    echo "  tail -f $PROJECT_DIR/logs/sensor_listener.log"
    echo "  tail -f $PROJECT_DIR/logs/main_nohup.log"
else
    echo "✗ Service failed to start - check logs"
    exit 1
fi