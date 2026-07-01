# add_medicine_screen.py
from kivymd.uix.screen import MDScreen
from kivymd.uix.button import MDButton, MDButtonText
from kivymd.uix.textfield import MDTextField
from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.label import MDLabel
from kivy.network.urlrequest import UrlRequest
from kivy.clock import Clock
from datetime import datetime
import json
from kivymd.app import MDApp

# Пытаемся импортировать датапикер разными способами
try:
    from kivymd.uix.pickers.datepicker import DatePicker as MDDatePicker

    print("Импорт DatePicker как MDDatePicker")
except ImportError:
    try:
        from kivymd.uix.pickers.datepicker import MDDatePicker

        print("Импорт MDDatePicker")
    except ImportError:
        try:
            from kivymd.uix.datepicker import MDDatePicker

            print("Импорт из datepicker")
        except ImportError:
            print("НЕ УДАЛОСЬ ИМПОРТИРОВАТЬ DATEPICKER")
            MDDatePicker = None


class AddMedicineScreen(MDScreen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)

        layout = MDBoxLayout(orientation='vertical', padding=20, spacing=15)

        # Заголовок
        layout.add_widget(MDLabel(
            text="Добавить лекарство",
            halign="center",
            font_style="Headline",
            size_hint_y=0.1
        ))

        # Название лекарства
        self.name_input = MDTextField(
            hint_text="Название лекарства *",
            mode="outlined"
        )
        layout.add_widget(self.name_input)

        # Количество
        quantity_layout = MDBoxLayout(orientation='horizontal', spacing=10)

        self.quantity_input = MDTextField(
            hint_text="Количество",
            text="0",
            mode="outlined"
        )
        quantity_layout.add_widget(self.quantity_input)

        self.unit_input = MDTextField(
            hint_text="Ед. изм.",
            text="шт",
            mode="outlined"
        )
        quantity_layout.add_widget(self.unit_input)

        layout.add_widget(quantity_layout)

        # Дата (текстовое поле, так как датапикер не работает)
        self.expiry_input = MDTextField(
            hint_text="Срок годности (ГГГГ-ММ-ДД)",
            text="",
            mode="outlined"
        )
        layout.add_widget(self.expiry_input)

        # Кнопки
        buttons_layout = MDBoxLayout(orientation='horizontal', spacing=10, size_hint_y=0.1)

        buttons_layout.add_widget(MDButton(
            MDButtonText(text="СОХРАНИТЬ"),
            style="filled",
            on_release=self.save_medicine
        ))

        buttons_layout.add_widget(MDButton(
            MDButtonText(text="ОТМЕНА"),
            style="outlined",
            on_release=self.go_back
        ))

        layout.add_widget(buttons_layout)

        # Для ошибок
        self.error_label = MDLabel(
            text="",
            halign="center",
            theme_text_color="Error",
            size_hint_y=0.05
        )
        layout.add_widget(self.error_label)

        self.add_widget(layout)

    def save_medicine(self, *args):
        name = self.name_input.text.strip()

        if not name:
            self.show_error("Введите название лекарства")
            return

        data = {
            "name": name,
            "quantity": float(self.quantity_input.text or 0),
            "unit": self.unit_input.text.strip() or "шт"
        }

        # Добавляем дату, если указана
        if self.expiry_input.text.strip():
            data["expiry_date"] = self.expiry_input.text.strip()

        print(f"Сохраняем лекарство: {data}")

        app = MDApp.get_running_app()
        headers = {
            "Authorization": f"Bearer {app.token}",
            "Content-Type": "application/json"
        }

        UrlRequest(
            f"http://{app.server_ip}:8000/api/v1/medicines/",
            req_body=json.dumps(data),
            req_headers=headers,
            on_success=self.save_success,
            on_failure=self.save_failure,
            on_error=self.save_error
        )

    def save_success(self, req, result):
        print(f"Лекарство сохранено: {result}")
        medicines_screen = self.manager.get_screen("medicines")
        medicines_screen.load_medicines()
        self.go_back()

    def save_failure(self, req, result):
        print(f"Ошибка сохранения: {result}")
        error_msg = result.get("detail", "Ошибка при сохранении")
        self.show_error(error_msg)

    def save_error(self, req, error):
        print(f"Ошибка сети: {error}")
        self.show_error("Ошибка подключения к серверу")

    def show_error(self, text):
        self.error_label.text = text
        Clock.schedule_once(lambda dt: self.clear_error(), 3)

    def clear_error(self):
        self.error_label.text = ""

    def go_back(self, *args):
        self.manager.current = "medicines"

    @property
    def app(self):
        return MDApp.get_running_app()