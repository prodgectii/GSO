# Отчёт о тестировании ГСО-ассистента

Дата: 2026-12-11T01:53:04+05:00
Всего вопросов: 20
Успешных HTTP-запросов: 20
Ошибок HTTP/API: 0

> Успешный HTTP-ответ не гарантирует правильность результата. Числа и содержание ответов необходимо сверить с данными БД.

## 1. Покажи 5 объектов с наибольшим отставанием по финансированию

Категория: финансирование
HTTP: 200
Время: 50.41 сек.
Успешный запрос: Да

**Ответ ассистента:**

По данным PostgreSQL получено 5 записей:
1. object_name: Школа №
1 Академический; municipality: Екатеринбург ГО; financing_shortfall: 3 185 000 000
2. object_name: Уральский Трубник; municipality: Первоуральск МО; financing_shortfall: 3 141 000 000
3. object_name: Терапия В.Пышма; municipality: Верхняя Пышма ГО; financing_shortfall: 3 107 000 000
4. object_name: Школа № 3 Солнечный; municipality: Екатеринбург ГО; financing_shortfall: 3 036 000 000
5. object_name: Велодорожка В. Пышма; municipality: Верхняя Пышма ГО; financing_shortfall: 2 595 000 000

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
Время: 9.62 сек.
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
Время: 7.7 сек.
Успешный запрос: Да

**Ответ ассистента:**

Результат расчёта: 11 200 000 000 рублей. Сумма получена непосредственно из данных PostgreSQL.

**SQL:**

```sql
SELECT SUM(financing_fact) AS total_financing_fact FROM public.construction_objects WHERE NOT financing_fact IS NULL LIMIT 101
```

Количество строк: 1

**Результат SQL:**

```json
[
  {
    "total_financing_fact": 11200000000
  }
]
```

## 4. Сколько объектов имеют факт финансирования ниже плана?

Категория: финансирование
HTTP: 200
Время: 6.96 сек.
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
Время: 37.43 сек.
Успешный запрос: Да

**Ответ ассистента:**

По данным PostgreSQL получено 10 записей:
1. object_name: Терапия В.Пышма; municipality: Верхняя Пышма ГО; financing_fact: 2 109 000 000
2. object_name: Школа № 22 В.Пышма; municipality: Верхняя Пышма ГО; financing_fact: 1 697 000 000
3. object_name: Гимназия Арт-Этюд; municipality: Екатеринбург ГО; financing_fact: 1 404 000 000
4. object_name: Уральский Трубник; municipality: Первоуральск МО; financing_fact: 957 000 000
5. object_name: Школа Сосьва; municipality: Сосьвинский МО; financing_fact: 896 000 000
6. object_name: Школа № 1 В. Пышма; municipality: Верхняя Пышма ГО; financing_fact: 892 000 000
7. object_name: Манеж Каменск-Уральский; municipality: Каменск-Уральский ГО; financing_fact: 595 000 000
8. object_name: Школа № 16 В.Пышма; municipality: Верхняя Пышма ГО; financing_fact: 528 000 000
9. object_name: ДОУ Солнечный; municipality: Екатеринбург ГО; financing_fact: 426 000 000
10. object_name: ДОУ Камчатская; municipality: Екатеринбург ГО; financing_fact: 328 000 000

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
    "object_name": "Школа Сосьва",
    "municipality": "Сосьвинский МО",
    "financing_fact": 896000000
  },
  {
    "object_name": "Школа № 1 В. Пышма",
    "municipality": "Верхняя Пышма ГО",
    "financing_fact": 892000000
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
    "object_name": "ДОУ Камчатская",
    "municipality": "Екатеринбург ГО",
    "financing_fact": 328000000
  }
]
```

## 6. Какие объекты в Верхней Пышме имеют отклонение по срокам более 30 дней?

Категория: сроки
HTTP: 200
Время: 16.84 сек.
Успешный запрос: Да

**Ответ ассистента:**

По данным PostgreSQL получено 2 записей:
1. object_name: Школа № 1 В. Пышма; municipality: Верхняя Пышма ГО; deadline_deviation_days: 388
2. object_name: Школа № 16 В.Пышма; municipality: Верхняя Пышма ГО; deadline_deviation_days: 222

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
Время: 21.11 сек.
Успешный запрос: Да

**Ответ ассистента:**

По данным PostgreSQL получено 4 записей:
1. object_name: Школа № 1 В. Пышма; municipality: Верхняя Пышма ГО; deadline_deviation_days: 388
2. object_name: Пож. депо Сосьва; municipality: Сосьвинский МО; deadline_deviation_days: 365
3. object_name: Школа № 16 В.Пышма; municipality: Верхняя Пышма ГО; deadline_deviation_days: 222
4. object_name: Школа Сосьва; municipality: Сосьвинский МО; deadline_deviation_days: 92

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
Время: 7.11 сек.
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
Время: 41.58 сек.
Успешный запрос: Да

**Ответ ассистента:**

По данным PostgreSQL получено 11 записей:
1. object_name: Уральский Трубник; municipality: Первоуральск МО; contract_end_date: 2027-08-30
2. object_name: Манеж Каменск-Уральский; municipality: Каменск-Уральский ГО; contract_end_date: 2027-03-30
3. object_name: ДОУ Приречный; municipality: Нижний Тагил МО; contract_end_date: 2027-04-15
4. object_name: ДОУ Камчатская; municipality: Екатеринбург ГО; contract_end_date: 2027-08-10
5. object_name: ДОУ Фрунзе; municipality: Нижний Тагил МО; contract_end_date: 2027-03-16
6. object_name: Школа № 22 В.Пышма; municipality: Верхняя Пышма ГО; contract_end_date: 2027-02-28
7. object_name: ФОК Дегтярск; municipality: Дегтярск МО; contract_end_date: 2027-12-01
8. object_name: ФОК Камышлов; municipality: Камышловский ГО; contract_end_date: 2027-06-30
9. object_name: КДЦ Гари; municipality: Гаринский МО; contract_end_date: 2027-06-30
10. object_name: ДОУ Патруши; municipality: Сысертский МО; contract_end_date: 2027-06-30
11. object_name: ДОУ Солнечный; municipality: Екатеринбург ГО; contract_end_date: 2027-06-30

**SQL:**

```sql
SELECT object_name, municipality, contract_end_date FROM public.construction_objects WHERE contract_end_date >= CAST('2027-01-01' AS DATE) AND contract_end_date < CAST('2028-01-01' AS DATE) LIMIT 101
```

Количество строк: 11

**Результат SQL:**

```json
[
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
    "object_name": "ДОУ Камчатская",
    "municipality": "Екатеринбург ГО",
    "contract_end_date": "2027-08-10"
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
Время: 32.71 сек.
Успешный запрос: Да

**Ответ ассистента:**

По данным PostgreSQL получено 13 записей:
1. object_name: Терапия В.Пышма; municipality: Верхняя Пышма ГО; deadline_deviation_days: 0
2. object_name: Уральский Трубник; municipality: Первоуральск МО; deadline_deviation_days: 0
3. object_name: Школа №
1 Академический; municipality: Екатеринбург ГО; deadline_deviation_days: 0
4. object_name: Школа № 3 Солнечный; municipality: Екатеринбург ГО; deadline_deviation_days: 0
5. object_name: Манеж Каменск-Уральский; municipality: Каменск-Уральский ГО; deadline_deviation_days: 0
6. object_name: ДОУ Камчатская; municipality: Екатеринбург ГО; deadline_deviation_days: 0
7. object_name: Велодорожка В. Пышма; municipality: Верхняя Пышма ГО; deadline_deviation_days: 0
8. object_name: ФОК Дегтярск; municipality: Дегтярск МО; deadline_deviation_days: 0
9. object_name: ФОК Камышлов; municipality: Камышловский ГО; deadline_deviation_days: 0
10. object_name: КДЦ Гари; municipality: Гаринский МО; deadline_deviation_days: 0
11. object_name: Школа Петрокаменское; municipality: Горноуральский МО; deadline_deviation_days: 0
12. object_name: ДОУ Патруши; municipality: Сысертский МО; deadline_deviation_days: 0
13. object_name: ДОУ Солнечный; municipality: Екатеринбург ГО; deadline_deviation_days: 0

**SQL:**

```sql
SELECT object_name, municipality, deadline_deviation_days FROM public.construction_objects WHERE deadline_deviation_days = 0 LIMIT 101
```

Количество строк: 13

**Результат SQL:**

```json
[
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
    "object_name": "ДОУ Камчатская",
    "municipality": "Екатеринбург ГО",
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
Время: 6.67 сек.
Успешный запрос: Да

**Ответ ассистента:**

По вашему запросу найдено 15.

**SQL:**

```sql
SELECT COUNT(*) AS object_count FROM public.construction_objects WHERE status = 'Хорошо' LIMIT 101
```

Количество строк: 1

**Результат SQL:**

```json
[
  {
    "object_count": 15
  }
]
```

## 12. Покажи объекты со статусом Плохо.

Категория: статусы
HTTP: 200
Время: 13.82 сек.
Успешный запрос: Да

**Ответ ассистента:**

По данным PostgreSQL получено 2 записей:
1. object_name: Школа № 1 В. Пышма; municipality: Верхняя Пышма ГО; status: Плохо
2. object_name: Школа № 16 В.Пышма; municipality: Верхняя Пышма ГО; status: Плохо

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
Время: 6.49 сек.
Успешный запрос: Да

**Ответ ассистента:**

По вашему запросу найдено 1.

**SQL:**

```sql
SELECT COUNT(*) AS object_count FROM public.construction_objects WHERE status = 'В графике' LIMIT 101
```

Количество строк: 1

**Результат SQL:**

```json
[
  {
    "object_count": 1
  }
]
```

## 14. Сколько объектов в каждом статусе?

Категория: статусы
HTTP: 200
Время: 10.68 сек.
Успешный запрос: Да

**Ответ ассистента:**

По данным PostgreSQL получено 5 записей:
1. status: В графике; object_count: 1
2. status: Нарушение сроков; object_count: 2
3. status: Плохо; object_count: 2
4. status: Средне; object_count: 1
5. status: Хорошо; object_count: 15

**SQL:**

```sql
SELECT status, COUNT(*) AS object_count FROM public.construction_objects GROUP BY status LIMIT 101
```

Количество строк: 5

**Результат SQL:**

```json
[
  {
    "status": "В графике",
    "object_count": 1
  },
  {
    "status": "Нарушение сроков",
    "object_count": 2
  },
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
    "object_count": 15
  }
]
```

## 15. Сколько объектов в Сосьвинском МО?

Категория: муниципалитеты
HTTP: 200
Время: 6.57 сек.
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
Время: 17.5 сек.
Успешный запрос: Да

**Ответ ассистента:**

По данным PostgreSQL получено 5 записей:
1. object_name: Школа №
1 Академический; municipality: Екатеринбург ГО; sector: Образование
2. object_name: Школа № 3 Солнечный; municipality: Екатеринбург ГО; sector: Образование
3. object_name: Гимназия Арт-Этюд; municipality: Екатеринбург ГО; sector: Образование
4. object_name: ДОУ Камчатская; municipality: Екатеринбург ГО; sector: Образование
5. object_name: ДОУ Солнечный; municipality: Екатеринбург ГО; sector: Образование

**SQL:**

```sql
SELECT object_name, municipality, sector FROM public.construction_objects WHERE municipality ILIKE '%Екатеринбург%' AND sector ILIKE '%образован%' LIMIT 101
```

Количество строк: 5

**Результат SQL:**

```json
[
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
    "object_name": "ДОУ Камчатская",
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
Время: 31.42 сек.
Успешный запрос: Да

**Ответ ассистента:**

По данным PostgreSQL получено 11 записей:
1. municipality: Сысертский МО; object_count: 1
2. municipality: Екатеринбург ГО; object_count: 5
3. municipality: Гаринский МО; object_count: 1
4. municipality: Верхняя Пышма ГО; object_count: 5
5. municipality: Каменск-Уральский ГО; object_count: 1
6. municipality: Первоуральск МО; object_count: 1
7. municipality: Дегтярск МО; object_count: 1
8. municipality: Горноуральский МО; object_count: 1
9. municipality: Камышловский ГО; object_count: 1
10. municipality: Сосьвинский МО; object_count: 2
11. municipality: Нижний Тагил МО; object_count: 2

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
Время: 28.75 сек.
Успешный запрос: Да

**Ответ ассистента:**

По данным PostgreSQL получено 5 записей:
1. object_name: Терапия В.Пышма; municipality: Верхняя Пышма ГО; financing_plan: 5 216 000 000
2. object_name: Уральский Трубник; municipality: Первоуральск МО; financing_plan: 4 098 000 000
3. object_name: Школа №
1 Академический; municipality: Екатеринбург ГО; financing_plan: 3 246 000 000
4. object_name: Школа № 3 Солнечный; municipality: Екатеринбург ГО; financing_plan: 3 127 000 000
5. object_name: Гимназия Арт-Этюд; municipality: Екатеринбург ГО; financing_plan: 3 121 000 000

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
Время: 14.63 сек.
Успешный запрос: Да

**Ответ ассистента:**

По данным PostgreSQL получено 5 записей:
1. object_name: КДЦ Гари; readiness_percent: 0
2. object_name: Школа Петрокаменское; readiness_percent: 0
3. object_name: ФОК Дегтярск; readiness_percent: 0
4. object_name: Велодорожка В. Пышма; readiness_percent: 0
5. object_name: ДОУ Патруши; readiness_percent: 3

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
Время: 16.99 сек.
Успешный запрос: Да

**Ответ ассистента:**

По данным PostgreSQL получено 3 записей:
1. object_name: Школа № 22 В.Пышма; municipality: Верхняя Пышма ГО; capacity_places: 1 225
2. object_name: Школа №
1 Академический; municipality: Екатеринбург ГО; capacity_places: 1 200
3. object_name: Школа № 3 Солнечный; municipality: Екатеринбург ГО; capacity_places: 1 200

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

