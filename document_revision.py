import re


class Node:
    def __init__(self, pid, text):
        self.pid = pid
        self.text = text
        self.next = None


class Document:

    def __init__(self):
        self.head = None
        self.undo_stack = []
        self.redo_stack = []
        self.history = {}
        self.operation_history = []

    # Save current document
    def save(self):
        data = []
        temp = self.head

        while temp:
            data.append((temp.pid, temp.text))
            temp = temp.next

        return data

    # Load previous document
    def load(self, data):
        self.head = None

        for pid, text in data:
            new = Node(pid, text)

            if self.head is None:
                self.head = new
            else:
                temp = self.head

                while temp.next:
                    temp = temp.next

                temp.next = new

    # Find paragraph
    def find(self, pid):
        temp = self.head

        while temp:
            if temp.pid == pid:
                return temp
            temp = temp.next

        return None

    # Record changes
    def record(self, before, operation):
        after = self.save()

        if before == after:
            return

        old = dict(before)
        new = dict(after)

        for pid in new:
            if pid not in old or old[pid] != new[pid]:
                if pid not in self.history:
                    self.history[pid] = []

                if (not self.history[pid] or
                        self.history[pid][-1] != new[pid]):
                    self.history[pid].append(new[pid])

        self.undo_stack.append((before, after))
        self.redo_stack.clear()

        self.operation_history.append(operation)

    # 1. Insert paragraph
    def insert(self, pid, text):
        if self.find(pid):
            print("ID already exists")
            return

        before = self.save()

        new = Node(pid, text)

        if self.head is None:
            self.head = new
        else:
            temp = self.head

            while temp.next:
                temp = temp.next

            temp.next = new

        self.record(before, "Insert " + pid)
        print("Paragraph inserted")

    # 2. Delete paragraph
    def delete(self, pid):
        before = self.save()

        temp = self.head
        prev = None

        while temp:
            if temp.pid == pid:

                if prev is None:
                    self.head = temp.next
                else:
                    prev.next = temp.next

                self.record(before, "Delete " + pid)
                print("Paragraph deleted")
                return

            prev = temp
            temp = temp.next

        print("Paragraph not found")

    # 3. Replace paragraph
    def replace(self, pid, text):
        temp = self.find(pid)

        if temp is None:
            print("Paragraph not found")
            return

        before = self.save()

        temp.text = text

        self.record(before, "Replace " + pid)
        print("Paragraph replaced")

    # 4. Insert word
    def insert_word(self, pid, word, pos):
        temp = self.find(pid)

        if temp is None:
            print("Paragraph not found")
            return

        words = temp.text.split()

        if pos < 1 or pos > len(words) + 1:
            print("Invalid position")
            return

        before = self.save()

        words.insert(pos - 1, word)
        temp.text = " ".join(words)

        self.record(before, "Insert word in " + pid)
        print("Word inserted")

    # 5. Delete word
    def delete_word(self, pid, pos):
        temp = self.find(pid)

        if temp is None:
            print("Paragraph not found")
            return

        words = temp.text.split()

        if pos < 1 or pos > len(words):
            print("Invalid position")
            return

        before = self.save()

        words.pop(pos - 1)
        temp.text = " ".join(words)

        self.record(before, "Delete word in " + pid)
        print("Word deleted")

    # 6. Replace word
    def replace_word(self, pid, pos, word):
        temp = self.find(pid)

        if temp is None:
            print("Paragraph not found")
            return

        words = temp.text.split()

        if pos < 1 or pos > len(words):
            print("Invalid position")
            return

        before = self.save()

        words[pos - 1] = word
        temp.text = " ".join(words)

        self.record(before, "Replace word in " + pid)
        print("Word replaced")

    # 7. Undo
    def undo(self):
        if not self.undo_stack:
            print("Nothing to undo")
            return

        before, after = self.undo_stack.pop()

        self.redo_stack.append((before, after))
        self.load(before)

        print("Undo successful")

    # 8. Redo
    def redo(self):
        if not self.redo_stack:
            print("Nothing to redo")
            return

        before, after = self.redo_stack.pop()

        self.undo_stack.append((before, after))
        self.load(after)

        print("Redo successful")

    # 9. Display document
    def display(self):
        temp = self.head

        if temp is None:
            print("Document is empty")
            return

        while temp:
            print(temp.pid, ":", temp.text)
            temp = temp.next

    # 10. Word frequency
    def word_frequency(self):
        count = {}

        temp = self.head

        while temp:
            words = re.findall(r"\b\w+\b", temp.text.lower())

            for word in words:
                count[word] = count.get(word, 0) + 1

            temp = temp.next

        print("Word Frequency:")

        for word in count:
            print(word, ":", count[word])

    # 11. Find duplicate paragraph
    def find_duplicates(self):
        seen = []
        count = 0
        temp = self.head

        while temp is not None:
            current_text = " ".join(temp.text.lower().split())

            if current_text in seen:
                print("Duplicate paragraph found:", temp.pid)
                count = count + 1
            else:
                seen.append(current_text)

            temp = temp.next

        print("Total duplicate paragraphs:", count)

    # 12. Document revision history
    def show_history(self):
        print("Document Revision History:")

        for i, item in enumerate(self.operation_history, 1):
            print(i, item)

    # 13. Paragraph revision history
    def paragraph_history(self, pid):
        if pid not in self.history:
            print("No history found")
            return

        for i, text in enumerate(self.history[pid], 1):
            print("Version", i, ":", text)

    # 14. Selective restoration
    def restore(self, pid, version):
        temp = self.find(pid)

        if temp is None:
            print("Paragraph not found")
            return

        if pid not in self.history:
            print("No history found")
            return

        versions = self.history[pid]

        if version < 1 or version > len(versions):
            print("Invalid version")
            return

        before = self.save()

        temp.text = versions[version - 1]

        self.record(before, "Restore " + pid)

        print("Paragraph restored")


# MAIN PROGRAM

d = Document()

while True:

    print("\n===== DOCUMENT REVISION SYSTEM =====")
    print("1. Insert Paragraph")
    print("2. Delete Paragraph")
    print("3. Replace Paragraph")
    print("4. Insert Word")
    print("5. Delete Word")
    print("6. Replace Word")
    print("7. Undo")
    print("8. Redo")
    print("9. Display Document")
    print("10. Word Frequency")
    print("11. Find Duplicate Paragraphs")
    print("12. Document Revision History")
    print("13. Paragraph Revision History")
    print("14. Restore Previous Version")
    print("0. Exit")

    choice = input("Enter your choice: ")

    if choice == '1':
        pid = input("Enter paragraph ID: ")
        text = input("Enter paragraph: ")
        d.insert(pid, text)

    elif choice == '2':
        pid = input("Enter paragraph ID: ")
        d.delete(pid)

    elif choice == '3':
        pid = input("Enter paragraph ID: ")
        text = input("Enter new paragraph: ")
        d.replace(pid, text)

    elif choice == '4':
        pid = input("Enter paragraph ID: ")
        word = input("Enter word: ")
        pos = int(input("Enter position: "))
        d.insert_word(pid, word, pos)

    elif choice == '5':
        pid = input("Enter paragraph ID: ")
        pos = int(input("Enter position: "))
        d.delete_word(pid, pos)

    elif choice == '6':
        pid = input("Enter paragraph ID: ")
        pos = int(input("Enter position: "))
        word = input("Enter new word: ")
        d.replace_word(pid, pos, word)

    elif choice == '7':
        d.undo()

    elif choice == '8':
        d.redo()

    elif choice == '9':
        d.display()

    elif choice == '10':
        d.word_frequency()

    elif choice == '11':
        d.find_duplicates()

    elif choice == '12':
        d.show_history()

    elif choice == '13':
        pid = input("Enter paragraph ID: ")
        d.paragraph_history(pid)

    elif choice == '14':
        pid = input("Enter paragraph ID: ")
        d.paragraph_history(pid)
        version = int(input("Enter version number: "))
        d.restore(pid, version)

    elif choice == '0':
        print("Program ended")
        break

    else:
        print("Invalid choice")