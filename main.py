
from module1 import generate_persona, create_custom_persona
from module3 import UserMemory
from module5 import build_full_persona, generate_answer
from module6 import test_features
from module7 import run_journey, print_journey, funnel_report
from module8 import main_orchestrator, print_report, run_panel
from module9 import run_dashboard
from module10 import create_experiment, list_experiments, build_report, save_report, get_experiment

memory = UserMemory()
user = build_full_persona()


def show_user():
    print("\nCurrent persona:")
    for key, value in user.items():
        print(f"  {key}: {value}")


def ask_question():
    question = input("\nType your question: ").strip()
    if not question:
        return
    answer = generate_answer(question, user)
    print("\nAnswer:", answer)
    memory.add_memory(question, answer)


def menu():
    print("""
===== Synthetic Survey Engine =====
1. Show current persona
2. Make a new RANDOM persona
3. Make my OWN persona
4. Ask a question
5. Rate product features
6. Show memory
7. Search memory
8. Clear memory
9. Analytics dashboard
10. Run and save an experiment
11. List experiments / view report
0. Exit""")


while True:
    menu()
    choice = input("Choose: ").strip()

    if choice == '1':
        show_user()
    elif choice == '2':
        user = build_full_persona()
        show_user()
    elif choice == '3':
        user = build_full_persona(create_custom_persona())
        show_user()
    elif choice == '4':
        ask_question()
    elif choice == '5':
        for item in test_features(user):
            print(f"  {item['feature']}: {item['rating']}/5")
    elif choice == '6':
        for item in memory.show_memory():
            print(f"  Q: {item['question']}\n  A: {item['answer']}\n")
    elif choice == '7':
        word = input("Search word: ")
        for item in memory.search_memory(word):
            print(f"  Q: {item['question']}\n  A: {item['answer']}\n")
    elif choice == '8':
        memory.clear()
        print("Memory cleared.")
    elif choice == '9':
        run_dashboard(100)
    elif choice == '10':
        exp = create_experiment("Online Shopping App", 50)
        print(build_report(exp))
        save_report(exp)
    elif choice == '11':
        list_experiments()
        exp_id = input("Enter experiment ID to view report (or press Enter to skip): ").strip()
        if exp_id.isdigit():
            exp = get_experiment(int(exp_id))
            print(build_report(exp) if exp else "No experiment with that ID.")
    elif choice == '0':
        print("Bye!")
        break
    else:
        print("Please choose a number from the menu.")
