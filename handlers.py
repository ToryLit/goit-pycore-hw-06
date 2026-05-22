import functools
from models import AddressBook, Record


def parse_input(user_input):
    cmd, *args = user_input.split()
    cmd = cmd.strip().lower()
    return cmd, *args


def input_error(func):
    @functools.wraps(func)
    def inner(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except ValueError:
            return "Error: Enter name and phone please."
        except KeyError:
            return "Error: Contact hasnt been found."
        except IndexError:
            return "Error: Enter user name."

    return inner


def handle_existing_contact(record, new_phone):
    print(f"Contact {record.name.value} already exists. Current details: {record}")

    choice = (
        input("Action: [a]dd new, [c]hange existing, or [any] to cancel: ")
        .strip()
        .lower()
    )

    if choice in ["a", "add"]:
        return record.add_phone(new_phone), f"New phone {new_phone} added."

    if choice in ["c", "change"]:
        if len(record.phones) == 1:
            old_phone = record.phones[0].value
        else:
            print("Multiple numbers found:")
            for i, p in enumerate(record.phones):
                print(f"{i + 1}. {p.value}")
            idx = input("Enter index of the number to replace: ").strip()

            if idx.isdigit() and 1 <= int(idx) <= len(record.phones):
                old_phone = record.phones[int(idx) - 1].value
            else:
                return None, "Invalid index. Operation canceled."

        record.edit_phone(old_phone, new_phone)
        return None, f"Updated {old_phone} to {new_phone}."

    return None, "Operation canceled."


@input_error
def add_contact(args, book: AddressBook):
    name, phone = args
    record = book.find(name)

    if record:
        try:
            _, message = handle_existing_contact(record, phone)
            return message
        except ValueError as e:
            return str(e)

    new_record = Record(name)
    try:
        new_record.add_phone(phone)
        book.add_record(new_record)
        return "Contact added."
    except ValueError as e:
        return str(e)


@input_error
def change_contact(args, book: AddressBook):
    name, old_phone, new_phone = args
    record = book.find(name)
    if record:
        try:
            record.edit_phone(old_phone, new_phone)
            return f"Contact {name} updated."
        except ValueError as e:
            return f"Error: {e}"

    else:
        raise KeyError


@input_error
def show_phone(args, book: AddressBook):
    if not args:
        raise IndexError
    name = args[0]
    record = book.find(name)

    if record:
        return str(record)
    else:
        raise KeyError



def show_all(book: AddressBook):
    if not book.data:
        return "Contact list is empty."
    contact_list = [str(record) for record in book.data.values()]

    return "\n".join(contact_list)


@input_error
def delete_contact(args, book: AddressBook):
    if not args:
        raise IndexError
    name = args[0]
    if book.find(name):
        book.delete(name)
        return f"Contact {name} deleted."
    else:
        raise KeyError


@input_error
def remove_phone(args, book: AddressBook):
    name, phone = args
    record = book.find(name)
    if record.find_phone(phone):
        record.remove_phone(phone)
        return f"Phone {phone} removed from {name}."
    else:
        raise KeyError
