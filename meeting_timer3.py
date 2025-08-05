import datetime
import signal
import sys
import traceback
import threading
import time
import os

def calculate_meeting_cost(duration_minutes, attendees):
    """Calculate total meeting cost based on duration and attendee rates."""
    return sum(rate / 60 * duration_minutes for rate in attendees.values())

def format_currency(amount):
    """Format amount as a currency string."""
    return "${:,.2f}".format(amount)

def signal_handler(sig, frame):
    """Handle Ctrl+C gracefully."""
    print("\nOperation cancelled.")
    input("Press Enter to exit...")
    sys.exit(0)

def get_attendees():
    """Prompt user to input attendees and their hourly rates."""
    attendees = {}
    print("\nEnter meeting attendees and their hourly rates (e.g., 'John:50').")
    print("Press Enter without input when done.")
    
    while True:
        try:
            user_input = input("Enter attendee name and rate (name:rate): ").strip()
            if not user_input:  # Exit loop if input is empty
                break
            name, rate = user_input.split(":")
            name = name.strip()
            rate = float(rate.strip())
            if rate < 0:
                print("Error: Rate must be non-negative. Try again.")
                continue
            if name in attendees:
                print(f"Error: '{name}' already added. Try a different name.")
                continue
            attendees[name] = rate
        except ValueError as e:
            print("Error: Invalid format. Use 'name:rate' (e.g., 'John:50'). Try again.")
        except Exception as e:
            print(f"Unexpected error while entering attendee: {e}")
    
    if not attendees:
        print("Error: No attendees entered. Please try again.")
        return None
    
    return attendees

def display_timer(start_time, attendees, stop_event):
    """Display real-time timer and cost in a separate thread."""
    while not stop_event.is_set():
        current_time = datetime.datetime.now()
        duration_seconds = (current_time - start_time).total_seconds()
        duration_minutes = duration_seconds / 60
        cost = calculate_meeting_cost(duration_minutes, attendees)
        
        # Clear console (works on both Windows and Unix-based systems)
        os.system('cls' if os.name == 'nt' else 'clear')
        
        # Display timer and cost
        print(f"Timer running: {duration_seconds:.1f} seconds ({duration_minutes:.2f} minutes)")
        print(f"Current meeting cost: {format_currency(cost)}")
        print(f"Attendees: {', '.join(f'{name} (${rate}/hr)' for name, rate in attendees.items())}")
        print("\nPress Enter to stop the timer (Ctrl+C to cancel)...")
        
        time.sleep(0.5)  # Update every half second

def run_meeting_timer(attendees):
    """Run the meeting timer and calculate cost with real-time display."""
    # Display estimated cost for a default duration
    default_duration = 60
    estimated_cost = calculate_meeting_cost(default_duration, attendees)
    print(f"\nEstimated cost for a {default_duration}-minute meeting: {format_currency(estimated_cost)}")
    print(f"Attendees: {', '.join(f'{name} (${rate}/hr)' for name, rate in attendees.items())}")

    # Prompt to start the timer
    print("\nPress Enter to start the meeting timer (Ctrl+C to cancel)...")
    try:
        input()
        start_time = datetime.datetime.now()
        print("Timer started at", start_time.strftime("%H:%M:%S"))

        # Create a threading event to signal when to stop the display
        stop_event = threading.Event()
        
        # Start the real-time display in a separate thread
        timer_thread = threading.Thread(target=display_timer, args=(start_time, attendees, stop_event))
        timer_thread.daemon = True  # Ensure thread exits when main program does
        timer_thread.start()

        # Prompt to stop the timer
        input()  # This blocks until Enter is pressed
        stop_event.set()  # Signal the display thread to stop
        timer_thread.join()  # Wait for the display thread to finish

        end_time = datetime.datetime.now()
        print("Timer stopped at", end_time.strftime("%H:%M:%S"))

        # Calculate actual duration
        duration_minutes = (end_time - start_time).total_seconds() / 60

        if duration_minutes <= 0:
            print("Error: Invalid duration (end time is before start time).")
            return

        # Calculate and display final cost
        total_cost = calculate_meeting_cost(duration_minutes, attendees)
        print(f"The meeting lasted {duration_minutes:.2f} minutes.")
        print(f"The total cost of the meeting was {format_currency(total_cost)}.")
        print(f"Attendees: {', '.join(f'{name} (${rate}/hr)' for name, rate in attendees.items())}")

    except KeyboardInterrupt:
        print("\nTimer cancelled.")
        stop_event.set()  # Ensure the display thread stops on Ctrl+C
        timer_thread.join()
    except Exception as e:
        print(f"An error occurred during timer: {e}")
        traceback.print_exc()  # Print detailed error for debugging
        stop_event.set()
        timer_thread.join()

def main():
    # Set up Ctrl+C handler
    signal.signal(signal.SIGINT, signal_handler)

    print("=== Meeting Cost Calculator ===")
    
    while True:
        try:
            # Get attendees
            attendees = get_attendees()
            if attendees is None:
                continue  # Retry if no attendees were entered

            # Run the meeting timer
            run_meeting_timer(attendees)

            # Ask if the user wants to calculate another meeting
            print("\nWould you like to calculate another meeting? (y/n)")
            response = input().strip().lower()
            if response != 'y':
                print("Exiting Meeting Cost Calculator.")
                break

        except Exception as e:
            print(f"Unexpected error in main loop: {e}")
            traceback.print_exc()  # Print detailed error for debugging
            print("Please try again or exit.")

    # Keep console open for user to review output
    input("\nPress Enter to exit...")

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"Fatal error: {e}")
        traceback.print_exc()  # Print detailed error for debugging
        input("Press Enter to exit...")