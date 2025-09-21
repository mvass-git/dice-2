from kivy.app import App

from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.popup import Popup
from kivy.uix.textinput import TextInput

import socket
import threading
import json

import faker
from kivy.clock import Clock

HOST, PORT = "127.0.0.1", 646

fake = faker.Faker()

class DiceApp(App):

    def __init__(self):
        super().__init__()

        self.sock = socket.socket()
        self.sock.connect((HOST, PORT))

        print("[CLIENT] connected to server")

        self.access = False
        #self.username = fake.first_name()

        

        threading.Thread(target=self.listen_server, daemon = True).start()

    def build(self):
        layout = BoxLayout(orientation = "vertical")
        self.log = Label(font_size = 32, size_hint_y = 0.85)
        self.btn_roll = Button(text = "roll", font_size = 45, size_hint_y = 0.15, on_press = self.roll)

        #self.btn_roll.disabled = True

        layout.add_widget(self.log)
        layout.add_widget(self.btn_roll)

        pop_layout = BoxLayout(orientation = "vertical")
        self.username_input = TextInput()
        self.password_input = TextInput()
        self.btn_login = Button(text = "log in", on_press = self.login)
        self.btn_signup = Button(text = "sign up", on_press = self.signup)

        pop_layout.add_widget(self.username_input)
        pop_layout.add_widget(self.password_input)
        pop_layout.add_widget(self.btn_login)
        pop_layout.add_widget(self.btn_signup)

        self.login_win = Popup(content = pop_layout, size_hint = [0.6, 0.5])
        self.login_win.size = [600, 300]
        self.login_win.open()

        return layout
    def listen_server(self):
        while True:
            try:
                data = self.sock.recv(1024)
                if not data:
                    break
                
                msg = json.loads(data.decode().strip())
                if msg.get("login_status") == "success":
                    self.username = self.username_input.text
                    self.btn_roll.disabled = False
                    msg = json.dumps({"name":self.username}).encode()
        
                    try:
                        self.sock.sendall(msg)
                    except:
                        pass
                    self.login_win.dismiss()
                elif msg.get("message"): 
                    print(f"[CLIENT] received {msg.get('message')}")
                    Clock.schedule_once(lambda clk: self.update_log(msg.get("message")))
            except Exception as e:
                print(f"[ERROR] {e}")
            #self.log.text += msg+"\n"
    
    def update_log(self, msg):
        self.log.text += msg+"\n"
    
    def roll(self, btn):
        try:
            msg = json.dumps({"command":"roll"}).encode()
            self.sock.sendall(msg)
        except:
            pass
    
    def login(self, btn):
        msg = json.dumps({"command":"login","username":self.username_input.text, "password":self.password_input.text}).encode()
        try:
            self.sock.sendall(msg)
        except:
            pass
    
    def signup(self, btn):
        msg = json.dumps({"command":"signup","username":self.username_input.text, "password":self.password_input.text}).encode()
        try:
            self.sock.sendall(msg)
        except:
            pass
            


DiceApp().run()