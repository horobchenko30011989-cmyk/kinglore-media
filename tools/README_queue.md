Очередь постов: папки YYYY-MM-DD_myth_* (10:00 Киев) и YYYY-MM-DD_news_* (14:00 Киев).
Опубликованная папка содержит published.txt с id поста.
Публикация: python3 -I tools/ig_post.py <папка> (после git push, картинки должны быть доступны по raw-ссылке).
Сборка слайдов: python3 tools/ig_carousel.py spec.json <папка> (1080x1350, слайд: img, top, title, text).
