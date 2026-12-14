# Проверки в GitHub Actions

[Успешный запуск № 49263530212](https://github.com/klausfun/campus-slots/actions/runs/49263530212/job/151563291389) для [PR 6](https://github.com/klausfun/campus-slots/pull/6), 14.12.2026. Выдержка из журнала без служебных меток времени.

```text
All checks passed!
10 files already formatted
18 passed in 0.05s
domain.py      44      0     14      0  100.00%
45 passed in 0.52s
app.py          29      0      0      0  100.00%
domain.py       44      0     14      0  100.00%
storage.py      22      0      2      0  100.00%
TOTAL           95      0     16      0  100.00%
Wrote XML report to coverage.xml
Container campus-slots-app-1 Healthy
```

В этом запуске [браузерный тест](../tools/browser_smoke.py) открыл контейнер в Chrome, добавил занятие, получил отказ на повторную заявку, сменил день и проверил исходную запись. [Снимок расписания](schedule.png) сохранён из артефакта browser.

[Workflow](../.github/workflows/quality.yml) на push запускает quality-push, на pull request запускает quality. Отчёт coverage.xml сохраняется в артефакте coverage. В настройках main обязательны PR, актуальная база и успешный статус quality. Правило распространяется на администраторов. Одобрение второго участника не требуется. При переносе в другой репозиторий защиту ветки нужно включить отдельно.
