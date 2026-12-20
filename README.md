# spec-lab-msc

Cada sesión pide una URL y una clave de OpenAI antes de continuar. Al enviarlas, indexa el corpus
con el modelo de embeddings indicado y crea una colección Chroma propia para esa sesión; esas mismas
credenciales se reutilizan después en el chat. La clave se conserva en el estado de la sesión, no
en el repositorio. Cada sesión nueva vuelve a indexar y puede generar costes de API.