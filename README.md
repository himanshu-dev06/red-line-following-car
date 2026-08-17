# red line following car

An autonomous car simulation built with **Python** and **pygame** that detects and follows a red line using simulated IR sensors.

## Overview
This project simulates a self-driving car navigating a track by detecting a red line using virtual IR sensors. The car adjusts its steering in real time based on sensor input to stay on the line, mimicking how a real line-following robot would behave — entirely in software.

## How it works
- The car is rendered on a pygame window along with a red line path.
- Simulated IR sensors are positioned on the car and detect whether they're over the red line or not.
- Based on which sensors detect the line, the car's steering logic adjusts direction (turn left, turn right, or go straight) to stay centered on the line.

## Tech stack
- Python
- pygame

