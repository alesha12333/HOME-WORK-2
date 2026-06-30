import os
from datetime import datetime


def logger(path):
    """Фабрика декораторов, принимающая путь к файлу лога"""
    
    def __logger(old_function):
        """Внутренний декоратор, оборачивающий функцию"""
        
        def new_function(*args, **kwargs):
            """Обёртка, логирующая вызов функции"""
            # Формируем строку с аргументами
            args_str = ', '.join([repr(arg) for arg in args])
            kwargs_str = ', '.join([f'{k}={repr(v)}' for k, v in kwargs.items()])
            
            # Объединяем аргументы
            if args_str and kwargs_str:
                all_args = f'{args_str}, {kwargs_str}'
            elif args_str:
                all_args = args_str
            elif kwargs_str:
                all_args = kwargs_str
            else:
                all_args = ''
            
            # Вызываем исходную функцию
            result = old_function(*args, **kwargs)
            
            # Записываем в лог в указанный файл
            with open(path, 'a', encoding='utf-8') as log_file:
                log_file.write(
                    f'{datetime.now()} - {old_function.__name__}({all_args}) -> {repr(result)}\n'
                )
            
            return result
        
        return new_function
    
    return __logger


# Применяем логгер к классу FlatIterator через декорирование методов
class FlatIterator:
    def __init__(self, list_of_list):
        self.list_of_list = list_of_list
        self.outer_index = 0
        self.inner_index = 0

    def __iter__(self):
        return self

    def __next__(self):
        if self.outer_index >= len(self.list_of_list):
            raise StopIteration
        
        current_list = self.list_of_list[self.outer_index]
        
        if self.inner_index >= len(current_list):
            self.outer_index += 1
            self.inner_index = 0
            return self.__next__()
        
        item = current_list[self.inner_index]
        self.inner_index += 1
        return item


# Декорируем методы класса с помощью параметризованного логгера
def decorate_class_methods(cls, log_path):
    """Декорирует все методы класса указанным логгером"""
    logger_decorator = logger(log_path)
    
    for attr_name in dir(cls):
        # Получаем атрибут
        attr = getattr(cls, attr_name)
        # Проверяем, является ли он вызываемым методом (не магическим, кроме __init__, __iter__, __next__)
        if callable(attr) and not attr_name.startswith('_') or attr_name in ('__init__', '__iter__', '__next__'):
            # Декорируем метод
            setattr(cls, attr_name, logger_decorator(attr))
    
    return cls


# Декорируем класс FlatIterator
FlatIterator = decorate_class_methods(FlatIterator, 'flat_iterator.log')


def process_flat_iterator():
    """Функция для демонстрации работы FlatIterator с логгером"""
    print("Запуск FlatIterator с логгером...")
    
    # Очищаем лог-файл перед запуском
    log_path = 'flat_iterator.log'
    if os.path.exists(log_path):
        os.remove(log_path)
    
    # Тестовые данные
    list_of_lists_1 = [
        ['a', 'b', 'c'],
        ['d', 'e', 'f', 'h', False],
        [1, 2, None]
    ]
    
    # Создаем итератор
    iterator = FlatIterator(list_of_lists_1)
    
    # Проходим по элементам
    result = list(iterator)
    
    # Ожидаемый результат
    expected = ['a', 'b', 'c', 'd', 'e', 'f', 'h', False, 1, 2, None]
    
    # Проверяем результат
    assert result == expected, f"Ожидалось {expected}, получено {result}"
    print(f"Результат верный: {result}")
    
    # Проверяем, что лог-файл создан
    assert os.path.exists(log_path), f"Файл {log_path} должен существовать"
    print(f"Лог-файл {log_path} создан")
    
    # Выводим содержимое лога
    print("\nСодержимое лог-файла:")
    print("-" * 50)
    with open(log_path, 'r', encoding='utf-8') as log_file:
        print(log_file.read())
    print("-" * 50)
    
    print("Все тесты пройдены успешно!")


if __name__ == '__main__':
    process_flat_iterator()
