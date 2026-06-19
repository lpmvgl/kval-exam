# kval2 — Django-шаблон для квалификационного экзамена

Готовая обвязка под задание «реализуйте бэкенд для управления данными».
Вариант на **классовых представлениях (CBV: ListView / CreateView / UpdateView /
DeleteView)**.

- Проект (пакет настроек): `kval`
- Приложение: `core`
- Модель: `Entry` в `core/models.py`
- `.env` читается **прямо в `kval/settings.py`** (без отдельного модуля)
- Метрики запросов: `core/stats.py` → файл `monitor.log`
- База по умолчанию: SQLite (`store.sqlite3`)

> Под конкретный билет редактируешь **`core/models.py`** (поля + `clean()`).
> Форма (`core/forms.py`) собрана через `fields = "__all__"` и подхватывает
> новые поля сама; колонки таблицы правишь в
> `core/templates/core/entry_list.html`.

---

## 1. Быстрый старт

```bash
python3 -m venv .venv
source .venv/bin/activate            # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Адреса:
- Свой интерфейс (список элементов): http://127.0.0.1:8000/
- Админка: http://127.0.0.1:8000/admin/
- Тест-эндпоинт: http://127.0.0.1:8000/ping/

| URL | Имя маршрута | Назначение |
|-----|--------------|------------|
| `/` | `entry-list` | список |
| `/new/` | `entry-create` | создание |
| `/<id>/change/` | `entry-update` | редактирование |
| `/<id>/delete/` | `entry-delete` | удаление (с подтверждением) |
| `/admin/` | — | админка |
| `/ping/` | — | health-check (200) |

---

## 2. Как адаптировать модель под любой вариант

Меняешь класс `Entry` в `core/models.py`. Форма строится по `fields = "__all__"`
автоматически — её трогать не нужно. Колонки списка — в
`core/templates/core/entry_list.html`.

### 2.1. Типы полей — шпаргалка

| В задании | Поле модели |
|-----------|-------------|
| VARCHAR(n) | `models.CharField("Метка", max_length=n)` |
| TEXT (длинный текст) | `models.TextField("Метка")` |
| INTEGER | `models.IntegerField("Метка")` |
| Целое ≥ 0 | `models.IntegerField("Метка", validators=[MinValueValidator(0)])` |
| Целое > 0 | `models.PositiveIntegerField("Метка", validators=[MinValueValidator(1)])` |
| DECIMAL(10,2) | `models.DecimalField("Метка", max_digits=10, decimal_places=2)` |
| DATE (только дата) | `models.DateField("Метка")` |
| TIMESTAMP (дата+время) | `models.DateTimeField("Метка")` |
| Дата создания (авто) | `models.DateTimeField("Создано", auto_now_add=True)` |
| BOOLEAN (флаг) | `models.BooleanField("Метка", default=False)` |
| EMAIL (проверка формата) | `models.EmailField("Email", max_length=100)` |

Модификаторы (в скобках через запятую):
- `unique=True` — поле уникально (дубликат → ошибка автоматически);
- `blank=True` — необязательно в форме (для текста);
- `null=True, blank=True` — необязательно в форме и в БД (для чисел/дат).

### 2.2. Значения по умолчанию (default)

| Что нужно | Как написать |
|-----------|--------------|
| Дата по умолчанию = сегодня | `models.DateField("Дата", default=timezone.localdate)` |
| Дата+время по умолчанию = сейчас | `models.DateTimeField("Когда", default=timezone.now)` |
| Число по умолчанию = 0 | `models.IntegerField("Количество", default=0)` |
| Флаг по умолчанию = False | `models.BooleanField("Включено", default=False)` |
| Текст по умолчанию | `models.CharField("Статус", max_length=20, default="новый")` |

Для дат нужен импорт `from django.utils import timezone` (он уже есть в
`models.py`). В готовой модели поле `when` уже использует
`default=timezone.localdate` — то есть форма создания подставляет **сегодняшнюю
дату**. Важно: функция передаётся **без скобок** (`default=timezone.localdate`),
иначе дата «застынет» на моменте запуска сервера.

### 2.3. Валидация — метод `clean()` в модели

`clean()` вызывается и формой, и админкой. Ключ в `ValidationError({...})` — имя
поля, под которым покажется сообщение.

```python
from django.utils import timezone   # уже импортирован в models.py

def clean(self):
    # 1) текст не пустой (и не из одних пробелов)
    title = (self.title or "").strip()
    if not title:
        raise ValidationError({"title": "Поле не может быть пустым."})
    self.title = title

    # 2) число не отрицательное (>= 0)
    if self.count is not None and self.count < 0:
        raise ValidationError({"count": "Значение не может быть отрицательным."})

    # 3) число строго больше 0
    if self.amount is not None and self.amount <= 0:
        raise ValidationError({"amount": "Значение должно быть больше 0."})

    # 4) дата НЕ в будущем (DateField) — уже есть в шаблоне для поля when
    if self.when and self.when > timezone.localdate():
        raise ValidationError({"when": "Дата не может быть в будущем."})

    # 5) email содержит @
    if self.email and "@" not in self.email:
        raise ValidationError({"email": "Email должен содержать символ @."})
```

> `DateField` сравнивай с `timezone.localdate()`, `DateTimeField` — с `timezone.now()`.

### 2.4. Пересоздать миграции после правки модели

**Полный сброс (надёжнее всего на экзамене):**
```bash
rm core/migrations/0001_initial.py        # Windows: del core\migrations\0001_initial.py
rm store.sqlite3                          # Windows: del store.sqlite3
python manage.py makemigrations
python manage.py migrate
```
(Удаляй только файлы вида `0001_initial.py`, не трогай `__init__.py`.)

**Без удаления данных (если просто добавил поле):**
```bash
python manage.py makemigrations
python manage.py migrate
```

---

## 3. Проверка перед сдачей

```bash
python manage.py test            # /ping/ -> 200 (+ smoke-тесты списка/формы/404)
python manage.py showmigrations  # миграции применены
```
Метрики (middleware): открой несколько страниц — статистика печатается в
консоль (`REQUEST-STATS ...`) и пишется в `monitor.log`.

### Статика при DEBUG=False (чтобы админка была со стилями и работала 404)

```bash
python manage.py collectstatic --noinput
# в .env поставь: DEBUG=False
python manage.py runserver
```
Стили отдаёт WhiteNoise. Кастомная страница 404 показывается только при
`DEBUG=False`. После проверки верни `DEBUG=True`.

---

## 4. Куда смотрит комиссия (оценочный лист)

| № | Критерий | Файл |
|---|----------|------|
| 1 | Модель + миграции | `core/models.py` |
| 2 | CRUD через админку | `core/admin.py` |
| 3 | Валидация | `core/models.py` (`clean()`) |
| 4 | 404 | `core/views.py` (CBV + `get_object_or_404`) + `core/templates/404.html` |
| 5 | Middleware метрик | `core/stats.py` |
| 6 | Конфиг через `.env` | `.env` + `kval/settings.py` |
| 7 | Тест `/ping/` | `core/tests.py` |
| 8 | Статика при `DEBUG=False` | `kval/settings.py` (WhiteNoise) |
| 9–10 | Веб-интерфейс (доп.) | `core/templates/`, `core/views.py`, `core/urls.py` |

---

## 5. Как устроен код (объяснение для защиты)

### Структура
```
kval2/
├── manage.py                 # точка входа Django (kval.settings)
├── .env                      # DEBUG, SECRET_KEY, параметры БД
├── kval/                     # пакет проекта
│   ├── settings.py           # все настройки; сам читает .env в начале файла
│   ├── urls.py               # /admin/, /ping/, include('core.urls')
│   └── wsgi.py               # точка входа для сервера
└── core/                     # приложение с логикой
    ├── models.py             # модель Entry + валидация (clean)
    ├── forms.py              # EntryForm (fields="__all__" + стили в __init__)
    ├── admin.py              # настройка админки
    ├── views.py              # CBV: ListView / CreateView / UpdateView / DeleteView + ping
    ├── urls.py               # маршруты приложения (entry-list/create/update/delete)
    ├── stats.py              # middleware: подсчёт запросов → monitor.log
    ├── tests.py              # smoke-тесты
    └── templates/            # core/base.html, entry_list/form/confirm_delete, 404.html
```

### settings.py — конфигурация
Файл `kval/settings.py` **сам** в начале читает `.env`: проходит по строкам и
кладёт значения в окружение (без сторонних библиотек). Дальше `SECRET_KEY`,
`DEBUG`, параметры БД берутся через `os.getenv(...)`. БД по умолчанию SQLite
(`store.sqlite3`); при `DB_ENGINE=postgres` подключится PostgreSQL. В `MIDDLEWARE`
включены WhiteNoise (статика при `DEBUG=False`) и `core.stats.StatsMiddleware`.

### models.py — данные и валидация
Класс `Entry` описывает таблицу. У `count` стоит `MinValueValidator(0)`, поле
`when` по умолчанию = сегодня (`default=timezone.localdate`). Метод `clean()`
содержит правила (непустой текст, число ≥ 0, дата не в будущем) и вызывается и
формой, и админкой. `created` с `auto_now_add=True` ставится автоматически.

### forms.py — форма своего интерфейса
`EntryForm` — `ModelForm` с `fields = "__all__"`, поэтому форма строится по всем
полям модели сама. В `__init__` каждому полю проставляется Bootstrap-класс:
обычным — `form-control`, чекбоксам — `form-check-input`, дате — HTML5-виджет
календаря (`type="date"`).

### admin.py — админка
`EntryAdmin` задаёт `list_display`, `list_filter`, `search_fields`,
`readonly_fields` — CRUD доступен прямо из `/admin/`.

### views.py — обработчики (CBV)
- `ping` — отдаёт `ok`, статус 200 (для теста);
- `EntryList` (`ListView`) — список;
- `EntryCreate` / `EntryUpdate` (`CreateView`/`UpdateView` + `SuccessMessageMixin`)
  — форма; при ошибке валидации `form_invalid` возвращает страницу со статусом
  **400**, при успехе — редирект и сообщение об успехе;
- `EntryDelete` (`DeleteView`) — подтверждение и удаление.
  Все CBV-детали (несуществующий объект → **404**) обеспечиваются базовыми
  классами Django автоматически.

### stats.py — метрики
`StatsMiddleware` после каждого ответа смотрит статус-код и увеличивает счётчики
(`all` / `2xx` / `4xx` / `5xx`) в словаре экземпляра. Строка печатается в консоль
(`REQUEST-STATS ...`) и дописывается в `monitor.log`.

### urls.py — маршруты
`kval/urls.py` подключает `/admin/`, `/ping/` и `include("core.urls")`.
`core/urls.py` задаёт CRUD-маршруты с именами `entry-list` / `entry-create` /
`entry-update` / `entry-delete`. Ссылки в шаблонах: `{% url 'entry-list' %}` и т.п.

### templates/ — интерфейс
`core/base.html` — каркас с Bootstrap и блоком сообщений. Остальные наследуются:
`entry_list.html` (таблица), `entry_form.html` (форма создания/правки),
`entry_confirm_delete.html` (подтверждение удаления), `404.html` (с кнопкой
возврата к списку).

---

## 6. Очистка перед сдачей

Если нужно сдать «чистый» проект — без git-истории, кэшей, локальной БД и следов
в терминале.

### 6.1. Удалить git и всю историю коммитов

```bash
rm -rf .git
```
После этого папка перестаёт быть git-репозиторием: история коммитов, ветки,
ссылки на remote и `git log` исчезают полностью. Проверка: `git status` →
«not a git repository».

> Если нужна чистая история «с нуля»:
> `rm -rf .git && git init && git add . && git commit -m "Итоговая версия"`.

### 6.2. Удалить служебные файлы и кэши

```bash
rm -rf .venv store.sqlite3 monitor.log assets
find . -type d -name __pycache__ -prune -exec rm -rf {} +
find . -type f -name '*.pyc' -delete
```
- `.venv` — виртуальное окружение (пересоздаётся);
- `store.sqlite3` — локальная база (пересоздаётся `migrate`);
- `monitor.log`, `assets/` (`STATIC_ROOT`) — генерируются при работе;
- `__pycache__`, `*.pyc` — кэш Python.

### 6.3. Очистить историю команд в терминале

```bash
# zsh (этот терминал):
unset HISTFILE          # запретить дозапись истории при выходе из сессии
: > ~/.zsh_history      # очистить файл истории zsh

# bash (если используется он):
: > ~/.bash_history

# история интерактивного Python (если запускал shell/REPL):
: > ~/.python_history
```
Важно: `unset HISTFILE` нужен **до закрытия терминала** — иначе при выходе zsh
допишет команды текущей сессии обратно в файл. После очистки закрой окно.

### 6.4. Что оставить

`.env` оставляй — без него проект не запустится. Здесь он специально лежит
**в репозитории** (не в `.gitignore`), чтобы проект сразу работал у проверяющего.
Миграцию `core/migrations/0001_initial.py` тоже оставляй — это часть проекта.

### Одной строкой (проект + git, без истории терминала)

```bash
rm -rf .git .venv store.sqlite3 monitor.log assets && find . -type d -name __pycache__ -prune -exec rm -rf {} +
```
