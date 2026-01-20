"""Система расченого банка."""

from decimal import Decimal, getcontext


getcontext().prec = 28  # 28 знаков после запятой


class BankAccount:
    """Класс создания счета."""

    def __init__(self, title, user):
        """Определение имени и владельца."""
        self.title = title
        self.user = user

        self.balance = Decimal('0')  # денег при создании: 0

    def __str__(self):
        """Корретное отображение счета с информацией."""
        return f"\"{self.title}\", владелец: {self.user}."


class BankCommand:
    """Родительский класс всех команд для изменения счета."""

    def __init__(self):
        """Инициализация."""
        self.previous_balance = None  # фиксация предыдущего баланса

    def execute(self, account: BankAccount, amount):
        """Операция над счётом."""
        pass

    def undo(self, account: BankAccount, amount):
        """Отмена операции."""
        pass


class Deposit(BankCommand):
    """Пополнение счёта."""

    def execute(self, account: BankAccount, amount):
        """Операция над счётом."""
        self.previous_balance = account.balance
        self.account = account
        self.amount = Decimal(str(amount))

        account.balance += self.amount

        print(f"Пополнение счета: ({account}) на сумму: {self.amount}, "
              f"баланс: {account.balance}.")
        return account.balance

    def undo(self, account: BankAccount):
        """Отмена операции."""
        if self.previous_balance is not None:
            account.balance = self.previous_balance
            print(f"Операция отменена, текущий баланс: {account.balance}.")
        else:
            print("Отменять нечего, выполните операцию.")
        return account.balance


class Withdrawal(BankCommand):
    """Снятие средств."""

    def execute(self, account: BankAccount, amount):
        """Операция над счётом."""
        self.previous_balance = account.balance
        self.account = account
        self.amount = Decimal(str(amount))

        if self.amount > account.balance:
            print("Недостаточно средств.")
        else:
            account.balance -= self.amount

            print(f"Снятие денег со счета: ({account}) на сумму: "
                  f"{self.amount}, баланс: {account.balance}.")
        return account.balance

    def undo(self, account: BankAccount):
        """Отмена операции."""
        if self.previous_balance is not None:
            account.balance = self.previous_balance
            print(f"Операция отменена, текущий баланс: {account.balance}.")
        else:
            print("Отменять нечего, выполните операцию.")
        return account.balance


class Transfer(BankCommand):
    """Перевод средств на другой счёт."""

    def execute(self, account1: BankAccount, account2: BankAccount, amount):
        """Операция над счётом."""
        self.previous_balance1 = account1.balance
        self.previous_balance2 = account2.balance

        self.account1 = account1
        self.account2 = account2
        self.amount = Decimal(str(amount))

        if account1.balance < self.amount:
            print("Недостаточно средств.")
        else:
            account1.balance -= self.amount
            account2.balance += self.amount
            print(f"Перевод {self.amount} с ({account1}) на ({account2}), "
                  f"балансы: {account1.balance}, {account2.balance}.")
        return account1.balance, account2.balance

    def undo(self, account1: BankAccount, account2: BankAccount):
        """Отмена операции."""
        if (self.previous_balance1 is not None and
                self.previous_balance2 is not None):
            account1.balance = self.previous_balance1
            account2.balance = self.previous_balance2
            print(f"Операция отменена, балансы: "
                  f"{account1.balance}, {account2.balance}.")
        else:
            print("Отменять нечего, выполните операцию.")
        return account1.balance, account2.balance


class InterestAccrual(BankCommand):
    """Начисление процентов."""

    def execute(self, account: BankAccount, amount):
        """Операция над счётом."""
        self.previous_balance = account.balance
        self.account = account
        self.amount = Decimal(str(amount))

        account.balance += (account.balance * Decimal(str(self.amount))
                            / Decimal('100'))
        print((f"Начислене {self.amount}% на счёт ({self.account}), "
               f"баланс: {account.balance}."))
        return account.balance

    def undo(self, account: BankAccount):
        """Отмена операции."""
        if self.previous_balance is not None:
            account.balance = self.previous_balance
            print(f"Операция отменена, текущий баланс: {account.balance}.")
        else:
            print("Отменять нечего, выполните операцию.")
        return account.balance


print("\n<==================== ИНИЦИАЛИЗАЦИЯ ====================>")
yana_bank = BankAccount("Сберегалка228", "Яна")
mama_bank = BankAccount("Копилка матери 1500", "Наталья")
print(yana_bank)
print(mama_bank)

print("\n<==================== ПОПОЛНЕНИЕ ====================>")
deposit_up = Deposit()
deposit_up.execute(yana_bank, 500)
deposit_up.undo(yana_bank)
deposit_up.execute(yana_bank, 4000)
deposit_up.execute(yana_bank, 300)
print(deposit_up)
deposit_up.undo(yana_bank)
print(yana_bank.balance)
deposit_up.execute(mama_bank, 10_000)

print("\n<==================== СНЯТИЕ ====================>")
withdrawal = Withdrawal()
withdrawal.undo(yana_bank)
withdrawal.execute(yana_bank, 500)
withdrawal.execute(yana_bank, 300)
withdrawal.undo(yana_bank)

print("\n<==================== НАЧИСЛЕНИЕ ПРОЦЕНТОВ ====================>")
interest_accrual = InterestAccrual()
interest_accrual.execute(yana_bank, 16.89)
interest_accrual.execute(mama_bank, 34.4154)
interest_accrual.execute(mama_bank, 14.4154)
interest_accrual.undo(mama_bank)

print("\n<==================== ПЕРЕВОД СО СЧЁТА НА СЧЁТ ====================>")
transfer = Transfer()
transfer.execute(mama_bank, yana_bank, 1000)
transfer.execute(yana_bank, mama_bank, 100)
transfer.undo(yana_bank, mama_bank)
print(mama_bank.balance)
print(yana_bank.balance)

print()
