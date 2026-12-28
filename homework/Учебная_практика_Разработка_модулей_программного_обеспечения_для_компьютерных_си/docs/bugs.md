# Журнал ошибок. Версия A. Студент: Карпенко

| № | Симптом | Как воспроизвести | Чем найдена | Причина | Исправление | Коммит | Тест |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | NullReferenceException при поиске несуществующего блюда | `dotnet run --project Cafe.App -- 6 Пицца` | Точка останова в Command6, анализ стека вызовов | Отсутствие проверки на null при поиске блюда | Добавлена проверка перед обращением к свойству | fix: Command6 null check | TestCommand6_NonexistentDish |
| 2 | StackOverflowException при получении категории | `dotnet run --project Cafe.App -- 7 Латте` | Диагностика стека вызовов | Рекурсия без базового случая в GetCategoryPath | Добавлено условие выхода из рекурсии | fix: Command7 stack overflow | TestCommand7_CategoryPath |
| 3 | InvalidOperationException при фильтрации заказов | `dotnet run --project Cafe.App -- 9` | Остановка на исключении | Модификация коллекции во время перечисления | Создание копии коллекции перед фильтрацией | fix: Command9 collection modified | TestCommand9_FilterCancelled |
| 4 | Пустой отчёт при сохранении | `dotnet run --project Cafe.App -- 12 2026-12-01` | Точка останова в SaveReport | Файл закрывался до записи данных | Перенос Flush/Close после записи | fix: Command12 report saving | TestCommand12_ReportNotEmpty |
| 5 | Нулевой экспорт заказов | `dotnet run --project Cafe.App -- 13` | Анализ потока записи | Неверный путь к файлу экспорта | Коррекция пути к cloud/orders.txt | fix: Command13 export path | TestCommand13_ExportCount |