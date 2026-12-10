Очередь постов: папки YYYY-MM-DD_myth_* (10:00 Киев) и YYYY-MM-DD_news_* (14:00 Киев).
Опубликованная папка содержит published.txt с id поста.
Публикация: python3 -I tools/ig_post.py <папка> (после git push, картинки должны быть доступны по raw-ссылке).
Сборка слайдов: python3 tools/ig_carousel.py spec.json <папка> (1080x1350, слайд: img, top, title, text).

## Новости на свитке (с 2026-12-10)
Слайд 1 новости делается на свитке владельца: `python3 tools/parchment_post.py spec.json <папка>/01.jpg`
spec: `{"tag":"НОВОСТИ WOW","title":["..",".."],"body":"2–3 предложения","question":"вопрос?"}`.
Слайд 2 (по желанию): картинка по теме через `build/ig_carousel.py`.
