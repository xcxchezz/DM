# =============================================================================
# УНИВЕРСАЛЬНЫЙ ЭМУЛЯТОР МАШИНЫ ТЬЮРИНГА
# =============================================================================

class TuringMachine:
    def __init__(self, tape, program, initial_state='q1', final_state='q0', blank_symbol='0'):
        self.tape = list(tape)
        self.program = program
        self.state = initial_state
        self.final_state = final_state
        self.blank_symbol = blank_symbol
        self.head = 0
        self.step_count = 0
        self.max_steps = 10000

    def extend_tape(self, position):
        if position < 0:
            self.tape = [self.blank_symbol] * (-position) + self.tape
            self.head += -position
        elif position >= len(self.tape):
            self.tape.extend([self.blank_symbol] * (position - len(self.tape) + 1))

    def step(self):
        if self.state == self.final_state or self.step_count >= self.max_steps:
            return False

        self.extend_tape(self.head)
        current_symbol = self.tape[self.head]

        if (self.state, current_symbol) not in self.program:
            return False

        new_state, new_symbol, move = self.program[(self.state, current_symbol)]

        self.tape[self.head] = new_symbol
        self.state = new_state

        if move == 'R':
            self.head += 1
        elif move == 'L':
            self.head -= 1

        self.step_count += 1
        return True

    def run(self, verbose=False):
        if verbose:
            print(f"Старт: {self.get_configuration()}")

        while self.step():
            if verbose:
                print(f"Шаг {self.step_count}: {self.get_configuration()}")

        if verbose:
            status = "Остановлена" if self.state == self.final_state else "Неопределенное состояние"
            print(f"Финиш: {self.get_configuration()}")
            print(f"Статус: {status}, Шагов: {self.step_count}")

        return self.get_configuration()

    def get_configuration(self):
        tape_str = ''.join(self.tape)
        head_pos = min(self.head, len(tape_str))
        left_part = tape_str[:head_pos]
        right_part = tape_str[head_pos:]
        return f"{left_part}[{self.state}]{right_part}"

    def get_tape_content(self):
        return ''.join(self.tape).rstrip(self.blank_symbol)


# =============================================================================
# ПРОГРАММЫ ДЛЯ ВАРИАНТА 28
# =============================================================================

class Variant28Programs:
    """Программы для варианта 28"""

    @staticmethod
    def program_1():
        """Программа из задания 1"""
        return {
            ('q1', '0'): ('q2', '1', 'R'),
            ('q1', '1'): ('q2', '1', 'L'),
            ('q2', '0'): ('q3', '1', 'R'),
            ('q2', '1'): ('q3', '0', 'R'),
            ('q3', '0'): ('q1', '1', 'R'),
            ('q3', '1'): ('q1', '1', 'R'),
        }

    @staticmethod
    def floor_division_2x():
        """Машина для f(x) = ⌊2/x⌋ (задание 2)"""
        return {
            # Проверка x = 0
            ('q1', '0'): ('q_halt', '0', 'S'),

            # Проверка x = 1
            ('q1', '1'): ('q2', 'X', 'R'),
            ('q2', '0'): ('q_output_2', '0', 'L'),

            # Проверка x = 2
            ('q2', '1'): ('q3', 'X', 'R'),
            ('q3', '0'): ('q_output_1', '0', 'L'),

            # Проверка x >= 3
            ('q3', '1'): ('q_output_0', 'X', 'L'),

            # Вывод результата 2 (11)
            ('q_output_2', 'X'): ('q_write_1', '1', 'R'),
            ('q_write_1', '0'): ('q_halt', '1', 'S'),

            # Вывод результата 1 (1)
            ('q_output_1', 'X'): ('q_halt', '1', 'S'),

            # Вывод результата 0 (0)
            ('q_output_0', 'X'): ('q_clean', '0', 'R'),
            ('q_clean', 'X'): ('q_clean', '0', 'R'),
            ('q_clean', '1'): ('q_clean', '0', 'R'),
            ('q_clean', '0'): ('q_halt', '0', 'S'),
        }

    @staticmethod
    def monus_subtraction():
        """Машина для f(x, y) = y ∸ x (задание 3)"""
        return {
            # Проходим через x к разделителю
            ('q1', '1'): ('q1', '1', 'R'),
            ('q1', '0'): ('q2', '0', 'R'),

            # Проходим через y
            ('q2', '1'): ('q2', '1', 'R'),
            ('q2', '0'): ('q3', '0', 'L'),

            # Начинаем вычитание - отмечаем 1 в y
            ('q3', '1'): ('q4', 'X', 'L'),
            ('q3', '0'): ('q_check_x', '0', 'L'),

            # Возвращаемся к x
            ('q4', '0'): ('q4', '0', 'L'),
            ('q4', '1'): ('q4', '1', 'L'),
            ('q4', 'X'): ('q5', 'X', 'L'),

            # Ищем 1 в x для вычитания
            ('q5', '1'): ('q6', 'X', 'R'),
            ('q5', '0'): ('q_restore_y', '0', 'R'),

            # Возвращаемся к y
            ('q6', 'X'): ('q6', 'X', 'R'),
            ('q6', '0'): ('q6', '0', 'R'),
            ('q6', '1'): ('q3', '1', 'R'),

            # Проверяем остались ли единицы в x
            ('q_check_x', 'X'): ('q_check_x', 'X', 'L'),
            ('q_check_x', '1'): ('q_clear_all', '1', 'L'),
            ('q_check_x', '0'): ('q_restore_y', '0', 'R'),

            # Случай y < x - очищаем всё
            ('q_clear_all', '1'): ('q_clear_all', '0', 'L'),
            ('q_clear_all', 'X'): ('q_clear_all', '0', 'L'),
            ('q_clear_all', '0'): ('q_halt', '0', 'S'),

            # Случай y >= x - восстанавливаем y
            ('q_restore_y', 'X'): ('q_restore_y', '1', 'R'),
            ('q_restore_y', '0'): ('q_halt', '0', 'S'),
        }


# =============================================================================
# ТЕСТИРОВАНИЕ
# =============================================================================

#def test_task_1():
#   """Тестирование задания 1"""
#   print("=" * 60)
#   print("ЗАДАНИЕ 1: Проверка применимости МТ к слову P=1⁵")
#   print("=" * 60)

#   program = Variant28Programs.program_1()

#   # Тест 1: Слово 1⁵
#   print("\nТест 1: Слово 11111")
#   tm = TuringMachine('11111', program, initial_state='q1', final_state='q0')
#    result = tm.run(verbose=True)

    # Тест 2: Слово 101 (для сравнения)
    print("\nТест 2: Слово 101 (для сравнения)")
#    tm2 = TuringMachine('101', program, initial_state='q1', final_state='q0')
#   result2 = tm2.run(verbose=True)
#

def test_task_2():
    """Тестирование задания 2"""
    print("\n" + "=" * 60)
    print("ЗАДАНИЕ 2: f(x) = ⌊2/x⌋")
    print("=" * 60)

    program = Variant28Programs.floor_division_2x()

    test_cases = [
        (1, '11'),  # f(1) = 2 → 11 в унарной
        (2, '1'),  # f(2) = 1 → 1 в унарной
        (3, '0'),  # f(3) = 0 → 0
        (4, '0'),  # f(4) = 0 → 0
        (5, '0'),  # f(5) = 0 → 0
    ]

    for x, expected in test_cases:
        print(f"\nТест x = {x}:")
        input_tape = '1' * x
        tm = TuringMachine(input_tape, program, initial_state='q1', final_state='q_halt')
        tm.run(verbose=True)
        result = tm.get_tape_content()
        print(f"Ожидалось: {expected}, Получено: {result}")
        print(f"✓ Совпадение" if result.startswith(expected) else "✗ Ошибка")


def test_task_3():
    """Тестирование задания 3"""
    print("\n" + "=" * 60)
    print("ЗАДАНИЕ 3: f(x, y) = y ∸ x")
    print("=" * 60)

    program = Variant28Programs.monus_subtraction()

    test_cases = [
        (2, 5, '111'),  # 5 ∸ 2 = 3 → 111
        (3, 3, '0'),  # 3 ∸ 3 = 0 → 0
        (5, 2, '0'),  # 2 ∸ 5 = 0 → 0
        (0, 4, '1111'),  # 4 ∸ 0 = 4 → 1111
        (1, 3, '11'),  # 3 ∸ 1 = 2 → 11
    ]

    for x, y, expected in test_cases:
        print(f"\nТест x = {x}, y = {y}:")
        input_tape = '1' * x + '0' + '1' * y
        tm = TuringMachine(input_tape, program, initial_state='q1', final_state='q_halt')
        tm.run(verbose=True)
        result = tm.get_tape_content().split('0')[0]  # Берем часть до первого нуля
        print(f"Ожидалось: {expected}, Получено: {result}")
        print(f"✓ Совпадение" if result == expected else "✗ Ошибка")


def interactive_demo():
    """Интерактивная демонстрация"""
    print("\n" + "=" * 60)
    print("ИНТЕРАКТИВНАЯ ДЕМОНСТРАЦИЯ")
    print("=" * 60)

    while True:
        print("\nВыберите задание:")
        print("1. Задание 1 - Проверка применимости")
        print("2. Задание 2 - f(x) = ⌊2/x⌋")
        print("3. Задание 3 - f(x,y) = y ∸ x")
        print("4. Выход")

        choice = input("Ваш выбор (1-4): ").strip()

        if choice == '1':
            word = input("Введите слово (например: 11111): ")
            tm = TuringMachine(word, Variant28Programs.program_1())
            print("\nЗапуск машины...")
            tm.run(verbose=True)

        elif choice == '2':
            x = int(input("Введите x: "))
            input_tape = '1' * x
            tm = TuringMachine(input_tape, Variant28Programs.floor_division_2x(),
                               initial_state='q1', final_state='q_halt')
            print(f"\nЗапуск f({x}) = ⌊2/{x}⌋")
            tm.run(verbose=True)

        elif choice == '3':
            x = int(input("Введите x: "))
            y = int(input("Введите y: "))
            input_tape = '1' * x + '0' + '1' * y
            tm = TuringMachine(input_tape, Variant28Programs.monus_subtraction(),
                               initial_state='q1', final_state='q_halt')
            print(f"\nЗапуск f({x}, {y}) = {y} ∸ {x}")
            tm.run(verbose=True)

        elif choice == '4':
            break
        else:
            print("Неверный выбор!")


# =============================================================================
# ОСНОВНАЯ ПРОГРАММА
# =============================================================================

if __name__ == "__main__":
    print("МАШИНА ТЬЮРИНГА - ВАРИАНТ 28")
    print("Автоматическое тестирование 2 и 3 заданяи...")

    # Автоматическое тестирование
#    test_task_1()
    test_task_2()
    test_task_3()

    # Интерактивный режим
    interactive_demo()

    print("\n" + "=" * 60)
    print("ТЕСТИРОВАНИЕ ЗАВЕРШЕНО")
    print("=" * 60)