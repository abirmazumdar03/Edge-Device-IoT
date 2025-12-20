import os, sys
from os.path import dirname, join, abspath
parent_dir_path = abspath(join(dirname(__file__), '..'))
sys.path.insert(0, parent_dir_path)
from sensor.fake_sensor import FakeSensor

sensor = FakeSensor()

for _ in range(5):
    print(sensor.read())

