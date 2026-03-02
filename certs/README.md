Coloque aqui o certificado raiz/intermediário da sua rede corporativa em formato .crt.

Exemplo:

- certs/corporate-root.crt

Depois rode:

- docker compose up -d --build --remove-orphans
- docker compose exec ollama ollama pull qwen2.5-coder:7b
