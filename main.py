import socket
import threading
import kivy 
from kivy.app import App
from kivy.uix.widget import Widget
from kivy.lang import Builder
from kivy.clock import Clock
from kivy.properties import StringProperty, ListProperty
from kivy.uix.button import Button
from kivy.uix.popup import Popup
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.metrics import dp

# Load the Kivy file
Builder.load_file('chat.kv')

class MyLayout(Widget):
    username = StringProperty("")
    connected_users = ListProperty([])  # List to store connected users
    message_history = {}  # Dictionary to store messages for each user
    unread_messages = {}  # Dictionary to store unread message counts for each user
    error_popup = None  # Error popup
    user_list_popup = None  # User list popup
    selected_user = StringProperty("All Users")

    def __init__(self, **kwargs):
        super(MyLayout, self).__init__(**kwargs)
        self.client_socket = None
        self.start_client()

    def start_client(self):
        """Start the client and connect to the server."""
        try:
            self.client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.client_socket.connect(("j6ckdtb.localto.net", 7349))  # Replace with actual server address
            threading.Thread(target=self.receive_messages, daemon=True).start()
        except socket.error as e:
            print(f"Connection error: {e}")
            self.show_error_popup("Failed to connect to the server. Please check your connection.")

    def show_error_popup(self, message):
        """Show a popup with error message."""
        content = BoxLayout(orientation='vertical', padding=10, spacing=10)
        error_label = Label(text=message)
        close_btn = Button(text="Close", size_hint_y=None, height=dp(40),
                           on_press=lambda instance: self.error_popup.dismiss())
        content.add_widget(error_label)
        content.add_widget(close_btn)

        self.error_popup = Popup(title="Connection Error", content=content, size_hint=(0.8, 0.4))
        self.error_popup.open()

    def submit_username(self, username):
        """Submit the username to the server."""
        if username:
            self.username = username
            self.client_socket.sendall(f"USERNAME:{username}".encode("utf-8"))
            self.ids.user_name.disabled = True
            threading.Thread(target=self.check_username, daemon=True).start()

    def check_username(self):
        """Check if the username is already taken."""
        while True:
            try:
                data = self.client_socket.recv(1024).decode("utf-8")
                if data.startswith("USERNAME_EXISTS:"):
                    Clock.schedule_once(lambda dt: self.show_username_taken_popup())
                elif data.startswith("USER_LIST:"):
                    users = data.split(":")[1:]
                    Clock.schedule_once(lambda dt: self.update_user_list(users))
            except Exception as e:
                print(f"Error receiving data: {e}")
                break

    def show_username_taken_popup(self):
        """Show a popup if the username already exists."""
        content = BoxLayout(orientation='vertical', padding=10, spacing=10)
        error_label = Label(text="Username already exists! Please choose a new one.")
        close_btn = Button(text="Close", size_hint_y=None, height=dp(40),
                           on_press=lambda instance: self.reset_username_field())
        content.add_widget(error_label)
        content.add_widget(close_btn)

        self.error_popup = Popup(title="Username Taken", content=content, size_hint=(0.8, 0.4))
        self.error_popup.open()

    def reset_username_field(self):
        """Reset the username field and re-enable the submit button."""
        self.ids.user_name.text = ""  # Clear the username field
        self.ids.user_name.disabled = False  # Enable the submit button
        self.error_popup.dismiss()  # Close the popup

    def send_message(self):
        """Send the message to the selected user or to all users."""
        message = self.ids.message_text.text
        if message:
            if self.selected_user and self.selected_user != "All Users":
                self.client_socket.sendall(f"PM:{self.selected_user}:{message}".encode("utf-8"))
                self.store_message(self.selected_user, f"You: {message}")
                self.display_messages(self.selected_user)
            else:
                self.client_socket.sendall(f"ALL:{message}".encode("utf-8"))
                self.store_message("All Users", f"You: {message}")
                self.display_messages("All Users")
            self.ids.message_text.text = ""  # Clear the input field

    def receive_messages(self):
        """Receive messages from the server."""
        while True:
            try:
                data = self.client_socket.recv(1024).decode("utf-8")
                if data.startswith("USER_LIST:"):
                    users = data.split(":")[1:]
                    Clock.schedule_once(lambda dt: self.update_user_list(users))
                elif data.startswith("MESSAGE:"):
                    sender, message = data.split(":")[1], data.split(":")[2]
                    self.store_message("All Users", f"{sender}: {message}")
                    Clock.schedule_once(lambda dt: self.display_messages("All Users"))
                elif data.startswith("PM:"):
                    sender, message = data.split(":")[1], data.split(":")[2]
                    self.store_message(sender, f"{sender}: {message}")
                    if self.selected_user == sender:
                        Clock.schedule_once(lambda dt: self.display_messages(sender))
            except Exception as e:
                print(f"Error receiving data: {e}")
                break

    def store_message(self, user, message):
        """Store the message for the selected user."""
        if user not in self.message_history:
            self.message_history[user] = []
        self.message_history[user].append(message)

        if user != self.selected_user:
            if user not in self.unread_messages:
                self.unread_messages[user] = 0
            self.unread_messages[user] += 1

    def display_messages(self, user):
        """Display the messages for the selected user."""
        if user in self.message_history:
            self.ids.chat_field.text = "\n".join(self.message_history[user])

    def update_user_list(self, users):
        """Update the list of connected users."""
        self.connected_users = users
        if self.user_list_popup:
            self.show_user_list_popup()

    def show_user_list_popup(self):
        """Show the list of users in a popup."""
        content = BoxLayout(orientation='vertical', padding=10, spacing=10)
        for username in self.connected_users:
            unread_count = self.unread_messages.get(username, 0)
            unread_text = f" ({unread_count} new)" if unread_count > 0 else ""
            btn = Button(
                text=f"{username}{unread_text}", size_hint_y=None, height=dp(40),
                on_press=lambda instance, selected_username=username: self.select_user(selected_username)
            )
            content.add_widget(btn)

        close_btn = Button(text="Close", size_hint_y=None, height=dp(40),
                           on_press=lambda instance: self.user_list_popup.dismiss())
        content.add_widget(close_btn)

        self.user_list_popup = Popup(title="Connected Users", content=content, size_hint=(0.8, 0.8))
        self.user_list_popup.open()

    def select_user(self, username):
        """Select a user from the list."""
        self.selected_user = username
        self.ids.selected_user_label.text = f"Chatting with {username}" if username != "All Users" else "Chatting with Everyone"
        self.display_messages(username)

        if username in self.unread_messages:
            self.unread_messages[username] = 0
        if self.user_list_popup:
            self.user_list_popup.dismiss()
        self.ids.send_btn.disabled = False

class ChatApp(App):
    def build(self):
        return MyLayout()

if __name__ == "__main__":
    ChatApp().run()
