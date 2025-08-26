import sqlite3
import re
import hashlib
import os
import base64
from kivy.app import App 
from kivy.uix.label import Label
from kivy.uix.boxlayout import BoxLayout
from kivy.core.window import Window
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button 
from kivy.uix.popup import Popup

# Global scope 
def input_row(user_text, input_text, is_Password=False):
        row=BoxLayout(orientation='horizontal', size_hint_y=None, padding=5, spacing=10, height=40)
        row_label= Label(text=user_text, size_hint=(0.3, 1))
        row_text=TextInput(text=input_text, multiline=False, password=is_Password, size_hint=(0.7, 1), font_size=16)

        row.add_widget(row_label)
        row.add_widget(row_text)

        return row, row_text


def initialize_database():
    ''' 
    Initial setup of an sqlite database on startup is required. This function creates a
    table kivyusers(if it doesn't exist). Each time the code is ran.
    '''
    sql_statements = ["""
                CREATE TABLE IF NOT EXISTS kivyusers(
                id INTEGER PRIMARY KEY AUTOINCREMENT, 
                full_name TEXT NOT NULL, 
                email TEXT UNIQUE,
                password_hash TEXT Not NULL, 
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );
    """]
    try: 
        #  connect to sqlite database and create a cursor;
        with sqlite3.connect("users.db") as conn: 
            
            #creating a cursor
            cursor = conn.cursor() 
            
            #executing statement 
            for statement in sql_statements:
                cursor.execute(statement)
        
            #commit changes 
            conn.commit()
            conn.close()
            print("Table created successfully")


    except sqlite3.OperationalError as e: 
        print(f"SQLite Error: {e}")


#sign up screen class.
class SignupScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        Window.size=(600, 400)
        Window.title= "Sign up"
        superbox=BoxLayout(orientation='vertical', padding=30, spacing=10)
        title_label = Label(text="HaveFun Sign up Page", bold= True, font_size=50, size_hint_y=None, height=60)
        superbox.add_widget(title_label)
        

    
        name_row, self.name_input=input_row("Name:", "")
        email_row, self.email_input=input_row('Email:', "")
        password_row, self.password_input=input_row('Password', "", is_Password=True)
        confirm_row, self.confirm_input=input_row('Please Confirm Password', "", is_Password=True)

        superbox.add_widget(name_row)
        superbox.add_widget(email_row)
        superbox.add_widget(password_row)
        superbox.add_widget(confirm_row)

        button_layout=BoxLayout(orientation='horizontal', spacing = 10, size_hint_y=None, height=50)
        signup_button = Button(text='Sign up',
            font_size=18,
            size_hint=(0.5, 1), 
            background_color=(0.7, 0.7, 0.7, 1),
            color=(1,1,1, 1),
            on_press = self.register
        )
        login_button=Button(
            text='Click To Login',
            font_size=18,
            size_hint=(0.5, 1),  
            background_color=(0.7, 0.7, 0.7, 1),
            color=(1,1,1, 1), 
            on_press=self.click_to_login
        
        )

        # add buttons to horizontal box layout 
        button_layout.add_widget(signup_button)
        button_layout.add_widget(login_button)
        superbox.add_widget(button_layout)

        # Main box layout 
        self.add_widget(superbox)
        

    def hash_password(self, password):
        # Generate a 16-byte salt using os.urandom()
        salt=os.urandom(16)

        #Hash the password using SHA-256 hash.
        pwd_hash = hashlib.pbkdf2_hmac('sha256', password.encode(), salt, 100000)

        # Return the salt
        salt_b64= base64.b64encode(salt).decode('utf-8')
        hash_b64 = base64.b64encode(pwd_hash).decode('utf-8')

        return f"{salt_b64}${hash_b64}"

    # The signup button on press(on_press) is binded to this register function 

    def register(self, instance):  
        name     = self.name_input.text
        email    = self.email_input.text
        password = self.password_input.text 
        confirm  = self.confirm_input.text

        password_length_pattern=re.compile(r".{8,64}")

        # validation for empty fields. Popup message appears.
        if name.strip() == "" or email.strip()=="" or password.strip() == "" or confirm.strip() == "": 
            popup=Popup(title='Registration Status', content=Label(text='Please, fill in all fields.'),size_hint=(None, None),size=(400,200))
            popup.open()

        elif password != confirm:
            popup=Popup(title='Password Confirmation', content=Label(text='Passwords do not match.'), size_hint=(None, None),size=(400,200))
            popup.open() 

        elif not password_length_pattern.fullmatch(password):
            popup=Popup(title='Password Verification failed', content=Label(text='Password must be 8-64 characters long'), size_hint=(None, None), size=(400,200))
            popup.open()
        else: 
           hashed_password=self.hash_password(password)

           try: 
                conn = sqlite3.connect('users.db')
                cursor = conn.cursor()

                cursor.execute(
                    "SELECT id from kivyusers WHERE email=?",(email,)
                )
                existing_users=cursor.fetchone()

                #check if user already exists 
                if existing_users: 
                    Popup(title="Error", content=Label(text="Email already exists."),
                    size_hint=(None, None), size=(400,200)
                    ).open()
                    conn.close()
                    return 

            #if not new user entry, add into kivyusers.
                cursor.execute(
                    "INSERT INTO kivyusers (full_name, email, password_hash) VALUES( ?, ?, ?)", 
                    (name, email, hashed_password)
                )
        
                conn.commit()
                conn.close()

                popup=Popup(title='Success', content=Label(text="User successfully registered"), size_hint=(None, None), size=(400,200))
                popup.open() 
           except sqlite3.IntegrityError:
                popup=Popup(title='Error', content=Label(text='Email is already registered.'), size_hint=(None, None), size=(400,200))
                popup.open 
            

    def click_to_login(self, instance): 
            self.manager.current='login'

    
class LoginScreen(Screen): 
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        Window.size=(600, 400)
        Window.title= "Login"

        login_box_layout=BoxLayout(orientation='vertical', padding=20, spacing=5)
        
        welcome_label= Label(text="HaveFun Login Page", bold=True, font_size=40,halign='center', height=60)

        login_name_row, self.login_name_input = input_row("Enter Email:", "")
        login_password_row, self.login_password_input = input_row('Password:', "", is_Password=True)

        # creating button layout for sign up 
        loginscr_btn_layout= BoxLayout(orientation='horizontal', spacing = 10, size_hint_y=None, height=50)
        #Button 
        back_sign_up_button=Button(
            text='Click To Sign up',
            font_size=18,
            size_hint=(0.5, 1),  
            background_color=(0.7, 0.7, 0.7, 1),
            color=(1,1,1, 1), 
            on_press=self.click_to_signup
        
        )

        login_button=Button(text='Login',
            font_size=18,
            size_hint=(0.5, 1),  
            background_color=(0.7, 0.7, 0.7, 1),
            color=(1,1,1, 1),
            on_press = self.login_user
        )

        loginscr_btn_layout.add_widget((back_sign_up_button))
        loginscr_btn_layout.add_widget(login_button)

        login_box_layout.add_widget(welcome_label)
        login_box_layout.add_widget(login_name_row)
        login_box_layout.add_widget(login_password_row)
        login_box_layout.add_widget(loginscr_btn_layout)

        self.add_widget(login_box_layout)

    

    def click_to_signup(self, instance): 
        self.manager.current='signup'



    
    def verify_password(self, stored_val, user_psswd):
        try: 
            # splitting the salt from the hash value 
            salt_b64, hash_b64=stored_val.split('$')
            salt=base64.b64decode(salt_b64)
            stored_hash=base64.b64decode(hash_b64)


            #rehash the password using the same salt.
            pwd_hash=hashlib.pbkdf2_hmac('sha256', user_psswd.encode(), salt, 100000)

            #compare new hash with the stored one.
            return pwd_hash == stored_hash
        except Exception: 
            return False 

    def login_user(self, instance): 
        email=self.login_name_input.text.strip() 
        password=self.login_password_input.text.strip() 

        if email == "" or password== "": 
            popup=Popup(title="Login Failed", content=Label(text="Please make sure all fields have been completed."), size_hint=(None, None), size=(400,200)).open()

            return 
        try: 
            conn=sqlite3.connect("users.db")
            cursor=conn.cursor()
            cursor.execute("SELECT password_hash from kivyusers WHERE email=?",(email,))
            result = cursor.fetchone()
            conn.close() 

            if result is None: 
                popup=Popup(title='Login Failed', content=Label(text="Email not found."), size_hint=(None, None), size=(400,200)).open() 
                return 

            stored_val = result[0]
            if self.verify_password(stored_val, password):
                popup=Popup(title='Login Successful', content=Label(text="Welcome back!"), size_hint=(None, None), size=(400,200)).open()
                self.manager.current='welcome'

            else: 
                popup=Popup(title='Login Failed', content=Label(text='Incorrect Password. Please try again'), size_hint=(None, None), size=(400,200)).open()

        except sqlite3.error as e: 
            popup=Popup(title='Database Error', content=Label(text=str(e)), size_hint=(None, None),size=(400,200)).open()



class WelcomeApp(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        Window.size=(600, 400)
        Window.title= "Login"
        
        #Main vertical box layout
        welcome_box_layout=BoxLayout(orientation='vertical', padding=20, spacing=5, height=20)
        
        self.welcome_label=Label(text="Happy coding!", bold=True, font_size=40,halign='center', valign="middle", height=60)

        #Horizontal box layout for label and text input box 
        input_box=BoxLayout(orientation='horizontal', spacing=10, size_hint=(1, None), height=40)
        welcome_textbox_label=Label(text="Please enter your name", size_hint=(0.3, 1), valign="middle", halign="right")
        welcome_textbox_label.bind(size=welcome_textbox_label.setter("text_size"))
        self.welcome_input=TextInput(text="", multiline=False, size_hint=(0.7, 1),font_size=16)

        input_box.add_widget(welcome_textbox_label)
        input_box.add_widget(self.welcome_input)

        button_row=BoxLayout(orientation='horizontal', size_hint=(1, None), height=40)
        self.welcome_button=Button(text='Submit',
            font_size=18,
            size_hint=(0.5, 1),  
            background_color=(0.7, 0.7, 0.7, 1),
            color=(1,1,1, 1))
        
        self.welcome_button.bind(on_press=self.update_label)

        button_row.add_widget(self.welcome_button)

        welcome_box_layout.add_widget(self.welcome_label)
        welcome_box_layout.add_widget(input_box)
        welcome_box_layout.add_widget(button_row)

        self.add_widget(welcome_box_layout)

        
    def update_label(self, instance): 
        name=self.welcome_input.text.strip()
        if name:
            self.welcome_label.text=f"Happy Coding {name}!"
        else: 
            self.welcome_label.text="Happy Coding!"

class MyApp(App): 
    def build(self): 
        self.title= "HaveFun"
        sm= ScreenManager()
        sm.add_widget(LoginScreen(name='login'))
        sm.add_widget(SignupScreen(name='signup'))
        sm.add_widget(WelcomeApp(name='welcome'))
        sm.current = 'signup'
        return sm

if __name__ =="__main__":
    app = MyApp() 
    app.run()
    initialize_database()