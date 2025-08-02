import collections
import requests
import matplotlib.pyplot as plt
import re

def get_text_from_url(url):
    """
    Завантажує текст з вказаної URL-адреси.
    """
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()  #Перевіряємо на помилки HTTP
        return response.text
    except requests.exceptions.RequestException as e:
        print(f"Error loading URL: {e}")
        return None

def map_function(text):
    """
    Розбиває текст на слова і повертає пари (слово, 1).
    """
    #Очищення тексту: переводимо в нижній регістр і видаляємо знаки пунктуації
    clean_text = re.sub(r'[^\w\s]', '', text.lower())
    words = clean_text.split()
    return [(word, 1) for word in words]

def shuffle_function(mapped_values):
    """
    Групує значення за ключем.
    """
    shuffled = collections.defaultdict(list)
    for key, value in mapped_values:
        shuffled[key].append(value)
    return shuffled.items()

def reduce_function(shuffled_values):
    """
    Підсумовує значення для кожного ключа.
    """
    reduced = {}
    for key, values in shuffled_values:
        reduced[key] = sum(values)
    return reduced

def map_reduce(text):
    """
    Основна функція MapReduce.
    """
    #Крок 1: Mapping
    mapped_values = map_function(text)

    #Крок 2: Shuffle
    shuffled_values = shuffle_function(mapped_values)

    #Крок 3: Reducing
    reduced_values = reduce_function(shuffled_values)

    return reduced_values

def visualize_top_words(reduced_values):
    """
    Візуалізує топ-10 слів.
    """
    #Отримання топ-10 слів
    top_words = sorted(reduced_values.items(), key=lambda x: x[1], reverse=True)[:10]

    if not top_words:
        print("No data to visualize.")
        return

    #Розділення на слова та їх кількість
    words, counts = zip(*top_words)

    #Побудова графіка
    plt.figure(figsize=(10, 6))
    plt.barh(words, counts)
    plt.xlabel('Counts')
    plt.ylabel('Words')
    plt.title('Топ-10 words in sentence')
    plt.xticks(rotation=45, ha='right')
    plt.tight_layout()
    plt.show()

if __name__ == '__main__':
    #Вхідний url для обробки
    url = 'https://uk.wikipedia.org/wiki/Python'

    #Отримання тексту з URL
    text_content = get_text_from_url(url)

    if text_content:
        #Виконання MapReduce на вхідному тексті
        result = map_reduce(text_content)

        print("Word count result (first 20 pairs):", list(result.items())[:20])

        #Візуалізація результатів
        visualize_top_words(result)
    else:
        print("Failed to retrieve text for processing.")