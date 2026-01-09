# Настройка и заметки по проекту (SpellVoice)

## Что это за проект
- Локальный синтезатор речи.
- Основан на open-source движке Piper.
- Русские голоса и «магический» стиль озвучки.

## Что сделано
1) Создан CLI-скрипт: `src/mage_tts.py`.
2) Добавлен скрипт загрузки моделей: `scripts/download_mage_voice.sh`.
3) Добавлены модели в папку `models/`.
4) Подготовлены инструкции и примеры запуска.

## Структура
- `README.md` — краткий старт (EN).
- `README_RU.md` — полный гайд (RU).
- `src/mage_tts.py` — CLI для синтеза.
- `scripts/download_all_ru_voices.sh` — загрузка всех русских голосов.
- `models/` — модели `.onnx` и конфиги `.onnx.json`.
- `audio/` — выходные файлы.
- `input.txt` — текст по умолчанию.

## Установка

1) Активировать виртуальное окружение:

```bash
source .venv/bin/activate
```

2) Установить зависимости:

```bash
pip install -r requirements.txt
```

3) Скачать русские голоса:

```bash
./scripts/download_all_ru_voices.sh
```

## Запуск

Текст из файла:

```bash
python3 src/mage_tts.py
```

Текст из строки:

```bash
python3 src/mage_tts.py --text "Я — маг, и теперь твои тексты оживают."
```

## Вывод в MP3
По умолчанию вывод идет в WAV. Для MP3:

```bash
python3 src/mage_tts.py --output_file audio/spellvoice_output.mp3
```

Нужен установленный `ffmpeg`.

## Нагрузка системы
Во время генерации выводится нагрузка:

```
[load] 1m=1.23 5m=0.98 15m=0.85 [cpu] 27% [ram] 43% [disk] 61%
```

## Замена голоса
1) Положите модель и конфиг в `models/`.
2) Запустите с параметром:

```bash
python3 src/mage_tts.py --model models/your_model.onnx
```

## Возможные проблемы
- `Piper not found` — установите зависимости: `pip install -r requirements.txt`.
- `Model not found` — проверьте папку `models/`.
- `Piper model config not found` — рядом с `.onnx` нужен `.onnx.json`.
- `ffmpeg not found` — нужен для MP3.
