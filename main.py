# Шаг 1. Соберите клиента с двумя режимами
import os
import json
import requests

REAL = os.getenv('REAL_LLM') == '1'
MODEL = os.getenv('OLLAMA_MODEL', 'qwen2.5:0.5b')
def ask(messages, temperature=0.2):
    payload = {'model': MODEL, 'messages': messages,
               'stream': False,
               'options': {'temperature': temperature, 'top_p': 0.9}}
    if not REAL:
        return {'message': {'content': '[ИМИТАЦИЯ] ' +
                    messages[-1]['content']}, 'mode': 'mock'}
    # ВРЕМЕННО для Задания 2:
    response = requests.post('http://127.0.0.1:1/api/chat',
                             json=payload, timeout=90)
    response.raise_for_status()
    return response.json()

# Шаг 2. Сохраните историю
history = [{'role':'system','content':'Отвечай кратко.'}]
for question in ['Как сохранить игру?', 'А как загрузить её?', 'Как сделать резервную копию?']:
    history.append({'role':'user','content':question})
    try:
        data = ask(history)
        answer = data['message']['content']
        print(answer)
        history.append({'role':'assistant','content':answer})
    except (requests.RequestException, KeyError, ValueError) as e:
        history.pop()
        print('Ошибка API:', type(e).__name__)
        break
with open('dialog.json','w',encoding='utf-8') as f:
    json.dump({'mode':'real' if REAL else 'mock',
               'messages':history}, f, ensure_ascii=False, indent=2)
print('Сообщений:',len(history))

# Шаг 3. Проверьте параметры и формат
question = [{'role':'user','content':'Назови два способа учить Python.'}]
for temp in [0.2, 0.8]:
    try:
        data = ask(question, temp)
        print('temperature',temp, data['message']['content'])
    except (requests.RequestException, KeyError, ValueError):
        print('Нет корректного ответа сервера')
        break

    print("МИНИ-ЧЕЛЛЕНДЖ: Пограничный случай (пустой запрос)")
    print("="*50)
    edge_case_history = [{'role': 'user', 'content': ''}]
    try:
        data_edge = ask(edge_case_history, temperature=0.2)
        print(f"Результат пустого запроса: {repr(data_edge['message']['content'])}")
    except Exception as e:
        print(f"Сбой при пустом запросе: {type(e).__name__}")
        
        # Мини-челлендж: проверка запроса из пробелов
edge_case = [{'role':'user','content':'   '}]
try:
    data_edge = ask(edge_case, temperature=0.2)
    print("Результат edge-case:", repr(data_edge['message']['content']))
except Exception as e:
    print("Сбой при edge-case:", type(e).__name__)