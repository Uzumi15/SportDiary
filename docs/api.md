
# Документация API SportDiary

## 1. Общая информация

Данный документ описывает программный интерфейс
ядра приложения SportDiary.

API предназначен для взаимодействия между
графическим интерфейсом, бизнес-логикой,
модулями статистики и вспомогательными компонентами.

В проекте используется внутренний Python API.
HTTP-сервер и REST API не предусмотрены.

## 2. Подключение сервисов

Перед использованием сервисов необходимо
инициализировать базу данных.

```python
from app.database.connection import initialize_database
from app.services import ExerciseService, WorkoutService

initialize_database()

exercise_service = ExerciseService()
workout_service = WorkoutService()
```

При обычном запуске приложения через main.py
инициализация выполняется автоматически.

## 3. Модели данных

Все модели реализованы с использованием dataclasses.

### 3.1. Exercise

Модель упражнения из каталога.

| Поле    | Тип          | Значение по умолчанию |
| ----------- | --------------- | ---------------------------------------- |
| name        | str             | Обязательное                 |
| category    | str             | Обязательное                 |
| description | str             | ""                                       |
| id          | int или None | None                                     |

Импорт:

```python
from app.models import Exercise
```

### 3.2. Workout

Модель тренировки.

| Поле | Тип          | Значение по умолчанию |
| -------- | --------------- | ---------------------------------------- |
| title    | str             | Обязательное                 |
| date     | str             | Обязательное                 |
| notes    | str             | ""                                       |
| id       | int или None | None                                     |

Импорт:

```python
from app.models import Workout
```

Дата хранится в формате YYYY-MM-DD.

### 3.3. WorkoutExercise

Модель записи упражнения внутри тренировки.

| Поле    | Тип            | Значение по умолчанию |
| ----------- | ----------------- | ---------------------------------------- |
| workout_id  | int               | Обязательное                 |
| exercise_id | int               | Обязательное                 |
| sets        | int или None   | None                                     |
| reps        | int или None   | None                                     |
| duration    | int или None   | None                                     |
| weight      | float или None | None                                     |
| id          | int или None   | None                                     |

Импорт:

```python
from app.models import WorkoutExercise
```

Продолжительность хранится в секундах.
Вес оборудования хранится в килограммах.

Идентификаторы новых объектов назначаются
базой данных при сохранении.

## 4. ExerciseService

Расположение: app/services/exercise_service.py

Сервис предназначен для управления
каталогом упражнений.

### 4.1. create_exercise

Создание упражнения.

```python
create_exercise(
    name: str,
    category: str,
    description: str = "",
) -> Exercise
```

Параметры:

- name — название упражнения;
- category — категория;
- description — дополнительное описание.

Возвращает объект Exercise с назначенным ID.

Исключение ValueError возникает при пустом
названии, пустой категории, дубликате
или нарушении ограничений базы данных.

### 4.2. get_exercise

Получение упражнения по идентификатору.

```python
get_exercise(exercise_id: int) -> Exercise
```

Возвращает объект Exercise.

Если упражнение не найдено,
возникает ValueError.

### 4.3. get_all_exercises

Получение полного каталога упражнений.

```python
get_all_exercises() -> list[Exercise]
```

Возвращает список упражнений,
отсортированный по названию средствами SQLite.

Если каталог пуст, возвращается пустой список.

### 4.4. update_exercise

Редактирование упражнения.

```python
update_exercise(
    exercise_id: int,
    name: str,
    category: str,
    description: str = "",
) -> Exercise
```

Возвращает обновлённый объект Exercise.

Проверяет существование упражнения,
корректность данных и отсутствие дубликатов.

Если description не передан,
предыдущее описание заменяется пустой строкой.

### 4.5. delete_exercise

Удаление упражнения.

```python
delete_exercise(exercise_id: int) -> bool
```

Возвращает True при успешном удалении.

Удаление запрещено, если упражнение
используется в истории тренировок.

Если упражнение не найдено или используется
в тренировках, возникает ValueError.

### 4.6. search_exercises

Поиск упражнений.

```python
search_exercises(query: str) -> list[Exercise]
```

Поиск выполняется по следующим полям:

- название;
- категория;
- описание.

Регистр символов не учитывается.

Пустой запрос возвращает весь каталог.

### 4.7. get_by_category

Фильтрация упражнений по категории.

```python
get_by_category(category: str) -> list[Exercise]
```

Возвращает упражнения указанной категории.

Используется точное сравнение категории
без учёта регистра.

## 5. WorkoutService

Расположение: app/services/workout_service.py

Сервис предназначен для управления тренировками,
историей и связанными записями упражнений.

### 5.1. create_workout

Создание тренировки.

```python
create_workout(
    title: str,
    workout_date: str,
    notes: str = "",
) -> Workout
```

Параметры:

- title — название тренировки;
- workout_date — дата в формате YYYY-MM-DD;
- notes — дополнительные заметки.

Возвращает объект Workout с назначенным ID.

При пустом названии или некорректной дате
возникает ValueError.

### 5.2. get_workout

Получение тренировки по идентификатору.

```python
get_workout(workout_id: int) -> Workout
```

Если тренировка не найдена,
возникает ValueError.

### 5.3. get_all_workouts

Получение истории тренировок.

```python
get_all_workouts() -> list[Workout]
```

Возвращает список тренировок.

Сортировка выполняется по дате и ID
в порядке убывания.

### 5.4. update_workout

Редактирование тренировки.

```python
update_workout(
    workout_id: int,
    title: str,
    workout_date: str,
    notes: str = "",
) -> Workout
```

Возвращает обновлённый объект Workout.

При отсутствии тренировки или некорректных
данных возникает ValueError.

Если notes не передан,
предыдущие заметки заменяются пустой строкой.

### 5.5. delete_workout

Удаление тренировки.

```python
delete_workout(workout_id: int) -> bool
```

Возвращает True при успешном удалении.

Связанные записи упражнений
удаляются автоматически.

Если тренировка не найдена,
возникает ValueError.

### 5.6. search_workouts

Поиск тренировок.

```python
search_workouts(query: str) -> list[Workout]
```

Поиск выполняется по названию и заметкам.

Регистр символов не учитывается.

Пустой запрос возвращает всю историю.

### 5.7. filter_by_date

Фильтрация тренировок по периоду.

```python
filter_by_date(
    start_date: str,
    end_date: str,
) -> list[Workout]
```

Обе даты передаются в формате YYYY-MM-DD.

Начальная и конечная даты включаются
в результаты поиска.

При некорректной дате или неправильном
порядке дат возникает ValueError.

### 5.8. filter_by_category

Фильтрация тренировок по категории упражнений.

```python
filter_by_category(
    category: str,
) -> list[Workout]
```

Возвращает тренировки, содержащие
хотя бы одно упражнение указанной категории.

Регистр символов не учитывается.

### 5.9. add_exercise

Добавление упражнения в тренировку.

```python
add_exercise(
    workout_id: int,
    exercise_id: int,
    sets: int | None = None,
    reps: int | None = None,
    duration: int | None = None,
    weight: float | None = None,
) -> WorkoutExercise
```

Параметры:

- workout_id — ID существующей тренировки;
- exercise_id — ID упражнения из каталога;
- sets — количество подходов;
- reps — количество повторений;
- duration — продолжительность в секундах;
- weight — вес оборудования в килограммах.

Возвращает объект WorkoutExercise
с назначенным идентификатором.

Все показатели являются необязательными.

При некорректных данных или отсутствии
связанных объектов возникает ValueError.

### 5.10. get_workout_exercises

Получение записей упражнений тренировки.

```python
get_workout_exercises(
    workout_id: int,
) -> list[WorkoutExercise]
```

Возвращает список связанных записей,
отсортированный по ID.

Если тренировка существует, но не содержит
упражнений, возвращается пустой список.

Если тренировка не найдена,
возникает ValueError.

### 5.11. update_workout_exercise

Редактирование показателей записи упражнения.

```python
update_workout_exercise(
    item_id: int,
    sets: int | None = None,
    reps: int | None = None,
    duration: int | None = None,
    weight: float | None = None,
) -> WorkoutExercise
```

Параметр item_id — идентификатор записи
из таблицы workout_exercises.

Он не является идентификатором упражнения
из каталога.

Метод полностью заменяет показатели записи.

Если какой-либо показатель не передан,
его значение устанавливается в None.

При отсутствии записи или некорректных
показателях возникает ValueError.

### 5.12. remove_exercise

Удаление записи упражнения из тренировки.

```python
remove_exercise(item_id: int) -> bool
```

Возвращает True при успешном удалении.

Упражнение из общего каталога не удаляется.

Если запись не найдена,
возникает ValueError.

## 6. Правила валидации

| Поле                              | Правило                                                         |
| ------------------------------------- | ---------------------------------------------------------------------- |
| Название упражнения | Не может быть пустым                                  |
| Категория                    | Не может быть пустой                                  |
| Название тренировки | Не может быть пустым                                  |
| Дата                              | Корректная дата YYYY-MM-DD                               |
| sets                                  | Положительное целое число или None           |
| reps                                  | Положительное целое число или None           |
| duration                              | Положительное целое число или None           |
| weight                                | Конечное неотрицательное число или None |

Названия упражнений проверяются
на уникальность без учёта регистра.

Значения True и False не принимаются
в качестве числовых показателей.

## 7. Обработка исключений

Сервисы используют ValueError для сообщения
об ошибках входных данных и отсутствующих объектах.

Пример обработки ошибки:

```python
try:
    exercise = exercise_service.get_exercise(1)
except ValueError as error:
    print(str(error))
```

Ошибки файловой системы и некоторые ошибки SQLite
могут передаваться вызывающему коду напрямую.

Графический интерфейс должен обрабатывать
ошибки и отображать понятные сообщения.

## 8. Интеграция с PySide6

Пример обработки ошибки в интерфейсе:

```python
from PySide6.QtWidgets import QMessageBox
from app.services import ExerciseService

service = ExerciseService()

try:
    service.create_exercise(
        name="Тестовое упражнение",
        category="Тест",
    )
except ValueError as error:
    QMessageBox.warning(
        None,
        "Ошибка",
        str(error),
    )
```

Пример должен выполняться после создания
экземпляра QApplication.

В реальном интерфейсе вместо None
следует передавать родительское окно.

## 9. Получение данных для статистики

Для получения истории используются:

```python
workouts = workout_service.get_all_workouts()

for workout in workouts:
    items = workout_service.get_workout_exercises(workout.id)

    for item in items:
        exercise = exercise_service.get_exercise(item.exercise_id)

        print(
            workout.date,
            exercise.name,
            item.duration,
        )
```

Модуль StatisticsService разрабатывается отдельно.

Он должен учитывать возможность отсутствия
необязательных показателей (None).

## 10. Получение данных для CSV

Модуль экспорта может использовать
следующие методы:

- WorkoutService.get_all_workouts();
- WorkoutService.get_workout_exercises();
- ExerciseService.get_exercise().

Рекомендуемые столбцы CSV:

- workout_id;
- workout_title;
- workout_date;
- exercise_name;
- category;
- sets;
- reps;
- duration;
- weight.

Реализация CSV-экспорта не входит
в текущую версию ядра.

## 11. Принципы использования API

1. Не выполнять SQL-запросы напрямую из UI.
2. Использовать публичные методы сервисов.
3. Не изменять внутренние методы без согласования.
4. Обрабатывать исключения.
5. Учитывать необязательные значения None.
6. Не путать идентификаторы разных моделей.
7. Согласовывать изменения API с командой.
8. Обновлять документацию при изменении методов.

## 12. Текущее состояние API

| Компонент         | Статус           |
| -------------------------- | ---------------------- |
| ExerciseService            | Реализован   |
| WorkoutService             | Реализован   |
| StatisticsService          | Планируется |
| CSV Export                 | Планируется |
| Validators                 | Планируется |
| Полноценный GUI | Планируется |

Реализованные сервисы прошли ручные
интеграционные проверки.

Автоматические тесты разрабатываются отдельно.

## 13. Связанная документация

- [Архитектура приложения](architecture.md)
- [Документация базы данных](database.md)
- [Правила разработки](../CONTRIBUTING.md)

---

Ответственный за API: Левин Даниэль

Версия API: 0.1.0

Версия документа: 1.0

Дата создания: 17.12.2026
