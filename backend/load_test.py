import asyncio
import httpx
import time

API_URL = "http://backend:8000/health"

async def make_request(client: httpx.AsyncClient, semaphore: asyncio.Semaphore):
    async with semaphore:
        start_time = time.time()
        try:
            response = await client.get(API_URL)
            duration = time.time() - start_time
            return response.status_code, duration
        except Exception:
            return "ERROR", 0

async def run_stage(stage_name: str, total_requests: int, concurrent_limit: int):
    print(f"\n--- ЭТАП: {stage_name} ---")
    print(f"Отправляем {total_requests} запросов, одновременно держим {concurrent_limit}...")
    
    start_total = time.time()
    semaphore = asyncio.Semaphore(concurrent_limit)
    # Увеличиваем лимиты клиента, чтобы он мог открыть нужное количество соединений
    limits = httpx.Limits(max_connections=concurrent_limit + 50, max_keepalive_connections=concurrent_limit)
    
    async with httpx.AsyncClient(timeout=5.0, limits=limits) as client:
        tasks = [make_request(client, semaphore) for _ in range(total_requests)]
        results = await asyncio.gather(*tasks)
    
    total_time = time.time() - start_total
    success = sum(1 for status, _ in results if status == 200)
    failed = total_requests - success
    durations = [d for s, d in results if s == 200]
    avg_time = sum(durations) / len(durations) if durations else 0
    
    print(f"Результат: Успешно={success}, Ошибок={failed}, Время={total_time:.2f}с, Среднее время ответа={avg_time:.4f}с")

async def main():
    # Этап 1: Легкая нагрузка (1000 запросов, по 50 одновременно)
    await run_stage("Легкая нагрузка (1000)", 1000, 50)
    
    # Этап 2: Средняя нагрузка (3000 запросов, по 100 одновременно)
    await run_stage("Средняя нагрузка (3000)", 3000, 100)

    # Этап 3: Поиск границы падения (5000 запросов, по 500 одновременно)
    await run_stage("Граница падения (5000)", 5000, 500)

    # Этап 4: Проверка 10 000 запросов, но с безопасным лимитом в 450 одновременных
    await run_stage("Максимальная нагрузка (10000)", 10000, 450)

if __name__ == "__main__":
    asyncio.run(main())