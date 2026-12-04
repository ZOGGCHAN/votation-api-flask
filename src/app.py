from flask import Flask, jsonify, request
from flask_sqlalchemy import SQLAlchemy
import os 

app = Flask(__name__)

app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL', 'postgresql+psycopg2://postgres:1945@localhost:5432/votation')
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

# ==================== CANDIDATOS ====================
@app.route("/candidates", methods=["GET", "POST"])
def handle_candidates():
    if request.method == "POST":
        data = request.get_json()
        name = data.get("name")
        party = data.get("party")
        
        if not name:
            return jsonify({"error": "El nombre del candidato es obligatorio"}), 400
            
        nuevo_candidato = CandidatesModel(name=name, party=party)
        db.session.add(nuevo_candidato)
        db.session.commit()
        return jsonify({"message": "Candidato registrado con éxito", "id": nuevo_candidato.id}), 201
    else:
        candidates = CandidatesModel.query.all()
        result = [{
            "id": c.id,
            "name": c.name,
            "party": c.party,
            "votes": c.votes
        } for c in candidates]
        return jsonify(result), 200

@app.route("/candidates/<int:id>", methods=["GET", "DELETE"])
def candidate_detail(id):
    candidate = CandidatesModel.query.get_or_404(id)
    if request.method == "DELETE":
        db.session.delete(candidate)
        db.session.commit()
        return jsonify({"message": "Candidato eliminado con éxito"}), 200
    return jsonify({
        "id": candidate.id,
        "name": candidate.name,
        "party": candidate.party,
        "votes": candidate.votes
    }), 200

# ==================== VOTANTES ====================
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
        result = [{
            "id": v.id,
            "name": v.name,
            "email": v.email,
            "has_voted": v.has_voted
        } for v in voters_list]
        return jsonify(result), 200

@app.route("/voters/<int:id>", methods=["GET", "DELETE"])
def voter_detail(id):
    voter = VoterModel.query.get_or_404(id)
    if request.method == "DELETE":
        db.session.delete(voter)
        db.session.commit()
        return jsonify({"message": "Votante eliminado con éxito"}), 200
    return jsonify({
        "id": voter.id,
        "name": voter.name,
        "email": voter.email,
        "has_voted": voter.has_voted
    }), 200

# ==================== VOTOS Y ESTADÍSTICAS ====================
@app.route("/votes", methods=['POST', 'GET'])     
def handle_votes(): 
    if request.method == "POST":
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
    else:
        votes = VoteModel.query.all()
        result = [{
            "id": vote.id,
            "voter_id": vote.voter_id,
            "candidate_id": vote.candidate_id,
            "created_at": vote.created_at
        } for vote in votes]
        return jsonify(result), 200

@app.route("/votes/statistics", methods=["GET"])
def vote_statistics():
    total_votes = VoteModel.query.count()
    total_voters_voted = VoterModel.query.filter_by(has_voted=True).count()
    
    candidates = CandidatesModel.query.all()
    candidate_stats = []
    
    for c in candidates:
        percentage = (c.votes / total_votes * 100) if total_votes > 0 else 0.0
        candidate_stats.append({
            "candidate_id": c.id,
            "name": c.name,
            "party": c.party,
            "votes": c.votes,
            "percentage": round(percentage, 2)
        })
        
    return jsonify({
        "total_votes_cast": total_votes,
        "total_voters_who_voted": total_voters_voted,
        "candidates": candidate_stats
    }), 200

if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(debug=True, port=5000)