# mobile/main.py
from kivymd.app import MDApp
from kivy.uix.screenmanager import ScreenManager, Screen
from kivymd.uix.button import MDButton, MDButtonText
from kivymd.uix.textfield import MDTextField
from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.label import MDLabel
from kivymd.uix.card import MDCard
from kivymd.uix.list import MDList, MDListItem, MDListItemSupportingText
from kivy.network.urlrequest import UrlRequest
from kivy.core.window import Window
from kivy.clock import Clock
import json
from add_medicine_screen import AddMedicineScreen

Window.size = (360, 640)
Window.clearcolor = (0.95, 0.95, 0.95, 1)


class LoginScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)

        main_layout = MDBoxLayout(orientation='vertical', padding=20, spacing=20)

        header = MDBoxLayout(
            orientation='vertical',
            size_hint_y=0.35,
            spacing=10,
            padding=[20, 40, 20, 0]
        )

        header.add_widget(MDLabel(
            text="HealthSync",
            halign="center",
            font_style="Headline",
            theme_text_color="Primary",
            font_size="36sp"
        ))

        header.add_widget(MDLabel(
            text="Ваш умный помощник в мире здоровья",
            halign="center",
            theme_text_color="Secondary",
            font_size="14sp"
        ))

        main_layout.add_widget(header)

        card = MDCard(
            orientation='vertical',
            padding=20,
            spacing=15,
            size_hint=(1, None),
            elevation=4,
            radius=[20, 20, 20, 20],
            md_bg_color=[1, 1, 1, 1]
        )
        card.bind(minimum_height=card.setter('height'))

        # Упрощенное поле для телефона
        self.phone = MDTextField(
            hint_text="Номер телефона",
            mode="outlined"
        )
        card.add_widget(self.phone)

        # Упрощенное поле для пароля
        self.password = MDTextField(
            hint_text="Пароль",
            password=True,
            mode="outlined"
        )
        card.add_widget(self.password)

        self.login_btn = MDButton(
            MDButtonText(text="ВОЙТИ"),
            style="filled",
            size_hint_y=None,
            height=50,
            on_release=self.do_login
        )
        card.add_widget(self.login_btn)

        self.register_btn = MDButton(
            MDButtonText(text="СОЗДАТЬ АККАУНТ"),
            style="outlined",
            size_hint_y=None,
            height=50,
            on_release=self.go_to_register
        )
        card.add_widget(self.register_btn)

        main_layout.add_widget(card)

        self.error_label = MDLabel(
            text="",
            halign="center",
            theme_text_color="Error",
            size_hint_y=None,
            height=30
        )
        main_layout.add_widget(self.error_label)

        self.add_widget(main_layout)

    def do_login(self, *args):
        phone = self.phone.text.strip()
        password = self.password.text.strip()

        if not phone or not password:
            self.show_error("Заполните все поля")
            return

        data = {
            "phone": phone,
            "password": password
        }

        print(f"Отправляем запрос на {self.app.server_ip}:8000")
        print(f"Данные: {data}")

        self.login_btn.disabled = True

        UrlRequest(
            f"http://{self.app.server_ip}:8000/api/v1/auth/login",
            req_body=json.dumps(data),
            req_headers={
                "Content-Type": "application/json",
                "Accept": "application/json"
            },
            on_success=self.login_success,
            on_failure=self.login_failure,
            on_error=self.login_error,
            timeout=10
        )

    def login_success(self, req, result):
        print("Успешный вход!")
        self.login_btn.disabled = False
        self.app.token = result["access_token"]

        self.manager.current = "medicines"
        medicines_screen = self.manager.get_screen("medicines")
        medicines_screen.token = result["access_token"]
        medicines_screen.load_medicines()

    def login_failure(self, req, result):
        print(f"Ошибка входа: {result}")
        self.login_btn.disabled = False
        error_msg = result.get("detail", "Ошибка входа")
        self.show_error(error_msg)

    def login_error(self, req, error):
        print(f"Ошибка сети: {error}")
        self.login_btn.disabled = False
        self.show_error("Ошибка подключения к серверу")

    def show_error(self, text):
        self.error_label.text = text
        Clock.schedule_once(lambda dt: self.clear_error(), 3)

    def clear_error(self):
        self.error_label.text = ""

    def go_to_register(self, *args):
        self.manager.current = "register"

    @property
    def app(self):
        return MDApp.get_running_app()


class RegisterScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)

        main_layout = MDBoxLayout(orientation='vertical', padding=20, spacing=20)

        back_btn = MDButton(
            MDButtonText(text="← НАЗАД"),
            style="text",
            size_hint_y=None,
            height=40,
            on_release=self.go_back
        )
        main_layout.add_widget(back_btn)

        main_layout.add_widget(MDLabel(
            text="Создать аккаунт",
            halign="center",
            font_style="Headline",
            theme_text_color="Primary",
            font_size="28sp"
        ))

        card = MDCard(
            orientation='vertical',
            padding=20,
            spacing=15,
            size_hint=(1, None),
            elevation=4,
            radius=[20, 20, 20, 20],
            md_bg_color=[1, 1, 1, 1]
        )
        card.bind(minimum_height=card.setter('height'))

        # Упрощенные поля
        self.phone_input = MDTextField(
            hint_text="Номер телефона (например: +375336227468)",
            mode="outlined"
        )
        self.full_name_input = MDTextField(
            hint_text="Ваше имя",
            mode="outlined"
        )
        self.email_input = MDTextField(
            hint_text="Email (необязательно)",
            mode="outlined"
        )
        self.password_input = MDTextField(
            hint_text="Пароль (минимум 6 символов)",
            password=True,
            mode="outlined"
        )

        card.add_widget(self.phone_input)
        card.add_widget(self.full_name_input)
        card.add_widget(self.email_input)
        card.add_widget(self.password_input)

        self.register_btn = MDButton(
            MDButtonText(text="ЗАРЕГИСТРИРОВАТЬСЯ"),
            style="filled",
            size_hint_y=None,
            height=50,
            on_release=self.do_register
        )
        card.add_widget(self.register_btn)

        main_layout.add_widget(card)

        self.error_label = MDLabel(
            text="",
            halign="center",
            theme_text_color="Error",
            size_hint_y=None,
            height=30
        )
        main_layout.add_widget(self.error_label)

        self.add_widget(main_layout)

    def do_register(self, *args):
        phone = self.phone_input.text.strip()
        full_name = self.full_name_input.text.strip()
        email = self.email_input.text.strip()
        password = self.password_input.text.strip()

        if not phone or not full_name or not password:
            self.show_error("Заполните обязательные поля")
            return

        data = {
            "phone": phone,
            "full_name": full_name,
            "email": email if email else None,
            "password": password
        }

        print(f"Регистрация: {data}")

        self.register_btn.disabled = True

        app = MDApp.get_running_app()
        UrlRequest(
            f"http://{app.server_ip}:8000/api/v1/auth/register",
            req_body=json.dumps(data),
            req_headers={"Content-Type": "application/json"},
            on_success=self.register_success,
            on_failure=self.register_failure,
            on_error=self.register_error,
            timeout=10
        )

    def register_success(self, req, result):
        print(f"Регистрация успешна: {result}")
        self.register_btn.disabled = False
        self.show_error("Регистрация успешна! Войдите в систему")
        Clock.schedule_once(lambda dt: self.go_back(), 2)

    def register_failure(self, req, result):
        print(f"Ошибка регистрации: {result}")
        self.register_btn.disabled = False
        error_msg = result.get("detail", "Ошибка регистрации")
        self.show_error(error_msg)

    def register_error(self, req, error):
        print(f"Ошибка сети: {error}")
        self.register_btn.disabled = False
        self.show_error("Ошибка подключения к серверу")

    def show_error(self, text):
        self.error_label.text = text
        Clock.schedule_once(lambda dt: self.clear_error(), 3)

    def clear_error(self):
        self.error_label.text = ""

    def go_back(self, *args):
        self.manager.current = "login"


class MedicinesScreen(Screen):
    token = ""

    def __init__(self, **kwargs):
        super().__init__(**kwargs)

        layout = MDBoxLayout(orientation='vertical', padding=10)

        header = MDBoxLayout(
            orientation='vertical',
            size_hint_y=0.15,
            padding=[16, 20, 16, 0]
        )

        header.add_widget(MDLabel(
            text="Мои лекарства",
            halign="left",
            font_style="Headline",
            theme_text_color="Primary",
            font_size="28sp"
        ))

        header.add_widget(MDLabel(
            text="Здесь хранятся все ваши препараты",
            halign="left",
            theme_text_color="Secondary",
            font_size="12sp"
        ))

        layout.add_widget(header)

        self.medicines_list = MDList()
        layout.add_widget(self.medicines_list)

        self.add_btn = MDButton(
            MDButtonText(text="+ ДОБАВИТЬ ЛЕКАРСТВО"),
            style="filled",
            size_hint_y=0.08,
            on_release=self.add_medicine
        )
        layout.add_widget(self.add_btn)

        self.add_widget(layout)

    def on_enter(self):
        if self.token:
            self.load_medicines()

    def load_medicines(self):
        if not self.token:
            print("Нет токена")
            return

        app = MDApp.get_running_app()
        headers = {
            "Authorization": f"Bearer {self.token}",
            "Content-Type": "application/json"
        }

        UrlRequest(
            f"http://{app.server_ip}:8000/api/v1/medicines/",
            req_headers=headers,
            on_success=self.load_success,
            on_failure=self.load_failure,
            on_error=self.load_error
        )

    def load_success(self, req, result):
        print(f"Загружено лекарств: {len(result)}")
        self.medicines_list.clear_widgets()

        if not result:
            card = MDCard(
                orientation='vertical',
                padding=20,
                size_hint=(1, None),
                height=100,
                radius=[15, 15, 15, 15],
                md_bg_color=[1, 1, 1, 1]
            )
            card.add_widget(MDLabel(
                text="📦",
                halign="center",
                font_size="32sp"
            ))
            card.add_widget(MDLabel(
                text="Пока нет лекарств",
                halign="center",
                theme_text_color="Secondary"
            ))
            self.medicines_list.add_widget(card)
        else:
            for med in result:
                card = MDCard(
                    orientation='vertical',
                    padding=[16, 12, 16, 12],
                    size_hint=(1, None),
                    height=80,
                    radius=[12, 12, 12, 12],
                    md_bg_color=[1, 1, 1, 1],
                    on_release=lambda x, m=med: self.show_medicine_details(m)
                )

                name_layout = MDBoxLayout(orientation='horizontal')
                name_layout.add_widget(MDLabel(
                    text=med['name'],
                    font_style="TitleMedium",
                    size_hint_x=0.7
                ))
                name_layout.add_widget(MDLabel(
                    text=f"{med['quantity']} {med['unit']}",
                    halign="right",
                    theme_text_color="Primary",
                    font_style="Label",
                    size_hint_x=0.3
                ))
                card.add_widget(name_layout)

                if med.get('expiry_date'):
                    card.add_widget(MDLabel(
                        text=f"Годен до: {med['expiry_date']}",
                        theme_text_color="Secondary",
                        font_size="12sp"
                    ))

                self.medicines_list.add_widget(card)

    def load_failure(self, req, result):
        print(f"Ошибка загрузки: {result}")

    def load_error(self, req, error):
        print(f"Ошибка сети при загрузке: {error}")

    def add_medicine(self, *args):
        self.manager.current = "add_medicine"

    def show_medicine_details(self, medicine):
        print(f"Детали лекарства: {medicine}")


class HealthSyncApp(MDApp):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.server_ip = "127.0.0.1"  # localhost для теста
        self.token = ""

    def build(self):
        self.theme_cls.primary_palette = "Blue"
        self.theme_cls.theme_style = "Light"

        sm = ScreenManager()
        sm.add_widget(LoginScreen(name="login"))
        sm.add_widget(RegisterScreen(name="register"))
        sm.add_widget(MedicinesScreen(name="medicines"))
        sm.add_widget(AddMedicineScreen(name="add_medicine"))

        return sm


if __name__ == "__main__":
    HealthSyncApp().run()