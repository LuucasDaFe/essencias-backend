# Essências Backend

Este projeto é uma aplicação backend desenvolvida em Python utilizando o framework Flask. A aplicação fornece uma API para gerenciar usuários, produtos, carrinhos e pedidos.

## Estrutura do Projeto

```
essencias-backend
├── src
│   ├── main.py          # Ponto de entrada da aplicação
│   ├── models           # Modelos de dados
│   │   ├── user.py      # Modelo de usuário
│   │   ├── product.py   # Modelo de produto
│   │   ├── cart.py      # Modelo de carrinho
│   │   └── order.py     # Modelo de pedido
│   ├── routes           # Rotas da API
│   │   ├── user.py      # Rotas relacionadas ao usuário
│   │   ├── product.py   # Rotas relacionadas aos produtos
│   │   ├── cart.py      # Rotas relacionadas ao carrinho
│   │   └── order.py     # Rotas relacionadas aos pedidos
│   └── static           # Arquivos estáticos
│       └── index.html   # Página HTML estática
├── database              # Banco de dados
│   └── app.db           # Banco de dados SQLite
├── .gitignore            # Arquivo para ignorar arquivos no Git
└── README.md             # Documentação do projeto
```

## Instalação

1. Clone o repositório:
   ```
   git clone <URL_DO_REPOSITORIO>
   ```
2. Navegue até o diretório do projeto:
   ```
   cd essencias-backend
   ```
3. Instale as dependências:
   ```
   pip install -r requirements.txt
   ```

## Uso

Para iniciar a aplicação, execute o seguinte comando:

```
python src/main.py
```

A aplicação estará disponível em `http://localhost:5000`.

## Contribuição

Sinta-se à vontade para contribuir com melhorias ou correções. Faça um fork do repositório e envie um pull request com suas alterações.