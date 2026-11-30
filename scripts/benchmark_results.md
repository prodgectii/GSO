# Отчёт о тестировании ГСО-ассистента

Дата: 2026-11-11T04:09:49+05:00
Всего вопросов: 20
Успешных HTTP-запросов: 20
Ошибок HTTP/API: 0

> Успешный HTTP-ответ не гарантирует правильность результата. Числа и содержание ответов необходимо сверить с данными БД.

## 1. Покажи 5 объектов с наибольшим отставанием по финансированию

Категория: финансирование
HTTP: 200
Время: 61.9 сек.
Успешный запрос: Да

**Ответ ассистента:**

5 объектов с наибольшим отставанием по финансированию:

1. Школа №1 Академический, Екатеринбург ГО - отставание 3 185 000 000 руб.
2. Уральский Трубник, Первоуральск МО - отставание 3 141 000 000 руб.
3. Терапия В.Пышма, Верхняя Пышма ГО - отставание 3 107 000 000 руб.
4. Школа №3 Солнечный, Екатеринбург ГО - отставание 3 036 000 000 руб.
5. Велодорожка В.Пышма, Верхняя Пышма ГО - отставание 2 595 000 000 руб.

**SQL:**

```sql
SELECT object_name, municipality, financing_plan - financing_fact AS financing_shortfall FROM public.construction_objects WHERE NOT financing_plan IS NULL AND NOT financing_fact IS NULL ORDER BY financing_shortfall DESC LIMIT 5
```

Количество строк: 5

**Результат SQL:**

```json
[
  {
    "object_name": "Школа №\n1 Академический",
    "municipality": "Екатеринбург ГО",
    "financing_shortfall": 3185000000
  },
  {
    "object_name": "Уральский Трубник",
    "municipality": "Первоуральск МО",
    "financing_shortfall": 3141000000
  },
  {
    "object_name": "Терапия В.Пышма",
    "municipality": "Верхняя Пышма ГО",
    "financing_shortfall": 3107000000
  },
  {
    "object_name": "Школа № 3 Солнечный",
    "municipality": "Екатеринбург ГО",
    "financing_shortfall": 3036000000
  },
  {
    "object_name": "Велодорожка В. Пышма",
    "municipality": "Верхняя Пышма ГО",
    "financing_shortfall": 2595000000
  }
]
```

## 2. Какова общая сумма плана финансирования?

Категория: финансирование
HTTP: 200
Время: 11.68 сек.
Успешный запрос: Да

**Ответ ассистента:**

Результат расчёта: 35 794 000 000 рублей. Сумма получена непосредственно из данных PostgreSQL.

**SQL:**

```sql
SELECT SUM(financing_plan) AS total_financing_plan FROM public.construction_objects WHERE NOT financing_plan IS NULL LIMIT 101
```

Количество строк: 1

**Результат SQL:**

```json
[
  {
    "total_financing_plan": 35794000000
  }
]
```

## 3. Какова общая сумма фактического финансирования?

Категория: финансирование
HTTP: 200
Время: 9.59 сек.
Успешный запрос: Да

**Ответ ассистента:**

Результат расчёта: 11 005 000 000 рублей. Сумма получена непосредственно из данных PostgreSQL.

**SQL:**

```sql
SELECT SUM(financing_fact) AS total_financing_fact FROM public.construction_objects WHERE NOT financing_fact IS NULL LIMIT 101
```

Количество строк: 1

**Результат SQL:**

```json
[
  {
    "total_financing_fact": 11005000000
  }
]
```

## 4. Сколько объектов имеют факт финансирования ниже плана?

Категория: финансирование
HTTP: 200
Время: 6.57 сек.
Успешный запрос: Да

**Ответ ассистента:**

По вашему запросу найдено 21.

**SQL:**

```sql
SELECT COUNT(*) AS object_count FROM public.construction_objects WHERE NOT financing_plan IS NULL AND NOT financing_fact IS NULL AND financing_fact < financing_plan LIMIT 101
```

Количество строк: 1

**Результат SQL:**

```json
[
  {
    "object_count": 21
  }
]
```

## 5. Покажи 10 объектов с самым большим фактическим финансированием

Категория: финансирование
HTTP: 200
Время: 42.41 сек.
Успешный запрос: Да

**Ответ ассистента:**

Вот 10 объектов с самым большим фактическим финансированием:

1. Терапия В.Пышма, Верхняя Пышма ГО - 2109000000 руб.
2. Школа № 22 В.Пышма, Верхняя Пышма ГО - 1697000000 руб.
3. Гимназия Арт-Этюд, Екатеринбург ГО - 1404000000 руб.
4. Уральский Трубник, Первоуральск МО - 957000000 руб.
5. Школа № 1 В. Пышма, Верхняя Пышма ГО - 892000000 руб.
6. Школа Сосьва, Сосьвинский МО - 808000000 руб.
7. Манеж Каменск-Уральский, Каменск-Уральский ГО - 595000000 руб.
8. Школа № 16 В.Пышма, Верхняя Пышма ГО - 528000000 руб.
9. ДОУ Солнечный, Екатеринбург ГО - 426000000 руб.
10. Пож. депо Сосьва, Сосьвинский МО - 273000000 руб.

**SQL:**

```sql
SELECT object_name, municipality, financing_fact FROM public.construction_objects WHERE NOT financing_fact IS NULL ORDER BY financing_fact DESC LIMIT 10
```

Количество строк: 10

**Результат SQL:**

```json
[
  {
    "object_name": "Терапия В.Пышма",
    "municipality": "Верхняя Пышма ГО",
    "financing_fact": 2109000000
  },
  {
    "object_name": "Школа № 22 В.Пышма",
    "municipality": "Верхняя Пышма ГО",
    "financing_fact": 1697000000
  },
  {
    "object_name": "Гимназия Арт-Этюд",
    "municipality": "Екатеринбург ГО",
    "financing_fact": 1404000000
  },
  {
    "object_name": "Уральский Трубник",
    "municipality": "Первоуральск МО",
    "financing_fact": 957000000
  },
  {
    "object_name": "Школа № 1 В. Пышма",
    "municipality": "Верхняя Пышма ГО",
    "financing_fact": 892000000
  },
  {
    "object_name": "Школа Сосьва",
    "municipality": "Сосьвинский МО",
    "financing_fact": 808000000
  },
  {
    "object_name": "Манеж Каменск-Уральский",
    "municipality": "Каменск-Уральский ГО",
    "financing_fact": 595000000
  },
  {
    "object_name": "Школа № 16 В.Пышма",
    "municipality": "Верхняя Пышма ГО",
    "financing_fact": 528000000
  },
  {
    "object_name": "ДОУ Солнечный",
    "municipality": "Екатеринбург ГО",
    "financing_fact": 426000000
  },
  {
    "object_name": "Пож. депо Сосьва",
    "municipality": "Сосьвинский МО",
    "financing_fact": 273000000
  }
]
```

## 6. Какие объекты в Верхней Пышме имеют отклонение по срокам более 30 дней?

Категория: сроки
HTTP: 200
Время: 18.33 сек.
Успешный запрос: Да

**Ответ ассистента:**

В Верхней Пышме есть два объекта с отклонением по срокам более 30 дней:

1. Школа № 1 В. Пышма - отклонение 388 дней.
2. Школа № 16 В. Пышма - отклонение 222 дня.

**SQL:**

```sql
SELECT object_name, municipality, deadline_deviation_days FROM public.construction_objects WHERE municipality ILIKE '%Верхняя Пышма%' AND deadline_deviation_days > 30 ORDER BY deadline_deviation_days DESC LIMIT 101
```

Количество строк: 2

**Результат SQL:**

```json
[
  {
    "object_name": "Школа № 1 В. Пышма",
    "municipality": "Верхняя Пышма ГО",
    "deadline_deviation_days": 388
  },
  {
    "object_name": "Школа № 16 В.Пышма",
    "municipality": "Верхняя Пышма ГО",
    "deadline_deviation_days": 222
  }
]
```

## 7. Покажи 5 объектов с наибольшим опозданием по срокам

Категория: сроки
HTTP: 200
Время: 20.58 сек.
Успешный запрос: Да

**Ответ ассистента:**

Вот 5 объектов с наибольшим опозданием по срокам:

1. Школа № 1 В. Пышма, Верхняя Пышма ГО - опоздание 388 дней
2. Пож. депо Сосьва, Сосьвинский МО - опоздание 365 дней
3. Школа № 16 В. Пышма, Верхняя Пышма ГО - опоздание 222 дня
4. Школа Сосьва, Сосьвинский МО - опоздание 92 дня

Данные не обрезаны.

**SQL:**

```sql
SELECT object_name, municipality, deadline_deviation_days FROM public.construction_objects WHERE deadline_deviation_days > 0 ORDER BY deadline_deviation_days DESC LIMIT 5
```

Количество строк: 4

**Результат SQL:**

```json
[
  {
    "object_name": "Школа № 1 В. Пышма",
    "municipality": "Верхняя Пышма ГО",
    "deadline_deviation_days": 388
  },
  {
    "object_name": "Пож. депо Сосьва",
    "municipality": "Сосьвинский МО",
    "deadline_deviation_days": 365
  },
  {
    "object_name": "Школа № 16 В.Пышма",
    "municipality": "Верхняя Пышма ГО",
    "deadline_deviation_days": 222
  },
  {
    "object_name": "Школа Сосьва",
    "municipality": "Сосьвинский МО",
    "deadline_deviation_days": 92
  }
]
```

## 8. Сколько объектов имеют прогнозируемый срок позже договорного?

Категория: сроки
HTTP: 200
Время: 6.94 сек.
Успешный запрос: Да

**Ответ ассистента:**

По вашему запросу найдено 4.

**SQL:**

```sql
SELECT COUNT(*) AS object_count FROM public.construction_objects WHERE forecast_end_date > contract_end_date LIMIT 101
```

Количество строк: 1

**Результат SQL:**

```json
[
  {
    "object_count": 4
  }
]
```

## 9. Какие объекты планируют завершить в 2027 году?

Категория: сроки
HTTP: 200
Время: 51.03 сек.
Успешный запрос: Да

**Ответ ассистента:**

В 2027 году планируют завершить следующие объекты:

1. ДОУ Камчатская, Екатеринбург ГО, завершится 10 августа 2027 года.
2. Уральский Трубник, Первоуральск МО, завершится 30 августа 2027 года.
3. Манеж Каменск-Уральский, Каменск-Уральский ГО, завершится 30 марта 2027 года.
4. ДОУ Приречный, Нижний Тагил МО, завершится 15 апреля 2027 года.
5. ДОУ Фрунзе, Нижний Тагил МО, завершится 16 марта 2027 года.
6. Школа № 22 В.Пышма, Верхняя Пышма ГО, завершится 28 февраля 2027 года.
7. ФОК Дегтярск, Дегтярск МО, завершится 1 декабря 2027 года.
8. ФОК Камышлов, Камышловский ГО, завершится 30 июня 2027 года.
9. КДЦ Гари, Гаринский МО, завершится 30 июня 2027 года.
10. ДОУ Патруши, Сысертский МО, завершится 30 июня 2027 года.
11. ДОУ Солнечный, Екатеринбург ГО, завершится 30 июня 2027 года.

Всего найдено 11 объектов.

**SQL:**

```sql
SELECT object_name, municipality, contract_end_date FROM public.construction_objects WHERE contract_end_date >= CAST('2027-01-01' AS DATE) AND contract_end_date < CAST('2028-01-01' AS DATE) LIMIT 101
```

Количество строк: 11

**Результат SQL:**

```json
[
  {
    "object_name": "ДОУ Камчатская",
    "municipality": "Екатеринбург ГО",
    "contract_end_date": "2027-08-10"
  },
  {
    "object_name": "Уральский Трубник",
    "municipality": "Первоуральск МО",
    "contract_end_date": "2027-08-30"
  },
  {
    "object_name": "Манеж Каменск-Уральский",
    "municipality": "Каменск-Уральский ГО",
    "contract_end_date": "2027-03-30"
  },
  {
    "object_name": "ДОУ Приречный",
    "municipality": "Нижний Тагил МО",
    "contract_end_date": "2027-04-15"
  },
  {
    "object_name": "ДОУ Фрунзе",
    "municipality": "Нижний Тагил МО",
    "contract_end_date": "2027-03-16"
  },
  {
    "object_name": "Школа № 22 В.Пышма",
    "municipality": "Верхняя Пышма ГО",
    "contract_end_date": "2027-02-28"
  },
  {
    "object_name": "ФОК Дегтярск",
    "municipality": "Дегтярск МО",
    "contract_end_date": "2027-12-01"
  },
  {
    "object_name": "ФОК Камышлов",
    "municipality": "Камышловский ГО",
    "contract_end_date": "2027-06-30"
  },
  {
    "object_name": "КДЦ Гари",
    "municipality": "Гаринский МО",
    "contract_end_date": "2027-06-30"
  },
  {
    "object_name": "ДОУ Патруши",
    "municipality": "Сысертский МО",
    "contract_end_date": "2027-06-30"
  },
  {
    "object_name": "ДОУ Солнечный",
    "municipality": "Екатеринбург ГО",
    "contract_end_date": "2027-06-30"
  }
]
```

## 10. Какие объекты идут без отклонения по срокам?

Категория: сроки
HTTP: 200
Время: 40.2 сек.
Успешный запрос: Да

**Ответ ассистента:**

Объекты, идущие без отклонения по срокам:

1. ДОУ Камчатская, Екатеринбург ГО
2. Терапия В.Пышма, Верхняя Пышма ГО
3. Уральский Трубник, Первоуральск МО
4. Школа № 1 Академический, Екатеринбург ГО
5. Школа № 3 Солнечный, Екатеринбург ГО
6. Манеж Каменск-Уральский, Каменск-Уральский ГО
7. Велодорожка В. Пышма, Верхняя Пышма ГО
8. ФОК Дегтярск, Дегтярск МО
9. ФОК Камышлов, Камышловский ГО
10. КДЦ Гари, Гаринский МО
11. Школа Петрокаменское, Горноуральский МО
12. ДОУ Патруши, Сысертский МО
13. ДОУ Солнечный, Екатеринбург ГО

Всего найдено 13 объектов без отклонения по срокам.

**SQL:**

```sql
SELECT object_name, municipality, deadline_deviation_days FROM public.construction_objects WHERE deadline_deviation_days = 0 LIMIT 101
```

Количество строк: 13

**Результат SQL:**

```json
[
  {
    "object_name": "ДОУ Камчатская",
    "municipality": "Екатеринбург ГО",
    "deadline_deviation_days": 0
  },
  {
    "object_name": "Терапия В.Пышма",
    "municipality": "Верхняя Пышма ГО",
    "deadline_deviation_days": 0
  },
  {
    "object_name": "Уральский Трубник",
    "municipality": "Первоуральск МО",
    "deadline_deviation_days": 0
  },
  {
    "object_name": "Школа №\n1 Академический",
    "municipality": "Екатеринбург ГО",
    "deadline_deviation_days": 0
  },
  {
    "object_name": "Школа № 3 Солнечный",
    "municipality": "Екатеринбург ГО",
    "deadline_deviation_days": 0
  },
  {
    "object_name": "Манеж Каменск-Уральский",
    "municipality": "Каменск-Уральский ГО",
    "deadline_deviation_days": 0
  },
  {
    "object_name": "Велодорожка В. Пышма",
    "municipality": "Верхняя Пышма ГО",
    "deadline_deviation_days": 0
  },
  {
    "object_name": "ФОК Дегтярск",
    "municipality": "Дегтярск МО",
    "deadline_deviation_days": 0
  },
  {
    "object_name": "ФОК Камышлов",
    "municipality": "Камышловский ГО",
    "deadline_deviation_days": 0
  },
  {
    "object_name": "КДЦ Гари",
    "municipality": "Гаринский МО",
    "deadline_deviation_days": 0
  },
  {
    "object_name": "Школа Петрокаменское",
    "municipality": "Горноуральский МО",
    "deadline_deviation_days": 0
  },
  {
    "object_name": "ДОУ Патруши",
    "municipality": "Сысертский МО",
    "deadline_deviation_days": 0
  },
  {
    "object_name": "ДОУ Солнечный",
    "municipality": "Екатеринбург ГО",
    "deadline_deviation_days": 0
  }
]
```

## 11. Сколько объектов имеют статус Хорошо?

Категория: статусы
HTTP: 200
Время: 9.62 сек.
Успешный запрос: Да

**Ответ ассистента:**

По вашему запросу найдено 18.

**SQL:**

```sql
SELECT COUNT(*) AS object_count FROM public.construction_objects WHERE status = 'Хорошо' LIMIT 101
```

Количество строк: 1

**Результат SQL:**

```json
[
  {
    "object_count": 18
  }
]
```

## 12. Покажи объекты со статусом Плохо.

Категория: статусы
HTTP: 200
Время: 13.97 сек.
Успешный запрос: Да

**Ответ ассистента:**

Объекты со статусом "Плохо":

1. Школа № 1 В. Пышма, Верхняя Пышма ГО
2. Школа № 16 В.Пышма, Верхняя Пышма ГО

Показаны все найденные объекты, так как количество строк не ограничено (truncated=false).

**SQL:**

```sql
SELECT object_name, municipality, status FROM public.construction_objects WHERE status = 'Плохо' LIMIT 101
```

Количество строк: 2

**Результат SQL:**

```json
[
  {
    "object_name": "Школа № 1 В. Пышма",
    "municipality": "Верхняя Пышма ГО",
    "status": "Плохо"
  },
  {
    "object_name": "Школа № 16 В.Пышма",
    "municipality": "Верхняя Пышма ГО",
    "status": "Плохо"
  }
]
```

## 13. Сколько объектов имеют статус В графике?

Категория: статусы
HTTP: 200
Время: 7.58 сек.
Успешный запрос: Да

**Ответ ассистента:**

По вашему запросу найдено 0.

**SQL:**

```sql
SELECT COUNT(*) AS object_count FROM public.construction_objects WHERE status = 'В графике' LIMIT 101
```

Количество строк: 1

**Результат SQL:**

```json
[
  {
    "object_count": 0
  }
]
```

## 14. Сколько объектов в каждом статусе?

Категория: статусы
HTTP: 200
Время: 8.66 сек.
Успешный запрос: Да

**Ответ ассистента:**

В каждом статусе объектов распределены следующим образом:
- Плохо: 2 объекта
- Средне: 1 объект
- Хорошо: 18 объектов

**SQL:**

```sql
SELECT status, COUNT(*) AS object_count FROM public.construction_objects GROUP BY status LIMIT 101
```

Количество строк: 3

**Результат SQL:**

```json
[
  {
    "status": "Плохо",
    "object_count": 2
  },
  {
    "status": "Средне",
    "object_count": 1
  },
  {
    "status": "Хорошо",
    "object_count": 18
  }
]
```

## 15. Сколько объектов в Сосьвинском МО?

Категория: муниципалитеты
HTTP: 200
Время: 7.11 сек.
Успешный запрос: Да

**Ответ ассистента:**

По вашему запросу найдено 2.

**SQL:**

```sql
SELECT COUNT(*) AS object_count FROM public.construction_objects WHERE municipality ILIKE '%Сосьвинск%' LIMIT 101
```

Количество строк: 1

**Результат SQL:**

```json
[
  {
    "object_count": 2
  }
]
```

## 16. Покажи объекты образования в Екатеринбурге

Категория: муниципалитеты
HTTP: 200
Время: 18.22 сек.
Успешный запрос: Да

**Ответ ассистента:**

В Екатеринбурге найдены следующие объекты образования:

1. ДОУ Камчатская
2. Школа №1 Академический
3. Школа №3 Солнечный
4. Гимназия Арт-Этюд
5. ДОУ Солнечный

Всего показано 5 объектов из найденных.

**SQL:**

```sql
SELECT object_name, municipality, sector FROM public.construction_objects WHERE municipality ILIKE '%Екатеринбург%' AND sector ILIKE '%образован%' LIMIT 101
```

Количество строк: 5

**Результат SQL:**

```json
[
  {
    "object_name": "ДОУ Камчатская",
    "municipality": "Екатеринбург ГО",
    "sector": "Образование"
  },
  {
    "object_name": "Школа №\n1 Академический",
    "municipality": "Екатеринбург ГО",
    "sector": "Образование"
  },
  {
    "object_name": "Школа № 3 Солнечный",
    "municipality": "Екатеринбург ГО",
    "sector": "Образование"
  },
  {
    "object_name": "Гимназия Арт-Этюд",
    "municipality": "Екатеринбург ГО",
    "sector": "Образование"
  },
  {
    "object_name": "ДОУ Солнечный",
    "municipality": "Екатеринбург ГО",
    "sector": "Образование"
  }
]
```

## 17. Сколько объектов в каждом муниципалитете?

Категория: муниципалитеты
HTTP: 200
Время: 28.28 сек.
Успешный запрос: Да

**Ответ ассистента:**

В каждом муниципалитете количество объектов следующее:

- Сысертский МО: 1 объект
- Екатеринбург ГО: 5 объектов
- Гаринский МО: 1 объект
- Верхняя Пышма ГО: 5 объектов
- Каменск-Уральский ГО: 1 объект
- Первоуральск МО: 1 объект
- Дегтярск МО: 1 объект
- Горноуральский МО: 1 объект
- Камышловский ГО: 1 объект
- Сосьвинский МО: 2 объекта
- Нижний Тагил МО: 2 объекта

Данные не обрезаны, показаны все муниципалитеты с объектами.

**SQL:**

```sql
SELECT municipality, COUNT(*) AS object_count FROM public.construction_objects GROUP BY municipality LIMIT 101
```

Количество строк: 11

**Результат SQL:**

```json
[
  {
    "municipality": "Сысертский МО",
    "object_count": 1
  },
  {
    "municipality": "Екатеринбург ГО",
    "object_count": 5
  },
  {
    "municipality": "Гаринский МО",
    "object_count": 1
  },
  {
    "municipality": "Верхняя Пышма ГО",
    "object_count": 5
  },
  {
    "municipality": "Каменск-Уральский ГО",
    "object_count": 1
  },
  {
    "municipality": "Первоуральск МО",
    "object_count": 1
  },
  {
    "municipality": "Дегтярск МО",
    "object_count": 1
  },
  {
    "municipality": "Горноуральский МО",
    "object_count": 1
  },
  {
    "municipality": "Камышловский ГО",
    "object_count": 1
  },
  {
    "municipality": "Сосьвинский МО",
    "object_count": 2
  },
  {
    "municipality": "Нижний Тагил МО",
    "object_count": 2
  }
]
```

## 18. Покажи 5 объектов с самым большим планом финансирования

Категория: топ-N
HTTP: 200
Время: 31.82 сек.
Успешный запрос: Да

**Ответ ассистента:**

Вот 5 объектов с самым большим планом финансирования:

1. Терапия В.Пышма (Верхняя Пышма ГО) - 5 216 000 000 руб.
2. Уральский Трубник (Первоуральск МО) - 4 098 000 000 руб.
3. Школа №1 Академический (Екатеринбург ГО) - 3 246 000 000 руб.
4. Школа №3 Солнечный (Екатеринбург ГО) - 3 127 000 000 руб.
5. Гимназия Арт-Этюд (Екатеринбург ГО) - 3 121 000 000 руб.

**SQL:**

```sql
SELECT object_name, municipality, financing_plan FROM public.construction_objects WHERE NOT financing_plan IS NULL ORDER BY financing_plan DESC LIMIT 5
```

Количество строк: 5

**Результат SQL:**

```json
[
  {
    "object_name": "Терапия В.Пышма",
    "municipality": "Верхняя Пышма ГО",
    "financing_plan": 5216000000
  },
  {
    "object_name": "Уральский Трубник",
    "municipality": "Первоуральск МО",
    "financing_plan": 4098000000
  },
  {
    "object_name": "Школа №\n1 Академический",
    "municipality": "Екатеринбург ГО",
    "financing_plan": 3246000000
  },
  {
    "object_name": "Школа № 3 Солнечный",
    "municipality": "Екатеринбург ГО",
    "financing_plan": 3127000000
  },
  {
    "object_name": "Гимназия Арт-Этюд",
    "municipality": "Екатеринбург ГО",
    "financing_plan": 3121000000
  }
]
```

## 19. Покажи 5 объектов с самой низкой технической готовностью

Категория: топ-N
HTTP: 200
Время: 17.51 сек.
Успешный запрос: Да

**Ответ ассистента:**

5 объектов с самой низкой технической готовностью имеют процент готовности равный нулю:
1. КДЦ Гари
2. Школа Петрокаменское
3. ФОК Дегтярск
4. Велодорожка В. Пышма
5. ДОУ Патруши (процент готовности: 3%)

**SQL:**

```sql
SELECT object_name, readiness_percent FROM public.construction_objects WHERE NOT readiness_percent IS NULL ORDER BY readiness_percent ASC LIMIT 5
```

Количество строк: 5

**Результат SQL:**

```json
[
  {
    "object_name": "КДЦ Гари",
    "readiness_percent": 0
  },
  {
    "object_name": "Школа Петрокаменское",
    "readiness_percent": 0
  },
  {
    "object_name": "ФОК Дегтярск",
    "readiness_percent": 0
  },
  {
    "object_name": "Велодорожка В. Пышма",
    "readiness_percent": 0
  },
  {
    "object_name": "ДОУ Патруши",
    "readiness_percent": 3
  }
]
```

## 20. Покажи 3 объекта с наибольшей вместимостью

Категория: топ-N
HTTP: 200
Время: 20.96 сек.
Успешный запрос: Да

**Ответ ассистента:**

Три объекта с наибольшей вместимостью:

1. Школа № 22 В.Пышма, Верхняя Пышма ГО - вместимость 1225 мест.
2. Школа № 1 Академический, Екатеринбург ГО - вместимость 1200 мест.
3. Школа № 3 Солнечный, Екатеринбург ГО - вместимость 1200 мест.

**SQL:**

```sql
SELECT object_name, municipality, capacity_places FROM public.construction_objects WHERE NOT capacity_places IS NULL ORDER BY capacity_places DESC LIMIT 3
```

Количество строк: 3

**Результат SQL:**

```json
[
  {
    "object_name": "Школа № 22 В.Пышма",
    "municipality": "Верхняя Пышма ГО",
    "capacity_places": 1225
  },
  {
    "object_name": "Школа №\n1 Академический",
    "municipality": "Екатеринбург ГО",
    "capacity_places": 1200
  },
  {
    "object_name": "Школа № 3 Солнечный",
    "municipality": "Екатеринбург ГО",
    "capacity_places": 1200
  }
]
```

