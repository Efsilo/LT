from flask import Flask, request, jsonify
from sqlalchemy import false

from models import db, Advertisement
from datetime import datetime

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///ads.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['JSON_AS_ASCII'] = False

db.init_app(app)

with app.app_context():
    db.create_all()


@app.route('/ads', methods=['POST'])
def create_ad():
    try:
        data = request.get_json()

        if not data or 'title' not in data or 'description' not in data or 'owner' not in data:
            return jsonify({"error": "Поля 'title', 'description' и 'owner' обязательны"}), 400

        new_ad = Advertisement(
            title=data['title'],
            description=data['description'],
            owner=data['owner']
        )

        db.session.add(new_ad)
        db.session.commit()

        return jsonify(new_ad.to_dict()), 201

    except Exception as e:

        db.session.rollback()
        return jsonify({"error": str(e)}), 500


@app.route('/ads', methods=['GET'])
def get_all_ads():
    try:
        ads = Advertisement.query.order_by(Advertisement.created_at.desc()).all()
        return jsonify([ad.to_dict() for ad in ads]), 200
    except Exception as e:
        return jsonify({"error": "Внутренняя ошибка сервера"}), 500


@app.route('/ads/<ad_id>', methods=['GET'])
def get_ad(ad_id):
    try:
        ad = Advertisement.query.get(ad_id)

        if not ad:
            return jsonify({"error": "Объявление не найдено"}), 404

        return jsonify(ad.to_dict()), 200
    except Exception as e:
        return jsonify({"error": "Внутренняя ошибка сервера"}), 500


@app.route('/ads/<ad_id>', methods=['PUT'])
def update_ad(ad_id):
    try:
        ad = Advertisement.query.get(ad_id)

        if not ad:
            return jsonify({"error": "Объявление не найдено"}), 404

        data = request.get_json()

        if not data:
            return jsonify({"error": "Нет данных для обновления"}), 400

        if 'title' in data:
            ad.title = data['title']
        if 'description' in data:
            ad.description = data['description']
        if 'owner' in data:
            ad.owner = data['owner']

        db.session.commit()

        return jsonify(ad.to_dict()), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({"error": "Внутренняя ошибка сервера"}), 500


@app.route('/ads/<ad_id>', methods=['DELETE'])
def delete_ad(ad_id):
    try:
        ad = Advertisement.query.get(ad_id)

        if not ad:
            return jsonify({"error": "Объявление не найдено"}), 404

        db.session.delete(ad)
        db.session.commit()

        return '', 204

    except Exception as e:
        db.session.rollback()
        return jsonify({"error": "Внутренняя ошибка сервера"}), 500


@app.route('/', methods=['GET'])
def index():
    return jsonify({
        "message": "REST API для объявлений",
        "endpoints": {
            "POST /ads": "Создать объявление - требуется JSON с полями title, description, owner",
            "GET /ads": "Получить все объявления",
            "GET /ads/<id>": "Получить объявление по ID",
            "PUT /ads/<id>": "Обновить объявление",
            "DELETE /ads/<id>": "Удалить объявление"
        },
        "note": "Для тестирования через веб-интерфейс перейдите на /ui"
    }), 200


@app.route('/ui', methods=['GET'])
def ui():
    return '''
<!DOCTYPE html>
<html>
<head>
    <title>Тестирование API объявлений</title>
    <meta charset="utf-8">
    <style>
        body { font-family: Arial; margin: 20px; }
        .section { border: 1px solid #ccc; margin: 10px; padding: 10px; border-radius: 5px; }
        button { margin: 5px; padding: 5px 10px; cursor: pointer; }
        input, textarea { margin: 5px; padding: 5px; width: 300px; }
        pre { background: #f4f4f4; padding: 10px; border-radius: 5px; }
        .error { color: red; }
        .success { color: green; }
    </style>
</head>
<body>
    <h1>API для объявлений (Flask + SQLite)</h1>

    <div class="section">
        <h2>1. Создать объявление (POST)</h2>
        <input type="text" id="title" placeholder="Заголовок">

        <input type="text" id="desc" placeholder="Описание">

        <input type="text" id="owner" placeholder="Владелец">

        <button onclick="createAd()">Создать</button>
        <div id="postResult"></div>
    </div>

    <div class="section">
        <h2>2. Получить все объявления (GET)</h2>
        <button onclick="getAllAds()">Получить все</button>
        <pre id="getAllResult"></pre>
    </div>

    <div class="section">
        <h2>3. Получить одно объявление (GET)</h2>
        <input type="text" id="getOneId" placeholder="ID объявления">
        <button onclick="getOneAd()">Получить</button>
        <pre id="getOneResult"></pre>
    </div>

    <div class="section">
        <h2>4. Редактировать объявление (PUT)</h2>
        <input type="text" id="updateId" placeholder="ID объявления">

        <input type="text" id="newTitle" placeholder="Новый заголовок">

        <input type="text" id="newDesc" placeholder="Новое описание">

        <button onclick="updateAd()">Обновить</button>
        <div id="updateResult"></div>
    </div>

    <div class="section">
        <h2>5. Удалить объявление (DELETE)</h2>
        <input type="text" id="deleteId" placeholder="ID объявления">
        <button onclick="deleteAd()">Удалить</button>
        <div id="deleteResult"></div>
    </div>

    <script>
        const API_URL = 'http://127.0.0.1:5000/ads';

        async function createAd() {
            const title = document.getElementById('title').value;
            const desc = document.getElementById('desc').value;
            const owner = document.getElementById('owner').value;

            if (!title || !desc || !owner) {
                document.getElementById('postResult').innerHTML = '<p class="error">Заполните все поля!</p>';
                return;
            }

            const data = {title: title, description: desc, owner: owner};

            try {
                const response = await fetch(API_URL, {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify(data)
                });
                const result = await response.json();
                if (response.ok) {
                    document.getElementById('postResult').innerHTML = '<pre class="success">' + JSON.stringify(result, null, 2) + '</pre>';
                    document.getElementById('title').value = '';
                    document.getElementById('desc').value = '';
                    document.getElementById('owner').value = '';
                } else {
                    document.getElementById('postResult').innerHTML = '<p class="error">Ошибка: ' + JSON.stringify(result) + '</p>';
                }
            } catch (error) {
                document.getElementById('postResult').innerHTML = '<p class="error">Ошибка подключения: ' + error + '</p>';
            }
        }

        async function getAllAds() {
            try {
                const response = await fetch(API_URL);
                const result = await response.json();
                document.getElementById('getAllResult').innerHTML = JSON.stringify(result, null, 2);
            } catch (error) {


document.getElementById('getAllResult').innerHTML = '<p class="error">Ошибка: ' + error + '</p>';
            }
        }

        async function getOneAd() {
            const id = document.getElementById('getOneId').value;
            if (!id) {
                document.getElementById('getOneResult').innerHTML = '<p class="error">Введите ID объявления</p>';
                return;
            }
            try {
                const response = await fetch(`${API_URL}/${id}`);
                const result = await response.json();
                document.getElementById('getOneResult').innerHTML = JSON.stringify(result, null, 2);
            } catch (error) {
                document.getElementById('getOneResult').innerHTML = '<p class="error">Ошибка: ' + error + '</p>';
            }
        }

        async function updateAd() {
            const id = document.getElementById('updateId').value;
            if (!id) {
                document.getElementById('updateResult').innerHTML = '<p class="error">Введите ID объявления</p>';
                return;
            }
            const data = {};
            const newTitle = document.getElementById('newTitle').value;
            const newDesc = document.getElementById('newDesc').value;
            if (newTitle) data.title = newTitle;
            if (newDesc) data.description = newDesc;

            try {
                const response = await fetch(`${API_URL}/${id}`, {
                    method: 'PUT',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify(data)
                });
                const result = await response.json();
                document.getElementById('updateResult').innerHTML = '<pre>' + JSON.stringify(result, null, 2) + '</pre>';
            } catch (error) {
                document.getElementById('updateResult').innerHTML = '<p class="error">Ошибка: ' + error + '</p>';
            }
        }

        async function deleteAd() {
            const id = document.getElementById('deleteId').value;
            if (!id) {
                document.getElementById('deleteResult').innerHTML = '<p class="error">Введите ID объявления</p>';
                return;
            }
            try {
                const response = await fetch(`${API_URL}/${id}`, {
                    method: 'DELETE'
                });
                if (response.status === 204) {
                    document.getElementById('deleteResult').innerHTML = '<p class="success">Объявление удалено</p>';
                } else {
                    const result = await response.json();
                    document.getElementById('deleteResult').innerHTML = '<pre>' + JSON.stringify(result, null, 2) + '</pre>';
                }
            } catch (error) {
                document.getElementById('deleteResult').innerHTML = '<p class="error">Ошибка: ' + error + '</p>';
            }
        }
    </script>
</body>
</html>
    ''', 200


if __name__ == '__main__':
    app.run(debug=True, port=5000)