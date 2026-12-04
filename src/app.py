from flask import Flask, jsonify, request
from flask_sqlalchemy import SQLAlchemy
import os 

app = Flask(__name__)

app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL', 'postgresql://postgres:1945@localhost:5432/votation')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

class VoterModel(db.Model):
    __tablename__ = 'voters'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False)
    has_voted = db.Column(db.Boolean, default=False, nullable=False) 

    def __repr__(self):
        return f"<Voter {self.name}>"

class CandidatesModel(db.Model):
    __tablename__ = 'candidates'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    party = db.Column(db.String(150), nullable=True)
    votes = db.Column(db.Integer, default=0, nullable=False) 

    def __repr__(self):
        return f"<Candidate {self.name}>"

class VoteModel(db.Model):
    __tablename__ = 'votes'
    
    id = db.Column(db.Integer, primary_key=True)
    voter_id = db.Column(db.Integer, db.ForeignKey('voters.id'), unique=True, nullable=False)
    candidate_id = db.Column(db.Integer, db.ForeignKey('candidates.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=db.func.current_timestamp()) 

    def __repr__(self):
        return f"<Vote id={self.id}>"

# Core Route
@app.route("/")
def index(): 
    return jsonify({"message": "Bienvenido al sistema de votaciones Newt Intech"})

@app.route("/candidates", methods=["GET"])
def get_candidates():
    candidates = CandidatesModel.query.all()
    result = []
    for candidate in candidates:
        result.append({
            "id": candidate.id,
            "name": candidate.name,
            "party": candidate.party,
            "votes": candidate.votes
        })
    return jsonify(result), 200

@app.route("/voters", methods=["POST", "GET"])
def voters(): 
    if request.method == "POST":
        data = request.get_json()
        name = data.get("name")
        email = data.get("email")
        
        if not name or not email:
            return jsonify({"error": "Nombre y correo son obligatorios"}), 400
            
        existing = VoterModel.query.filter_by(email=email).first()
        if existing:
            return jsonify({"error": "El votante ya está registrado"}), 400
            
        nuevo_votante = VoterModel(name=name, email=email)
        db.session.add(nuevo_votante)
        db.session.commit()
        
        return jsonify({"message": "Votante registrado con éxito", "id": nuevo_votante.id}), 201
        
    else: 
        voters_list = VoterModel.query.all()
        result = []
        for v in voters_list:
            result.append({
                "id": v.id,
                "name": v.name,
                "email": v.email,
                "has_voted": v.has_voted
            })
        return jsonify(result), 200

@app.route("/votes", methods=['POST'])     
def cast_vote(): 
    data = request.get_json()
    voter_id = data.get("voter_id")
    candidate_id = data.get("candidate_id")

 
    voter = VoterModel.query.get(voter_id)
    if voter is None: 
        return jsonify({"Error": "El votante no existe, ERROR '404'"}), 404

    if voter.has_voted == True: 
        return jsonify({"Error": "Ya has escogido a un candidato, ERROR '403'"}), 403

    candidate = CandidatesModel.query.get(candidate_id)
    if candidate is None:
        return jsonify({"Error": "El candidato no existe"}), 404

    new_vote = VoteModel(voter_id=voter_id, candidate_id=candidate_id)
    db.session.add(new_vote)
    
    voter.has_voted = True
    candidate.votes += 1
    
    db.session.commit()
    return jsonify({"message": "Voto registrado exitosamente"}), 201

if __name__ == "__main__":
    app.run(debug=True, port=5000)