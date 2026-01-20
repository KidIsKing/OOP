class Phone:
    # Атрибут класса.
    line_type = "проводной"

    def __init__(self, dial_type_value):
        # Атрибут объекта.
        self.dial_type = dial_type_value
        self._serial_number = id(dial_type_value)

    def ring(self):
        print("Звенит")

    def call(self, phone_number):
        print(f"Звоню по номеру {phone_number}! Тип связи - {self.line_type}.")


class MobilePhone(Phone):
    line_type = 'беспроводной'
    battery_type = 'Li-ion'

    def __init__(self, dial_type_value, network_type):
        self.__network_type = network_type
        super().__init__(dial_type_value)

    def ring(self):
        print('Дзынь-дзынь!')

    def start_game(self):
        print('Игра запущена!')

    def get_info(self):
        # Из метода класса можно обратиться к приватному атрибуту.
        print(
            f'Серийный №: {self._serial_number}, '
            f'тип сети: {self.__network_type}'
        )


# my_phone = Phone()
# print(type(my_phone))

rotary_phone = Phone(dial_type_value='дисковый')
keypad_phone = Phone(dial_type_value='кнопочный')

rotary_phone.line_type = "спутниковый"

print(f'Тип линии: {rotary_phone.line_type}')
print(f'Тип набора: {rotary_phone.dial_type}')

rotary_phone.ring()
keypad_phone.ring()

rotary_phone.call("89081104881")

mobile_phone_1 = Phone('дисковый')
mobile_phone_2 = MobilePhone('сенсорный', 'LTE')

# Обращение через метод.
mobile_phone_2.get_info()
# Обращение напрямую.
print(mobile_phone_1._serial_number)
print(mobile_phone_2._serial_number)
