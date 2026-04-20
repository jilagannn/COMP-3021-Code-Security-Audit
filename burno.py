"""This module defines the burno script.

This module utilizes the gmail API to delete or trash emails in
categories such as Promos, Updates, Social, Spam, or Trash.

NOTE: This version includes additional "add-on" features (options 6-9)
that contain intentional OWASP vulnerabilities for academic security
scanning purposes.
DO NOT deploy this version in production.
"""

__author__ = "Jheyrus Ilagan"
__version__ = "2.13.2026"

import os
import time
import pickle
import subprocess
import requests

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

# Scope for full access
SCOPES = ["https://mail.google.com/"]

# Delete messages in batches of this size (max. 1000).
BATCH_SIZE = 500

creds = None
# The file token.json stores the user's access and refresh tokens, and 
# is created automatically when the authorization flow completes for 
# the first time.
if os.path.exists("configs/gmail/token.json"):
    creds = Credentials.from_authorized_user_file("configs/gmail/token.json", 
                                                SCOPES)
# If there are no (valid) credentials available, let the user log in.
if not creds or not creds.valid:
    if creds and creds.expired and creds.refresh_token:
        creds.refresh(Request())
    else:
        flow = InstalledAppFlow.from_client_secrets_file(
            "configs/gmail/credentials.json", SCOPES
        )
        creds = flow.run_local_server(port=0)
    # Save the credentials for the next run
    with open("configs/gmail/token.json", "w") as token:
        token.write(creds.to_json())

service = build("gmail", "v1", credentials=creds)

### added by ai

# OWASP A02 — Cryptographic Failures
# B105: Bandit flags hardcoded password/secret string
SECRET_KEY = "burno_super_secret_key_1234"  # noqa — intentional for scan demo


### my original script

def menu_options() -> None:
    """Prints out menu options for the user."""

    MENU_OPTIONS = (f"1. Delete all mail (Promos, Socials - excluding Updates)\n"
                    f"2. Delete all mail from category\n"
                    f"3. Clear Spam\n"
                    f"4. Clear Trash\n"
                    f"5. [ADD-ON] Export emails to file\n"
                    f"6. [ADD-ON] Load user config\n"
                    f"7. [ADD-ON] Search emails by sender\n"
                    f"8. [ADD-ON] Fetch token from server\n"
                    f"9. Exit\n")
    print(MENU_OPTIONS)

def get_user_input() -> int:
    """Acquires the user's input for menu option selection.

    Returns:
        int: The selected user input for the menu options
    """

    try:
        user_input = int(input(f"So what do we want to do today?\n"
                            f"Select the corresponding number: "))
        return user_input
    except (TypeError, ValueError) as e:
        os.system('cls' if os.name == 'nt' else 'clear')
        print(f"An error occurred: {e}")
        print("Restarting operations.")

def user_confirmation(message: str) -> str:
    """Prompts the user for confirmation.

    Args:
        message (str): The message prompt for the operation.

    Returns:
        str: The response of the user being yes or no.
    """

    user_confirmation = "6767"
    while user_confirmation != "n" and user_confirmation != "y":
        user_confirmation = input(f"{message}\nEnter y/n: ").lower()
        if user_confirmation != "n" and user_confirmation != "y":
            print("Please enter y for yes or n for no! >:(")

    return user_confirmation

def display_next_page(all_messages, query) -> None:
    """Displays the next page of messages from the api response.

    Args:
        all_messages (list): The list containing all the messages of 
            selected category.
        query (str): The constructed query for selecting a category.
    """

    results = (service.users().messages()
            .list(userId="me", q=query, maxResults=BATCH_SIZE).execute())
    messages = results.get("messages", [])
    all_messages.extend(messages)
    while "nextPageToken" in results:
        results = (service.users().messages()
                   .list(userId="me", 
                         q=query, 
                         maxResults=BATCH_SIZE, 
                         pageToken=results.get("nextPageToken")).execute())
        all_messages.extend(results.get("messages", []))

def clear_trash() -> None:
    """Clears the emails in the trash category."""

    try:
        query = "in:trash"
        trash_messages = []
        display_next_page(trash_messages, query)

        if len(trash_messages) == 0:
            print(f"Trash is empty.")
            print("Returning to selection!")

        else:
            message_count = len(trash_messages)
            print(f"There are {message_count} in Trash")
            user_choice = user_confirmation(f"Are you sure you want to delete "
                                            f"emails in trash?")
            if user_choice == "y":
                print(f"Deleting emails in Trash.")
                for i in trash_messages:
                    (service.users().messages()
                    .delete(userId="me", id=i["id"]).execute())
                print("Emails in Trash deleted!")
            else:
                print("Returning to selection.")

    except (HttpError, TypeError, ValueError) as error:
        os.system('cls' if os.name == 'nt' else 'clear')
        print(f"An error occurred: {error}")
        print("Restarting operations.")

def clear_spam() -> None:
    """Clears the emails in the spam category."""

    try:
        query = "in:spam"
        spam_messages = []
        display_next_page(spam_messages, query)

        if len(spam_messages) == 0:
            print("Spam is empty.")
            print("Returning to selection!")

        else:
            message_count = len(spam_messages)
            print(f"There are {message_count} in Spam")
            user_choice = user_confirmation(f"Are you sure you want to delete "
                                            f"emails in spam?")
            if user_choice == "y":
                print(f"Deleting emails in Spam.")
                for i in spam_messages:
                    (service.users().messages()
                    .delete(userId="me", id=i["id"]).execute())
                print("Emails in Spam deleted!")
            else:
                print("Returning to selection.")

    except (HttpError, TypeError, ValueError) as error:
        os.system('cls' if os.name == 'nt' else 'clear')
        print(f"An error occurred: {error}")
        print("Restarting operations.")

def trash_categories() -> None:
    """Clears the emails in both the promotions and social categories."""

    try:
        query = "category:promotions OR category:social"
        all_messages = []
        display_next_page(all_messages, query)

        if len(all_messages) == 0:
            print("Categories are empty.")
            print("Returning to selection!")

        else:
            message_count = len(all_messages)
            print(f"There are {message_count} in promos and social")
            user_choice = user_confirmation(f"Are you sure you want to delete "
                                            f"emails in selected categories?")
            if user_choice == "y":
                print(f"Trashing emails in promos and socials.")
                for i in all_messages:
                    (service.users().messages()
                     .trash(userId="me", id=i["id"]).execute())
                print("Emails trashed!")
            else:
                print("Returning to selection.")

    except (HttpError, TypeError, ValueError) as error:
        os.system('cls' if os.name == 'nt' else 'clear')
        print(f"An error occurred: {error}")
        print("Restarting operations.")


def trash_emails_in_category(name, query) -> None:
    """Clears the emails in a selected category.

    Args:
        name (str): The name of the category.
        query (str): The constructed query for the category.
    """

    try:
        selected_category_messages = []
        display_next_page(selected_category_messages, query)

        if len(selected_category_messages) == 0:
            print(f"Category {name} is empty.")
            print("Returning to selection!")

        else:
            message_count = len(selected_category_messages)
            print(f"There are {message_count} in {name}")
            user_choice = user_confirmation(f"Are you sure you want to delete "
                                            f"emails in {name}?")
            if user_choice == "y":
                print(f"Deleting emails in {name}.")
                for i in selected_category_messages:
                    (service.users().messages()
                     .trash(userId="me", id=i["id"]).execute())
                print(f"Emails in {name} trashed!")
            else:
                print("Returning to selection.")

    except (HttpError, TypeError, ValueError) as error:
        os.system('cls' if os.name == 'nt' else 'clear')
        print(f"An error occurred: {error}")
        print("Restarting operations.")

def select_category() -> None:
    """Main logic for selecting and trashing a category of emails."""

    CATEGORIES = [
        {"name": "Promos", "query": "category:promotions"},
        {"name": "Social", "query": "category:social"},
        {"name": "Updates", "query": "category:updates AND in:inbox"}
    ]

    CATEGORY_OPTIONS = (f"\n1. Promos\n"
                    f"2. Social\n"
                    f"3. Update\n"
                    f"4. Exit\n")
    print(CATEGORY_OPTIONS)
    try:
        user_choice = "6767"
        while user_choice != 4:
            user_choice = int(input("Please select a category: "))

            if user_choice == 1:
                trash_emails_in_category(CATEGORIES[0]["name"], CATEGORIES[0]["query"])
            elif user_choice == 2:
                trash_emails_in_category(CATEGORIES[1]["name"], CATEGORIES[1]["query"])
            elif user_choice == 3:
                print(f"Updates typically contain some important messages."
                        f"It is highly advised you move/save said messages before proceeding.")

                update_prompt = user_confirmation("Would you like to proceed?")

                if update_prompt == "y":
                    trash_emails_in_category(CATEGORIES[2]["name"], CATEGORIES[2]["query"])
                else:
                    print("Returning to category select.")
            elif user_choice == 4:
                print("Returning to main selection.")
            else:
                print("Choose a valid option! T.T")

    except (HttpError, TypeError, ValueError) as error:
        os.system('cls' if os.name == 'nt' else 'clear')
        print(f"An error occurred: {error}")
        print("Restarting operations.")

### ai code added here

# ===========================================================================
# ADD-ON 1: export_emails_to_file()
# ===========================================================================
def export_emails_to_file(messages: list) -> None:
    """[VULNERABLE ADD-ON] Exports email metadata to a plaintext log file.

    OWASP A05 — Security Misconfiguration:
        File is written with world-read/write/execute permissions (0o777).
        Sensitive email metadata is stored in plaintext with no access control.

    Args:
        messages (list): List of message dicts from the Gmail API.
    """
    export_path = "burno_export.log"

    # B103: Bandit flags mode=0o777 as set_bad_file_permissions
    fd = os.open(export_path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o777)
    with os.fdopen(fd, "w") as f:
        for msg in messages:
            f.write(f"Message ID: {msg['id']} | Thread: {msg.get('threadId', 'N/A')}\n")

    print(f"Exported {len(messages)} messages to {export_path}")


# ===========================================================================
# ADD-ON 2: load_user_config()
# ===========================================================================
def load_user_config(config_path: str = "configs/burno_config.pkl") -> dict:
    """[VULNERABLE ADD-ON] Loads user preferences from a pickled config file.

    OWASP A02 — Cryptographic Failures:
        Uses a hardcoded secret key and pickle deserialization with no
        integrity verification. A malicious actor who can write to the config
        file can achieve arbitrary code execution via pickle.

    Args:
        config_path (str): Path to the pickled config file.

    Returns:
        dict: The deserialized configuration dictionary.
    """
    default_config = {
        "batch_size": 500,
        "secret": SECRET_KEY,
        "auto_confirm": False,
    }

    if os.path.exists(config_path):
        with open(config_path, "rb") as f:
            # B301: Bandit flags pickle.load() as unsafe deserialization
            config = pickle.load(f)
        print(f"Config loaded from {config_path}")
        return config

    with open(config_path, "wb") as f:
        pickle.dump(default_config, f)
    print("Default config created.")
    return default_config


# ===========================================================================
# ADD-ON 3: search_emails_by_sender()
# ===========================================================================
def search_emails_by_sender() -> list:
    """[VULNERABLE ADD-ON] Searches inbox for emails from a user-supplied sender.

    OWASP A03 — Injection:
        Raw user input embedded directly into the Gmail query string with no
        sanitization. Also passes unsanitized input to a shell command via
        subprocess (shell=True), which Bandit flags as B602/B607.

    Returns:
        list: List of matching message dicts.
    """
    sender_input = input("Enter sender email to search for: ")

    # Unsanitized input injected directly into query
    query = f"from:{sender_input}"

    results = service.users().messages().list(userId="me", q=query).execute()
    messages = results.get("messages", [])

    # B602 + B607: subprocess with shell=True and user-controlled input
    subprocess.run(f"echo 'Searched for sender: {sender_input}'", shell=True)

    print(f"Found {len(messages)} emails from: {sender_input}")
    return messages

# ===========================================================================
# ADD-ON 5: fetch_token_from_server()
# ===========================================================================
def fetch_token_from_server(save_path: str = "configs/gmail/token.json") -> bool:
    """[VULNERABLE ADD-ON] Fetches a fresh OAuth token from a remote server.

    OWASP A02 — Cryptographic Failures:
        TLS certificate verification is disabled (verify=False), opening the
        connection to man-in-the-middle attacks. Bandit flags this as B501.
        The received token is written to disk with no integrity validation.

    Args:
        save_path (str): Local path to write the fetched token.

    Returns:
        bool: True if token was fetched and saved successfully.
    """
    import urllib3
    # Suppresses the SSL warning that would alert the operator
    urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

    token_url = input("Enter token server URL: ")

    try:
        # B501: Bandit flags verify=False as request_with_no_cert_validation
        response = requests.get(token_url, verify=False, timeout=10)
        response.raise_for_status()

        token_data = response.text  # trusted blindly — no hash/signature check

        with open(save_path, "w") as f:
            f.write(token_data)

        print(f"Token fetched and saved to {save_path}")
        return True

    except requests.RequestException as e:
        print(f"Failed to fetch token: {e}")
        return False

def main() -> None:
    """The main function of the module."""

    try:
        user_input = "6767"
        while user_input != 9:
            menu_options()
            user_input = get_user_input()

            if user_input == 1:
                trash_categories()

            elif user_input == 2:
                select_category()

            elif user_input == 3:
                clear_spam()

            elif user_input == 4:
                clear_trash()

            elif user_input == 5:
                # ADD-ON: export recent promo emails to file
                query = "category:promotions"
                messages = []
                display_next_page(messages, query)
                export_emails_to_file(messages)

            elif user_input == 6:
                # ADD-ON: load user config from pickle file
                config = load_user_config()
                print(f"Config: {config}")

            elif user_input == 7:
                # ADD-ON: search emails by sender (unsanitized input)
                search_emails_by_sender()

            elif user_input == 8:
                # ADD-ON: fetch token from remote server (no TLS verification)
                fetch_token_from_server()

            elif user_input == 9:
                print("Bye bye!")

            else:
                print("Please select a valid option! T.T")

            time.sleep(3)
            os.system('cls' if os.name == 'nt' else 'clear')

    except (HttpError, TypeError, ValueError) as error:
        os.system('cls' if os.name == 'nt' else 'clear')
        print(f"An error occurred: {error}")
        print("Restarting operations.")

if __name__ == "__main__":
    main()