import simpy
import random
import matplotlib.pyplot as plt

# SIMULATION PARAMS
ELEVATOR_1ST_ORIGIN = 1
NUM_PASSENGERS = 10
NUM_FLOORS = 5
ELEVATOR_SPEED = 2  # MINUTES PER FLOOR
TIME_BETWEEN_ARRIVALS = (1, 5)
SEED = 42

# PLOTTING ARRAYS
timeline = [] # (name, arrival, enter, origin, destination)
elevator_floors = []  # (TIME, FLOOR)


# SIMULATION
# PUT CURRENT TIME AND FLOOR TO elevator_floors
def log_floor_change(env, floor):
    elevator_floors.append((env.now, floor))

# MAKE PASSENGER DETAILS, MOVE TO PASSENGER ORIGIN, MOVE TO PASSENGER DESTINATION, PUT ALL DATA TO timeline
def passenger(env, name, elevator, num_floors):
    arrival_time = env.now
    origin = random.randint(1, num_floors)
    destination = random.randint(1, num_floors)

    while destination == origin:
        destination = random.randint(1, num_floors)


    with elevator.request() as req:
        yield req

        # GET THE LAST FLOOR RECORDED (GO TO LAST OF THE ARRAY) 
        last_floor = elevator_floors[-1][1] if elevator_floors else ELEVATOR_1ST_ORIGIN

        # MOVE TO ORIGIN
        if origin != last_floor:
            floor_path = (
                range(last_floor, origin + 1)
                if origin > last_floor
                else range(last_floor, origin - 1, -1)
            )
            for floor in floor_path:
                yield env.timeout(ELEVATOR_SPEED)
                log_floor_change(env, floor)

        # WAIT FOR THE ELEVATOR TO GO TO PASSENGER ORIGIN BEFORE GETTING enter_time
        enter_time = env.now

        # MOVE TO DESTINATION
        floor_path = (
            range(origin, destination + 1)
            if destination > origin
            else range(origin, destination - 1, -1)
        )
        for floor in floor_path:
            yield env.timeout(ELEVATOR_SPEED)
            log_floor_change(env, floor)

        exit_time = env.now

        # PUT ALL DATA IN ARRAY
        timeline.append(
            {
                "name": name,
                "arrival": arrival_time,
                "enter": enter_time,
                "exit": exit_time,
                "origin": origin,
                "dest": destination,
            }
        )

# MAIN LOOP OF PASSENGER SIMULATION (GENERATE PASSENGERS IN RANDOM INTERVALS)
def passenger_generator(env, elevator, num_passengers, num_floors):
    for i in range(num_passengers):
        yield env.timeout(random.uniform(*TIME_BETWEEN_ARRIVALS))
        env.process(passenger(env, f"Passenger {i + 1}", elevator, num_floors))

# MAIN SIMULATION (NNA DIRI ANG STARTING POINT SA ELEVATOR)
def run_simulation():
    random.seed(SEED)
    env = simpy.Environment()
    elevator = simpy.Resource(env, capacity=1)
    log_floor_change(env, ELEVATOR_1ST_ORIGIN)
    env.process(passenger_generator(env, elevator, NUM_PASSENGERS, NUM_FLOORS))
    env.run()
# SIMULATION



# MATPLOTLIB
def plot_timeline(timeline):
    #Plot the wait and ride timeline for each passenger.
    fig, ax = plt.subplots(figsize=(14, 7))

    for i, entry in enumerate(timeline):
        wait_time = entry["enter"] - entry["arrival"]
        ride_time = entry["exit"] - entry["enter"]

        ax.broken_barh(
            [(entry["arrival"], wait_time)],
            (i - 0.3, 0.3),
            facecolors="red",
            label="Wait" if i == 0 else "",
        )
        ax.broken_barh(
            [(entry["enter"], ride_time)],
            (i, 0.3),
            facecolors="green",
            label="Ride" if i == 0 else "",
        )

        ax.text(
            entry["arrival"],
            i - 0.4,
            f"{entry['name']}\nArr: {entry['arrival']:.2f}",
            fontsize=8,
            ha="left",
        )
        ax.text(
            entry["exit"],
            i - 0.4,
            f"Exit: {entry['exit']:.2f}",
            fontsize=8,
            ha="right",
        )
        ax.text(
            entry["enter"] - 0.5,
            i + 0.15,
            f"From: {entry['origin']}",
            fontsize=8,
            color="blue",
            ha="right",
        )
        ax.text(
            entry["exit"] + 0.1,
            i + 0.15,
            f"To: {entry['dest']}",
            fontsize=8,
            color="purple",
            ha="left",
        )

    ax.set_xlabel("Time (minutes)")
    ax.set_yticks(range(len(timeline)))
    ax.set_yticklabels([entry["name"] for entry in timeline])
    ax.set_title("Elevator Simulation Timeline")
    ax.legend()
    plt.grid(True)
    plt.tight_layout()
    plt.show()

def plot_elevator_position():
    #Plot the elevator’s position over time.
    times, floors = zip(*elevator_floors)
    plt.figure(figsize=(10, 4))
    plt.step(times, floors, where="post")
    plt.xlabel("Time (minutes)")
    plt.ylabel("Elevator Floor")
    plt.title("Elevator Floor Over Time")
    plt.yticks(range(1, NUM_FLOORS + 1))
    plt.grid(True)
    plt.show(block=False)
# MATPLOTLIB



# PRINTER
def print_in_console():
    print("=== Elevator Simulation Console Output ===\n")
    for entry in timeline:
        name = entry["name"]
        arrival = entry["arrival"]
        enter = entry["enter"]
        exit_ = entry["exit"]
        origin = entry["origin"]
        dest = entry["dest"]
        wait_time = enter - arrival
        ride_time = exit_ - enter

        print(f"{name} arrives at {arrival:.2f} (from floor {origin} to {dest})")
        print(f"{name} enters elevator at {enter:.2f} after waiting {wait_time:.2f} mins")
        print(f"{name} exits at floor {dest} at {exit_:.2f} (ride took {ride_time:.2f} mins)\n")
# PRINTER

if __name__ == "__main__":
    run_simulation()
    plt.ion()
    plot_timeline(timeline)
    plot_elevator_position()
    print_in_console() 
    input("Press Enter to close plots...")
