import asyncio
import aiohttp
import aiosqlite

BASE_URL = 'https://www.swapi.tech/api/people'

async def fetch_json(session, url):
    async with session.get(url) as resp:
        resp.raise_for_status()
        return await resp.json()

async def get_person_data(session, uid):
    url = f'{BASE_URL}/{uid}'
    data = await fetch_json(session, url)
    props = data['result']['properties']
    return {
        'id': int(data['result']['uid']),
        'name': props['name'],
        'birth_year': props['birth_year'],
        'eye_color': props['eye_color'],
        'gender': props['gender'],
        'hair_color': props['hair_color'],
        'homeworld': props['homeworld'],
        'mass': props['mass'],
        'skin_color': props['skin_color']
    }

async def insert_person(db, person):
    await db.execute('''
        INSERT OR REPLACE INTO characters (id, name, birth_year, eye_color, gender, hair_color, homeworld, mass, skin_color)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (person['id'], person['name'], person['birth_year'], person['eye_color'], person['gender'],
          person['hair_color'], person['homeworld'], person['mass'], person['skin_color']))

async def main():
    async with aiohttp.ClientSession() as session:
        # Получаем первую страницу для определения общего количества страниц
        page1 = await fetch_json(session, f'{BASE_URL}?page=1&limit=10')
        total_pages = page1['total_pages']
        uids = [r['uid'] for r in page1['results']]

        # Асинхронно получаем остальные страницы, если они есть
        if total_pages > 1:
            page_tasks = [fetch_json(session, f'{BASE_URL}?page={p}&limit=10') for p in range(2, total_pages + 1)]
            pages = await asyncio.gather(*page_tasks)
            for pg in pages:
                uids.extend([r['uid'] for r in pg['results']])

        # Асинхронно получаем данные по всем персонажам
        person_tasks = [get_person_data(session, uid) for uid in uids]
        persons = await asyncio.gather(*person_tasks)

    # Асинхронно подключаемся к БД и вставляем данные
    async with aiosqlite.connect('sw_characters.db') as db:
        for person in persons:
            await insert_person(db, person)
        await db.commit()

if __name__ == '__main__':
    asyncio.run(main())