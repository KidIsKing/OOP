class Employee:
    vacation_days = 28

    def __init__(self, first_name, second_name, gender):
        self.first_name = first_name
        self.second_name = second_name
        self.gender = gender
        self.remaining_vacation_days = Employee.vacation_days
        self._employee_id = self.__generate_employee_id()

    def consume_vacation(self, potracheno_days):
        "Списание дней отпуска"
        self.remaining_vacation_days -= potracheno_days

    def get_vacation_details(self):
        "Подсчет остатка дней отпуска"
        return f"Остаток отпускных дней: {self.remaining_vacation_days}."
    
    def __generate_employee_id(self):
        return hash(self.first_name + self.second_name + self.gender)


class FullTimeEmployee(Employee):
    vacation_days = 28

    def __init__(self, first_name, second_name, gender, salary):
        super().__init__(first_name, second_name, gender)
        self.__salary = salary

    def get_unpaid_vacation(self, start_day, count_day):
        self.start_day = start_day
        self.count_day = count_day
        return (
            f"Начало неоплачиваемого отпуска: {start_day}, "
            f"продолжительность: {count_day} дней."
            )

    def __get_vacation_salary(self):
        return self.__salary * 0.8


class PartTimeEmployee(Employee):
    vacation_days = 14

    def __init__(self, first_name, second_name, gender):
        super().__init__(first_name, second_name, gender)
        self.remaining_vacation_days = self.vacation_days


manager = Employee(
    first_name="Yana",
    second_name="Masalova",
    gender="woman"
    )
developer = Employee(
    first_name="Vitalya",
    second_name="Koslyagin",
    gender="man"
    )

print(
    f"Имя: {manager.first_name}, Фамилия: {manager.second_name}, "
    f"Пол: {manager.gender}, Отпускных дней в году: {manager.vacation_days}."
    )
print(
    f"Имя: {developer.first_name}, Фамилия: {developer.second_name}, Пол: "
    f"{developer.gender}, Отпускных дней в году: {developer.vacation_days}."
    )

developer.consume_vacation(7)
print(developer.get_vacation_details())

full_time_employee = FullTimeEmployee('Роберт', 'Крузо', 'м', 5000)
print(full_time_employee.get_unpaid_vacation('2023-07-01', 5))

# Вызов приватного метода
print(full_time_employee._Employee__generate_employee_id())
print(full_time_employee._FullTimeEmployee__get_vacation_salary())

part_time_employee = PartTimeEmployee('Алёна', 'Пятницкая', 'ж')
print(part_time_employee.get_vacation_details())
