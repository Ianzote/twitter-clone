# Twitter Clone — Projeto Final

Clone funcional do Twitter: cadastro, login, perfil, seguir/seguidores, feed de quem você segue, postagens, curtidas e comentários. Back-end Django REST + front em HTML/CSS/JS.

## Como rodar
```
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```
Abra http://localhost:8000 — crie conta, poste e siga outros usuários.

## CI/CD
GitHub Actions roda testes, cobertura e flake8 a cada push/PR (`ci.yml`) e o deploy a partir da main (`cd.yml`, Heroku com Gunicorn + WhiteNoise).
