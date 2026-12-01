import asyncio
import httpx
import time

# Внутри Docker-сети обращаемся к сервису по имени 'backend'
API_URL = "http://backend:8000/health"

async def make_request(client: httpx.AsyncClient):
    start_time = time.time()
    try:
        response = await client.get(API_URL)
        duration = time.time() - start_time
        return response.status_code, duration
    except Exception as e:
        print(f"ОШИБКА: {e}")
        return 0, 0

async def main():
    print("Начинаем нагрузочное тестирование (100 одновременных запросов)...")
    start_total = time.time()
    
    async with httpx.AsyncClient(timeout=5.0) as client:
        # Запускаем 100 запросов одновременно
        tasks = [make_request(client) for _ in range(100)]
        results = await asyncio.gather(*tasks)
    
    total_time = time.time() - start_total
    
    success = sum(1 for status, _ in results if status == 200)
    failed = 100 - success
    durations = [d for s, d in results if s == 200]
            
    avg_time = sum(durations) / len(durations) if durations else 0
    
    print("\n=== РЕЗУЛЬТАТЫ НАГРУЗОЧНОГО ТЕСТА ===")
    print(f"Всего запросов: 100")
    print(f"Успешно обработано: {success}")
    print(f"Ошибок: {failed}")
    print(f"Общее время: {total_time:.2f} сек")
    print(f"Среднее время ответа: {avg_time:.4f} сек")
    print("=====================================")

if __name__ == "__main__":
    asyncio.run(main())