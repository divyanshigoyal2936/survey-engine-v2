import json
import os


class UserMemory:
    """A notebook that remembers questions and answers."""

    def __init__(self, filename="memory.json"):
        self.filename = filename
        self.memory = []
        self.load()

    def add_memory(self, question, answer):
        self.memory.append({'question': question, 'answer': answer})
        self.save()

    def show_memory(self):
        return self.memory

    def search_memory(self, word):
        results = []
        for item in self.memory:
            if word.lower() in item['question'].lower():
                results.append(item)
        return results

    def save(self):
        with open(self.filename, 'w') as f:
            json.dump(self.memory, f, indent=2)

    def load(self):
        if os.path.exists(self.filename):
            with open(self.filename) as f:
                self.memory = json.load(f)

    def clear(self):
        self.memory = []
        self.save()


if __name__ == "__main__":
    m = UserMemory("test_memory.json")
    m.add_memory('shopping budget', '2000')
    m.add_memory('preferred category', 'electronics')
    print(m.show_memory())
    print(m.search_memory('budget'))
    m.clear()
