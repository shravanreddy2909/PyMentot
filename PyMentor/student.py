def register_student():
    name = input("Enter your name: ").strip()

    while not name:
        print("Name cannot be empty.")
        name = input("Enter your name: ").strip()

    return name