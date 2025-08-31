"""
This module takes care of starting the API Server, Loading the DB and Adding the endpoints
"""
import os
from flask import Flask, request, jsonify
from flask_migrate import Migrate
from flask_cors import CORS
from utils import APIException, generate_sitemap
from admin import setup_admin
from models import db, Users, Planets, Peoples, FavoritePlanets, FavoritePeoples
# from models import Person

app = Flask(__name__)
app.url_map.strict_slashes = False

db_url = os.getenv("DATABASE_URL")
if db_url is not None:
    app.config['SQLALCHEMY_DATABASE_URI'] = db_url.replace(
        "postgres://", "postgresql://")
else:
    app.config['SQLALCHEMY_DATABASE_URI'] = "sqlite:////tmp/test.db"
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

MIGRATE = Migrate(app, db)
db.init_app(app)
CORS(app)
setup_admin(app)

@app.errorhandler(APIException)
def handle_invalid_usage(error):
    return jsonify(error.to_dict()), error.status_code

############################################################# END API #############################################################


@app.route('/')
def sitemap():
    return generate_sitemap(app)

@app.route('/Peoples', methods=['GET'])
def get_peoples():
    all_peoples = Peoples.query.all()
    results = list(map(lambda Peoples: Peoples.serialize(), all_peoples))

    return jsonify(results), 200

@app.route('/people/<int:people_id>', methods=['GET'])
def get_person(people_id):
    person = Peoples.query.get(people_id)
    if not person:
        return jsonify({"error": "Character not found"}), 404
    return jsonify(person.serialize()), 200




@app.route('/Planets', methods=['GET'])
def get_planets():
    all_planets = Planets.query.all()
    results = list(map(lambda Planets: Planets.serialize(), all_planets))

    return jsonify(results), 200

@app.route('/Planets/<int:planet_id>', methods=['GET'])
def get_planets_id(planet_id):

    planet = Planets.query.filter_by(id=planet_id).first()

    return jsonify(planet.serialize()), 200



@app.route('/users', methods=['GET'])
def get_users():
    all_users = Users.query.all()
    results = list(map(lambda users: users.serialize(), all_users))

    return jsonify(results), 200

@app.route('/users/favorites', methods=['GET'])
def get_user_favorites():
    user_id = request.args.get("user_id", type=int)
    if not user_id:
        return jsonify({"error": "Missing user_id parameter"}), 400

    user = Users.query.get(user_id)
    if not user:
        return jsonify({"error": "User not found"}), 404

    favorite_characters = [{
        **f.people.serialize(),
        "reason": f.reason,
        "rating": f.rating
    } for f in user.favoritecharacters]

    favorite_planets = [{
        **f.planet.serialize(),
        "reason": f.reason,
        "rating": f.rating
    } for f in user.favoriteplanets]

    return jsonify({
        "favorite_characters": favorite_characters,
        "favorite_planets": favorite_planets
    }), 200



@app.route('/favorite/planet/<int:planet_id>', methods=['POST'])
def add_favorite_planet(planet_id):
    user_id = request.args.get("user_id", type=int)
    data = request.get_json() or {}

    if not user_id:
        return jsonify({"error": "Falta el ID de usuario"}), 400

    user = Users.query.get(user_id)
    planet = Planets.query.get(planet_id)

    if not user or not planet:
        return jsonify({"error": "Usuario o planeta no encontrado"}), 404

    fav = FavoritePlanets(user_id=user_id, planet_id=planet_id, reason=data.get("reason", ""), rating=data.get("rating", 5))
    db.session.add(fav)
    db.session.commit()

    return jsonify(fav.serialize()), 201

@app.route('/favorite/people/<int:people_id>', methods=['POST'])
def add_favorite_people(people_id):
    user_id = request.args.get("user_id", type=int)
    data = request.get_json() or {}

    if not user_id:
        return jsonify({"error": "Falta el ID de usuario"}), 400

    user = Users.query.get(user_id)
    person = Peoples.query.get(people_id)

    if not user or not person:
        return jsonify({"error": "Usuario o personaje no encontrado"}), 404

    fav = FavoritePeoples(user_id=user_id, people_id=people_id, reason=data.get("reason", ""), rating=data.get("rating", 5))
    db.session.add(fav)
    db.session.commit()

    return jsonify(fav.serialize()), 201



@app.route('/favorite/planet/<int:planet_id>', methods=['DELETE'])
def delete_favorite_planet(planet_id):
    user_id = request.args.get("user_id", type=int)

    if not user_id:
        return jsonify({"error": "Falta el ID de usuario"}), 400

    fav = FavoritePlanets.query.filter_by(user_id=user_id, planet_id=planet_id).first()
    if not fav:
        return jsonify({"error": "Favorito no encontrado"}), 404

    db.session.delete(fav)
    db.session.commit()
    return jsonify({"message": "Planeta favorito eliminado"}), 200

@app.route('/favorite/people/<int:people_id>', methods=['DELETE'])
def delete_favorite_people(people_id):
    user_id = request.args.get("user_id", type=int)

    if not user_id:
        return jsonify({"error": "Falta el ID de usuario"}), 400

    fav = FavoritePeoples.query.filter_by(user_id=user_id, people_id=people_id).first()
    if not fav:
        return jsonify({"error": "Favorito no encontrado"}), 404

    db.session.delete(fav)
    db.session.commit()
    return jsonify({"message": "Persona favorito eliminada"}), 200

############################################################# END API #############################################################

if __name__ == '__main__':
    PORT = int(os.environ.get('PORT', 3000))
    app.run(host='0.0.0.0', port=PORT, debug=False)
