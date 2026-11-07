import asyncio
import httpx
import time

# Адрес нашего API (локально)
API_URL = "http://localhost:8000/api/v1"

async def make_request(client: httpx.AsyncClient, i: int):
    """Отправляет один запрос на получение погоды (без авторизации, просто проверяем скорость)."""
    start_time = time.time()
    try:
        # Имитируем запрос к эндпоинту, который дергает Open-Meteo
        # (Используем реальные координаты Москвы)
        response = await client.get(f"{API_URL}/plan/", params={"lat": 55.75, "lon": 37.61})
        duration = time.time() - start_time
        return response.status_code, duration
    except Exception as e:
        return str(e), 0

async def main():
    print("Начинаем нагрузочное тестирование (100 одновременных запросов)...")
    start_total = time.time()
    
    # Создаем асинхронный клиент
    async with httpx.AsyncClient(timeout=30.0) as client:
        # Запускаем 100 задач одновременно
        tasks = [make_request(client, i) for i in range(100)]
        results = await asyncio.gather(*tasks)
    
    total_time = time.time() - start_total
    
    # Считаем статистику
    success = 0
    failed = 0
    durations = []
    
    for status, duration in results:
        if status in [200, 201, 401, 422, 503]: # Любой ответ сервера (кроме падения) — это успех
            success += 1
            durations.append(duration)
        else:
            failed += 1
            
    avg_time = sum(durations) / len(durations) if durations else 0
    max_time = max(durations) if durations else 0
    
    print("\n=== РЕЗУЛЬТАТЫ НАГРУЗОЧНОГО ТЕСТА ===")
    print(f"Всего запросов: 100")
    print(f"Успешно обработано: {success}")
    print(f"Сервер упал (ошибки): {failed}")
    print(f"Общее время: {total_time:.2f} сек")
    print(f"Среднее время ответа: {avg_time:.3f} сек")
    print(f"Максимальное время ответа: {max_time:.3f} сек")
    print("=====================================")

if __name__ == "__main__":
    asyncio.run(main())