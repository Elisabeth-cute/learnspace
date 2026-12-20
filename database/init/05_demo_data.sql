-- LearnSpace: начальное наполнение каталога после 04_recommendations.sql
DO $demo$
DECLARE
    author_id bigint;
    course_key bigint;
    lesson1 bigint;
    lesson2 bigint;
    quiz_key bigint;
    question_key bigint;
BEGIN
    IF EXISTS (SELECT 1 FROM users WHERE email = 'demo-author@example.invalid') THEN
        RETURN;
    END IF;

    INSERT INTO users (full_name, email, password_hash, role)
    VALUES ('Команда LearnSpace', 'demo-author@example.invalid',
            'pbkdf2:sha256:1000000$c1a0f72f6300a1365f9858d0$a76d4528b53c27cf430519aeba13c561179fa45e80601ef4649e7efdb918e04e', 'teacher')
    RETURNING id INTO author_id;

    INSERT INTO courses (teacher_id, title, description, is_published)
    VALUES (author_id, 'Основы программирования на Python', 'В рамках курса студенты познакомятся с основами языка программирования Python, изучат типы данных, переменные, условные операторы, циклы и функции. Теоретические материалы сопровождаются практическими примерами и заданиями для самостоятельного выполнения. Курс предназначен для начинающих разработчиков и не требует предварительных знаний программирования.', true)
    RETURNING id INTO course_key;

    INSERT INTO lessons (course_id, title, content, image_path, position)
    VALUES (course_key, 'Введение в Python', 'Python - высокоуровневый язык программирования общего назначения, который отличается простым синтаксисом и широкими возможностями применения.

Основные особенности Python

1. Читаемый и лаконичный синтаксис.
2. Динамическая типизация.
3. Поддержка различных парадигм программирования.
4. Большая стандартная библиотека.
5. Возможность работы на различных операционных системах.

Области применения Python

Python используется для разработки веб-приложений, автоматизации рутинных задач, анализа данных, машинного обучения и создания программного обеспечения.

Первая программа

Для вывода информации на экран используется встроенная функция print().

Пример программы:

print("Hello, World!")

Результат выполнения:

Hello, World!

Функция print() принимает переданные значения и выводит их в стандартный поток вывода.

Задание для самостоятельной работы

Напишите программу, которая выводит ваше имя, возраст и название изучаемого языка программирования.', NULL, 1)
    RETURNING id INTO lesson1;

    INSERT INTO lessons (course_id, title, content, image_path, position)
    VALUES (course_key, 'Переменные и типы данных', 'Переменная – это имя, которое используется для обращения к объекту в памяти программы.

В Python для создания переменной достаточно указать её имя и присвоить значение с помощью оператора «=».

Пример:

name = "Анна"
age = 20
height = 1.68
is_student = True

Основные типы данных

1. int – целые числа.

Пример:
age = 20

2. float – вещественные числа.

Пример:
price = 149.99

3. str – строки, предназначенные для хранения текстовой информации.

Пример:
name = "Анна"

4. bool – логический тип данных, принимающий значения True или False.

Пример:
is_student = True

Определение типа данных

Для определения типа объекта используется встроенная функция type().

Пример:

number = 15
print(type(number))

Результат выполнения:

<class ''int''>

Преобразование типов данных

Python предоставляет встроенные функции для преобразования типов:

int() – преобразование в целое число;
float() – преобразование в вещественное число;
str() – преобразование в строку;
bool() – преобразование в логическое значение.

Задание для самостоятельной работы

Создайте четыре переменные, содержащие ваше имя, возраст, рост и информацию о том, являетесь ли вы студентом. Выведите значения переменных и их типы с помощью функций print() и type().', '1eb1d7a56d2646e2b73c43a8ddd0ea7a.png', 2)
    RETURNING id INTO lesson2;

    INSERT INTO quizzes (course_id, title, passing_score)
    VALUES (course_key, 'Основы Python: проверка знаний', 80)
    RETURNING id INTO quiz_key;

    INSERT INTO questions (quiz_id, question_text, position, lesson_id)
    VALUES (quiz_key, 'Какая функция используется для вывода информации на экран в Python?', 1, lesson1)
    RETURNING id INTO question_key;

    INSERT INTO answers (question_id, answer_text, is_correct, position) VALUES
        (question_key, 'input()', false, 1),
        (question_key, 'print()', true, 2),
        (question_key, 'type()', false, 3),
        (question_key, 'str()', false, 4);

    INSERT INTO questions (quiz_id, question_text, position, lesson_id)
    VALUES (quiz_key, 'Какой тип данных используется для хранения целых чисел?', 2, lesson2)
    RETURNING id INTO question_key;

    INSERT INTO answers (question_id, answer_text, is_correct, position) VALUES
        (question_key, 'float', false, 1),
        (question_key, 'bool', false, 2),
        (question_key, 'int', true, 3),
        (question_key, 'str', false, 4);

    INSERT INTO questions (quiz_id, question_text, position, lesson_id)
    VALUES (quiz_key, 'Какой тип данных имеет значение 3.14?', 3, lesson2)
    RETURNING id INTO question_key;

    INSERT INTO answers (question_id, answer_text, is_correct, position) VALUES
        (question_key, 'float', true, 1),
        (question_key, 'int', false, 2),
        (question_key, 'str', false, 3),
        (question_key, 'bool', false, 4);

    INSERT INTO questions (quiz_id, question_text, position, lesson_id)
    VALUES (quiz_key, 'Какой оператор используется для присваивания значения переменной?', 4, lesson2)
    RETURNING id INTO question_key;

    INSERT INTO answers (question_id, answer_text, is_correct, position) VALUES
        (question_key, '==', false, 1),
        (question_key, '!=', false, 2),
        (question_key, '>=', false, 3),
        (question_key, '=', true, 4);

    INSERT INTO questions (quiz_id, question_text, position, lesson_id)
    VALUES (quiz_key, 'Какой результат выведет команда print(type(True))?', 5, lesson2)
    RETURNING id INTO question_key;

    INSERT INTO answers (question_id, answer_text, is_correct, position) VALUES
        (question_key, '<class ''int''>', false, 1),
        (question_key, '<class ''bool''>', true, 2),
        (question_key, '<class ''str''>', false, 3),
        (question_key, '<class ''float''>', false, 4);
END;
$demo$;