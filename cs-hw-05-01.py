import asyncio
import argparse
import logging
from aiopath import AsyncPath
import aioshutil

#Налаштовуємо логування
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

async def copy_file(source: AsyncPath, destination: AsyncPath):
    """
    Асинхронно копіює файл до вказаного місця призначення.
    """
    try:
        #Створюємо батьківські папки, якщо їх не існує
        await destination.parent.mkdir(parents=True, exist_ok=True)
        #Копіюємо файл
        await aioshutil.copy(source, destination)
        logging.info(f"Файл '{source.name}' успішно скопійовано до '{destination.parent}'")
    except Exception as e:
        logging.error(f"Помилка при копіюванні файлу '{source.name}': {e}")

async def read_folder(source: AsyncPath):
    """
    Рекурсивно читає файли у вихідній папці та повертає їх список.
    """
    files = []
    async for item in source.iterdir():
        if await item.is_dir():
            #Якщо це папка, рекурсивно додаємо файли з неї
            files.extend(await read_folder(item))
        elif await item.is_file():
            #Якщо це файл, додаємо його до списку
            files.append(item)
    return files

async def sort_file(file: AsyncPath, output: AsyncPath):
    """
    Копіює один файл у відповідну підпапку на основі його розширення.
    """
    try:
        #Визначаємо розширення файлу або папку 'no_extension'
        file_extension = file.suffix.lstrip('.') if file.suffix else 'no_extension'
        destination_folder = output / file_extension
        destination_file = destination_folder / file.name
        
        #Створюємо папку призначення, якщо її не існує
        await destination_folder.mkdir(parents=True, exist_ok=True)
        
        #Копіюємо файл асинхронно
        await aioshutil.copy(file, destination_file)
        logging.info(f"Файл '{file.name}' успішно скопійовано до '{destination_folder}'")
    except Exception as e:
        logging.error(f"Помилка при копіюванні файлу '{file.name}': {e}")

async def main():
    """
    Головна асинхронна функція для запуску сортування.
    """
    parser = argparse.ArgumentParser(description="Асинхронно сортує файли за розширенням.")
    parser.add_argument('source', type=str, help="Вихідна папка з файлами.")
    parser.add_argument('-o', '--output', type=str, default='sorted_files', help="Папка, куди будуть скопійовані файли.")

    args = parser.parse_args()

    source_path = AsyncPath(args.source)
    output_path = AsyncPath(args.output)

    if not await source_path.exists():
        logging.error(f"Вихідна папка '{source_path}' не існує.")
        return

    logging.info(f"Починаємо асинхронне сортування з папки '{source_path}' до папки '{output_path}'")
    
    #Читаємо всі файли асинхронно
    files_to_sort = await read_folder(source_path)

    #Створюємо та запускаємо завдання для сортування кожного файлу
    if files_to_sort:
        tasks = [sort_file(file, output_path) for file in files_to_sort]
        await asyncio.gather(*tasks)
    else:
        logging.info("Не знайдено жодного файлу для сортування.")

    logging.info("Сортування завершено!")

if __name__ == "__main__":
    asyncio.run(main())