Очередь постов: папки YYYY-MM-DD_myth_* (10:00 Киев) и YYYY-MM-DD_news_* (14:00 Киев).
Опубликованная папка содержит published.txt с id поста.
Публикация: python3 -I tools/ig_post.py <папка> (после git push, картинки должны быть доступны по raw-ссылке).
Сборка слайдов: python3 tools/ig_carousel.py spec.json <папка> (1080x1350, слайд: img, top, title, text).

## Новости на свитке (с 2026-12-10)
Слайд 1 новости делается на свитке владельца: `python3 tools/parchment_post.py spec.json <папка>/01.jpg`
spec: `{"tag":"НОВОСТИ WOW","title":["..",".."],"body":"2–3 предложения","question":"вопрос?"}`.
Слайд 2 (по желанию): картинка по теме через `build/ig_carousel.py`.

## Новости на листе с рукой (с 2026-12-10, 4 раза в день)
spec + `"template":"scroll_<рука>"`, рука по кругу: elf, goblin, orc, undead, draenei, troll
(номер = (день года*4 + слот) % 6). Генератор тот же: tools/parchment_post.py.

## Эльф и Гоблин (видео — владелец разрешил публиковать эту рубрику)
- Скетч раз в неделю: `python3 duo/make.py N` (следующий N = первый не из duo/published.json "sketches_done"), подпись → `python3 -I tools/ig_reel.py duo/out/duo_NN.mp4 caption.txt`.
- Озвученные новости раз в 3 дня: сценарий JSON {"id":"news_YYYY-MM-DD","name":..,"lines":[["Э",..],["Г",..]]} → `python3 duo/make.py file.json`.
