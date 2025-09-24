# TrainingPeaks Workout Suggestion Tool

A CLI application that analyzes your TrainingPeaks workout data and suggests your next workout based on your recent training load, available time, and activity preference.

## Features

- **Training Load Analysis**: Calculates your 14-day Training Stress Score (TSS) to assess recent training load
- **Smart Suggestions**: Recommends workouts based on training periodization principles
- **Personalized**: Considers your available time and activity preference (cycling, running, swimming)
- **Recovery Monitoring**: Automatically suggests recovery workouts when needed
- **Multiple Workout Types**: Supports Recovery, Endurance, Tempo, VO2 Max, and Strength workouts
- **Professional Templates**: Uses established training methodologies with structured workout phases
- **Alternative Suggestions**: Provides multiple workout options before file export
- **File Export**: Creates FIT and ZWO files compatible with Garmin, Zwift, TrainingPeaks, and other platforms

## How It Works

The tool analyzes your recent training history to determine:

1. **Training Phase**: Based on your 14-day TSS load:
   - **Build Phase** (TSS < 200): Low load, can handle more intensity
   - **Maintain Phase** (TSS 200-400): Moderate load, balanced approach
   - **Recovery Phase** (TSS > 400): High load, needs recovery

2. **Recovery Needs**: Checks if your last workout was high intensity (TSS > 80)

3. **Workout Selection**: Matches appropriate workout type to your:
   - Current training phase
   - Available time
   - Activity preference
   - Recovery needs

## Installation

1. **Clone the repository**:
   ```bash
   git clone <repository-url>
   cd training_peaks_auto_generate_workout
   ```

2. **Set up conda environment**:
   ```bash
   conda activate training_peaks_312
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Prepare your data**:
   - Export your workout data from TrainingPeaks as a CSV file
   - Save it as `data/workouts.csv` in the project directory

## Usage

### Basic Usage

Run the application:

```bash
python src/main.py
```

The tool will:
1. Display your recent training summary
2. Prompt you for available workout time (minutes)
3. Ask for your preferred activity type
4. Suggest an appropriate workout with professional template structure
5. Offer alternative workout suggestions
6. Allow export to FIT or ZWO format

### Example Session

```
============================================================
TrainingPeaks Workout Suggestion Tool
============================================================
Recent 14-day Training Stress Score: 95.6
Total workouts processed: 4

Recent workouts:
  1. 2025-09-20 - JOIN Cycling - 2 sets 5x 1 min strength (TSS: 64.37)
  2. 2025-09-21 - JOIN Cycling - Sprint-threshold-sprint (TSS: 31.27)
  3. 2025-09-22 - JOIN Cycling - Reversed steigerungs (TSS: 47.43)

============================================================
Let's suggest your next workout!

How much time do you have available? (minutes): 60
What activity do you want to do? (cycling/running/swimming): cycling

============================================================
SUGGESTED WORKOUT
============================================================
VO2 Max Intervals
Duration: 60 minutes
Intensity: Hard
Target TSS: 90.0
Description: High-intensity intervals at VO2 max. Short, hard efforts with recovery between.

Training Context:
   • Recent 14-day TSS: 95.6
   • Training phase: Build
   • Recovery needed: No

============================================================

Template: VO2 Max Intervals - Build Phase
Category: Intervals
Phase: Build
Tags: vo2max, intervals, build

ENHANCED WORKOUT STRUCTURE:
============================================================
Total Duration: 60 minutes

Zone Distribution:
  ENDURANCE: 15min (25%)
  VO2MAX: 15min (25%)
  ACTIVE_RECOVERY: 30min (50%)

  19:17 - Warmup (ENDURANCE) @ 50-75% FTP
  15:25 - VO2 Max Interval 1 (VO2MAX) @ 95-105% FTP
  03:51 - Recovery (ACTIVE_RECOVERY) @ 60-70% FTP
  15:25 - VO2 Max Interval 2 (VO2MAX) @ 95-105% FTP
  03:51 - Recovery (ACTIVE_RECOVERY) @ 60-70% FTP
  12:51 - VO2 Max Interval 3 (VO2MAX) @ 95-105% FTP
  19:17 - Cooldown (ENDURANCE) @ 55-65% FTP

============================================================

Would you like to see alternative workout suggestions? (y/n): y

Generating alternative workout suggestions...

============================================================
ALTERNATIVE WORKOUT SUGGESTIONS
============================================================

1. Sweet Spot Training
   Duration: 60 minutes
   Intensity: Moderately Hard
   Target TSS: 67.5
   Sweet spot training at 88-93% FTP for maximum aerobic adaptation.

2. Endurance Base
   Duration: 60 minutes
   Intensity: Moderate
   Target TSS: 52.5
   Steady aerobic effort to build endurance foundation and aerobic capacity.

3. Threshold Development
   Duration: 60 minutes
   Intensity: Hard
   Target TSS: 82.5
   Sustained efforts at lactate threshold to improve FTP.

============================================================

Select a workout (1-3) or 'o' for original: o
Keeping original suggestion.

============================================================
Workout File Export:
Export workout file? (f)it / (z)wo / (n)o: z

Generating ZWO file...

ZWO Structure Preview:
========================================
ZWO Preview - VO2 Max Intervals
Sport: bike
Total Duration: 60 minutes

  Warmup: 19min
  Intervals: 3 x 15min work / 3min recovery
  Cooldown: 19min
========================================

ZWO file created successfully!
File saved as: VO2_Max_Intervals_20250924_224148.zwo
Full path: /home/user/training_peaks_auto_generate_workout/VO2_Max_Intervals_20250924_224148.zwo

Compatible with:
   • TrainingPeaks (planned workouts)
   • Zwift (custom workouts)
   • TrainerRoad
   • Intervals.icu
   • Most training platforms

============================================================
Have a great workout!
```

## Workout Types

### Recovery
- **Duration**: 30-90 minutes
- **Intensity**: Very Easy
- **Target TSS/hour**: 20
- **When**: High recent TSS, after hard workouts

### Endurance Base
- **Duration**: 60-180 minutes
- **Intensity**: Moderate
- **Target TSS/hour**: 45
- **When**: Longer time available, building aerobic base

### Sweet Spot Training
- **Duration**: 45-120 minutes
- **Intensity**: Moderately Hard
- **Target TSS/hour**: 75
- **When**: Medium duration, threshold training

### VO2 Max Intervals
- **Duration**: 45-90 minutes
- **Intensity**: Hard
- **Target TSS/hour**: 90
- **When**: Build phase, shorter high-intensity sessions

### Strength Intervals
- **Duration**: 45-75 minutes
- **Intensity**: Variable
- **Target TSS/hour**: 60
- **When**: Short time available, low-cadence power training

### Threshold Development
- **Duration**: 60-120 minutes
- **Intensity**: Hard
- **Target TSS/hour**: 85
- **When**: FTP improvement focus

### Anaerobic Power
- **Duration**: 45-75 minutes
- **Intensity**: Very Hard
- **Target TSS/hour**: 95
- **When**: Peak phase, neuromuscular power development

## File Formats

### FIT Files
- Compatible with Garmin Connect, Zwift, TrainerRoad
- Structured workout format with power/pace targets
- Direct upload to most training devices

### ZWO Files
- Compatible with TrainingPeaks, Zwift, Intervals.icu
- XML-based workout format
- Supports intervals, steady state, warmup/cooldown elements

## Data Format

The tool expects a TrainingPeaks CSV export with these columns:
- `Title`: Workout name
- `WorkoutDay`: Date (YYYY-MM-DD format)
- `TSS`: Training Stress Score (optional but recommended)
- `WorkoutType`: Activity type
- Additional columns are supported but not required

## Testing

Run the test suite:

```bash
# Activate environment
conda activate training_peaks_312

# Run all tests
python -m unittest discover tests -v

# Run specific test modules
python -m unittest tests.test_parser -v
python -m unittest tests.test_workout_generator -v
```

## Project Structure

```
training_peaks_auto_generate_workout/
├── src/
│   ├── main.py                      # Main CLI application
│   ├── parser.py                    # CSV parsing with error handling
│   ├── workout_generator.py         # Core workout suggestion logic
│   ├── fit_generator.py             # FIT file generation
│   ├── zwo_generator.py             # ZWO file generation
│   ├── workout_templates.py         # Professional workout templates
│   └── enhanced_workout_generator.py # Enhanced template-based generation
├── tests/
│   ├── test_parser.py               # Parser tests
│   └── test_workout_generator.py    # Workout generator tests
├── data/
│   └── workouts.csv                 # Your TrainingPeaks data (not included)
├── requirements.txt                 # Dependencies
└── README.md                       # This file
```

## Customization

### Adjusting TSS Thresholds

Modify the thresholds in `suggest_workout()` function (`src/workout_generator.py`):

```python
if recent_tss < 200:
    training_phase = "build"
elif recent_tss < 400:
    training_phase = "maintain"
else:
    training_phase = "recovery"
```

### Adding New Workout Templates

1. Add new templates to `ALL_WORKOUT_TEMPLATES` in `src/workout_templates.py`
2. Update template selection logic in `get_workout_template()`
3. Add corresponding tests

### Changing Time Windows

Modify the `days` parameter in `calculate_total_tss()` calls:

```python
recent_tss = calculate_total_tss(cleaned_workouts, days=14)  # Change from 14 to desired days
```

## Troubleshooting

### File Not Found Error
- Ensure your TrainingPeaks CSV is saved as `data/workouts.csv`
- Check file permissions and path

### No Valid Workout Data
- Verify your CSV has the required columns (`Title`, `WorkoutDay`)
- Check that the CSV contains actual workout data rows

### Import Errors
- Make sure you're running from the project root directory
- Verify conda environment is activated: `conda activate training_peaks_312`
- Install requirements: `pip install -r requirements.txt`

### Module Not Found Errors
- Ensure fit-tool is installed: `pip install fit-tool`
- Check that all dependencies are installed in the correct environment

## Contributing

1. Fork the repository
2. Create a feature branch
3. Add tests for new functionality
4. Run the test suite
5. Submit a pull request

## License

This project is open source. Feel free to use, modify, and distribute as needed.

## Acknowledgments

- Based on Training Stress Score (TSS) methodology from TrainingPeaks
- Follows periodization principles for optimal training adaptation
- Uses established training zone methodology (7-zone power model)
- Template system based on professional coaching practices