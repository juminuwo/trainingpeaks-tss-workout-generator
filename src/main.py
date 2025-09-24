import os
import sys
from datetime import datetime, timedelta
from parser import parse_workouts
from workout_generator import clean_workouts, calculate_total_tss, suggest_workout
from fit_generator import create_fit_workout_file
from zwo_generator import create_zwo_workout_file, get_zwo_preview
from enhanced_workout_generator import (
    create_enhanced_workout_steps,
    get_enhanced_workout_summary,
    get_workout_template_info,
    generate_alternative_suggestions
)

if __name__ == "__main__":
    # Get the directory of the current script
    script_dir = os.path.dirname(os.path.abspath(__file__))
    # Go up one level to the project root
    project_root = os.path.dirname(script_dir)
    # Construct the path to the CSV file
    file_path = os.path.join(project_root, "data", "workouts.csv")
    
    try:
        # Check if file exists
        if not os.path.exists(file_path):
            raise FileNotFoundError

        # Check if file is less than 24 hours old
        file_modified_time = datetime.fromtimestamp(os.path.getmtime(file_path))
        current_time = datetime.now()
        time_difference = current_time - file_modified_time

        if time_difference > timedelta(hours=24):
            print(f"❌ Workout data file is more than 24 hours old (created: {file_modified_time.strftime('%Y-%m-%d %H:%M')})")
            print("📅 Please export fresh workout data from TrainingPeaks")
            print("🔗 Export your workouts from: https://app.trainingpeaks.com/#calendar")
            print("💡 Save the export as 'data/workouts.csv' and run this tool again")
            sys.exit(1)

        workouts = parse_workouts(file_path)
        cleaned_workouts = clean_workouts(workouts)
    except FileNotFoundError:
        print(f"❌ Error: Could not find workout data file at: {file_path}")
        print("📁 Please ensure your TrainingPeaks CSV export is saved as 'data/workouts.csv'")
        print("🔗 Export your workouts from: https://app.trainingpeaks.com/#calendar")
        sys.exit(1)
    except (ValueError, PermissionError) as e:
        print(f"❌ Error loading workout data: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"❌ Unexpected error loading workout data: {e}")
        sys.exit(1)

    # Calculate recent training load
    recent_tss = calculate_total_tss(cleaned_workouts, days=14)

    print("=" * 60)
    print("TrainingPeaks Workout Suggestion Tool")
    print("=" * 60)
    print(f"📊 Recent 14-day Training Stress Score: {recent_tss:.1f}")
    print(f"📈 Total workouts processed: {len(cleaned_workouts)}")

    # Display recent workouts summary
    print("\n📅 Recent workouts:")
    recent_workouts = cleaned_workouts[-3:] if len(cleaned_workouts) >= 3 else cleaned_workouts
    for i, workout in enumerate(recent_workouts):
        date = workout.get('WorkoutDay', 'Unknown')
        if hasattr(date, 'strftime'):
            date = date.strftime('%Y-%m-%d')
        title = workout.get('Title', 'Untitled')
        tss = workout.get('TSS', 0) or 0
        print(f"  {i+1}. {date} - {title[:40]}{'...' if len(title) > 40 else ''} (TSS: {tss})")

    print("\n" + "=" * 60)

    # Get user input for workout suggestion
    try:
        print("Let's suggest your next workout!")

        # Get available time
        while True:
            try:
                time_input = input("\n⏰ How much time do you have available? (minutes): ")
                available_minutes = int(time_input)
                if available_minutes <= 0:
                    print("Please enter a positive number of minutes.")
                    continue
                break
            except ValueError:
                print("Please enter a valid number.")

        # Get activity preference
        while True:
            activity_input = input("🚴 What activity do you want to do? (cycling/running/swimming): ").lower().strip()
            if activity_input in ['cycling', 'running', 'swimming']:
                break
            elif activity_input in ['bike', 'cycle', 'c']:
                activity_input = 'cycling'
                break
            elif activity_input in ['run', 'r']:
                activity_input = 'running'
                break
            elif activity_input in ['swim', 's']:
                activity_input = 'swimming'
                break
            else:
                print("Please enter 'cycling', 'running', or 'swimming'.")

        # Generate workout suggestion
        suggestion = suggest_workout(
            recent_tss=recent_tss,
            available_minutes=available_minutes,
            activity_type=activity_input,
            recent_workouts=cleaned_workouts
        )

        # Display suggestion
        print("\n" + "=" * 60)
        print("💡 SUGGESTED WORKOUT")
        print("=" * 60)
        print(f"🏋️  {suggestion['name']}")
        print(f"⏱️  Duration: {suggestion['duration_minutes']} minutes")
        print(f"💪 Intensity: {suggestion['intensity']}")
        print(f"🎯 Target TSS: {suggestion['target_tss']}")
        print(f"📝 Description: {suggestion['description']}")

        # Show training context
        context = suggestion['training_context']
        print(f"\n📊 Training Context:")
        print(f"   • Recent 14-day TSS: {context['recent_14d_tss']:.1f}")
        print(f"   • Training phase: {context['training_phase'].title()}")
        if context['needs_recovery']:
            print(f"   • Recovery needed: Yes (last workout was high intensity)")
        else:
            print(f"   • Recovery needed: No")

        print("\n" + "=" * 60)

        # Show template information
        template_info = get_workout_template_info(suggestion)
        print(f"\n📚 Template: {template_info['template_name']}")
        print(f"🎯 Category: {template_info['category'].title()}")
        print(f"📈 Phase: {template_info['phase'].title()}")
        print(f"🏷️ Tags: {', '.join(template_info['tags'])}")

        # Show structured workout details
        print("\n📋 ENHANCED WORKOUT STRUCTURE:")
        print("=" * 60)

        # Get enhanced workout steps using professional templates
        enhanced_steps = create_enhanced_workout_steps(suggestion)

        # Display enhanced workout structure
        enhanced_summary = get_enhanced_workout_summary(enhanced_steps)
        print(enhanced_summary)

        print("\n" + "=" * 60)

        # Ask if user wants to see alternative suggestions
        current_suggestion = suggestion
        while True:
            alt_choice = input("Would you like to see alternative workout suggestions? (y/n): ").lower().strip()

            if alt_choice in ['y', 'yes']:
                try:
                    print("\n🔄 Generating alternative workout suggestions...")
                    alternatives = generate_alternative_suggestions(
                        recent_tss=recent_tss,
                        available_minutes=available_minutes,
                        activity_type=activity_input,
                        recent_workouts=cleaned_workouts
                    )

                    if alternatives:
                        print("\n" + "=" * 60)
                        print("🔄 ALTERNATIVE WORKOUT SUGGESTIONS")
                        print("=" * 60)

                        for i, alt in enumerate(alternatives, 1):
                            print(f"\n{i}. {alt['name']}")
                            print(f"   ⏱️  Duration: {alt['duration_minutes']} minutes")
                            print(f"   💪 Intensity: {alt['intensity']}")
                            print(f"   🎯 Target TSS: {alt['target_tss']}")
                            print(f"   📝 {alt['description']}")

                        print("\n" + "=" * 60)

                        # Ask user to select from alternatives or keep original
                        while True:
                            try:
                                selection = input(f"\nSelect a workout (1-{len(alternatives)}) or 'o' for original: ").lower().strip()

                                if selection == 'o' or selection == 'original':
                                    print("✅ Keeping original suggestion.")
                                    break
                                elif selection.isdigit():
                                    choice_num = int(selection)
                                    if 1 <= choice_num <= len(alternatives):
                                        current_suggestion = alternatives[choice_num - 1]
                                        print(f"✅ Selected alternative: {current_suggestion['name']}")

                                        # Show detailed info for selected alternative
                                        print(f"\n🏋️  {current_suggestion['name']}")
                                        print(f"⏱️  Duration: {current_suggestion['duration_minutes']} minutes")
                                        print(f"💪 Intensity: {current_suggestion['intensity']}")
                                        print(f"🎯 Target TSS: {current_suggestion['target_tss']}")
                                        print(f"📝 Description: {current_suggestion['description']}")

                                        # Show enhanced structure for selected alternative
                                        alt_steps = create_enhanced_workout_steps(current_suggestion)
                                        alt_summary = get_enhanced_workout_summary(alt_steps)
                                        print(f"\n📋 WORKOUT STRUCTURE:")
                                        print("=" * 40)
                                        print(alt_summary)

                                        break
                                    else:
                                        print(f"Please enter a number between 1 and {len(alternatives)} or 'o' for original.")
                                else:
                                    print(f"Please enter a number between 1 and {len(alternatives)} or 'o' for original.")
                            except ValueError:
                                print(f"Please enter a number between 1 and {len(alternatives)} or 'o' for original.")

                        break
                    else:
                        print("No alternative suggestions available.")
                        break

                except Exception as e:
                    print(f"❌ Error generating alternatives: {e}")
                    break

            elif alt_choice in ['n', 'no']:
                break
            else:
                print("Please enter 'y' for yes or 'n' for no.")

        print("\n" + "=" * 60)

        # Ask if user wants to export workout files
        print("📱 Workout File Export:")
        while True:
            export_choice = input("Export workout file? (f)it / (z)wo / (n)o: ").lower().strip()

            if export_choice in ['f', 'fit']:
                try:
                    print("\n🔧 Generating FIT file...")
                    fit_filename = create_fit_workout_file(current_suggestion)
                    print(f"✅ FIT file created successfully!")
                    print(f"📁 File saved as: {fit_filename}")
                    print(f"📂 Full path: {os.path.abspath(fit_filename)}")
                    print(f"\n💡 Compatible with:")
                    print(f"   • Garmin Connect")
                    print(f"   • Zwift (for structured workouts)")
                    print(f"   • TrainerRoad")
                    print(f"   • Any FIT-compatible device")
                except Exception as e:
                    print(f"❌ Error generating FIT file: {e}")
                    import traceback
                    traceback.print_exc()
                break

            elif export_choice in ['z', 'zwo']:
                try:
                    print("\n🔧 Generating ZWO file...")

                    # Show ZWO preview
                    print("\n📋 ZWO Structure Preview:")
                    print("=" * 40)
                    zwo_preview = get_zwo_preview(current_suggestion)
                    print(zwo_preview)
                    print("=" * 40)

                    # Create ZWO file
                    zwo_filename = create_zwo_workout_file(current_suggestion)
                    print(f"\n✅ ZWO file created successfully!")
                    print(f"📁 File saved as: {zwo_filename}")
                    print(f"📂 Full path: {os.path.abspath(zwo_filename)}")
                    print(f"\n💡 Compatible with:")
                    print(f"   • TrainingPeaks (planned workouts)")
                    print(f"   • Zwift (custom workouts)")
                    print(f"   • TrainerRoad")
                    print(f"   • Intervals.icu")
                    print(f"   • Most training platforms")
                except Exception as e:
                    print(f"❌ Error generating ZWO file: {e}")
                    import traceback
                    traceback.print_exc()
                break

            elif export_choice in ['n', 'no']:
                break
            else:
                print("Please enter 'f' for FIT, 'z' for ZWO, or 'n' for no export.")

        print("\n" + "=" * 60)
        print("Have a great workout! 🎉")

    except KeyboardInterrupt:
        print("\n\nGoodbye! 👋")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ An error occurred: {e}")
        sys.exit(1)
