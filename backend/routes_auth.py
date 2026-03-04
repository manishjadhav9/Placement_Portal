from flask import Blueprint, request, jsonify
from extensions import db, jwt
from models import User, StudentProfile, CompanyProfile
from flask_jwt_extended import create_access_token

auth_bp = Blueprint('auth', __name__, url_prefix='/api/auth')

@auth_bp.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')

    user = User.query.filter_by(username=username).first()
    if not user or not user.check_password(password):
        return jsonify({"message": "Invalid username or password"}), 401

    if not user.is_active:
        return jsonify({"message": "Account is deactivated"}), 403

    if user.is_blacklisted:
        return jsonify({"message": "Account is blacklisted"}), 403

    # Include role in the token
    access_token = create_access_token(identity=user.id, additional_claims={"role": user.role})
    
    return jsonify({
        "message": "Login successful",
        "access_token": access_token,
        "user": {
            "id": user.id,
            "username": user.username,
            "role": user.role
        }
    }), 200

@auth_bp.route('/register/student', methods=['POST'])
def register_student():
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')
    full_name = data.get('full_name')
    branch = data.get('branch')
    cgpa = data.get('cgpa')
    graduation_year = data.get('graduation_year')

    if User.query.filter_by(username=username).first():
        return jsonify({"message": "Username already exists"}), 400

    new_user = User(username=username, role='student')
    new_user.set_password(password)

    db.session.add(new_user)
    db.session.flush() # get new_user id

    student_profile = StudentProfile(
        user_id=new_user.id,
        full_name=full_name,
        branch=branch,
        cgpa=float(cgpa) if cgpa else 0.0,
        graduation_year=int(graduation_year) if graduation_year else 0
    )
    db.session.add(student_profile)
    db.session.commit()

    return jsonify({"message": "Student registered successfully"}), 201

@auth_bp.route('/register/company', methods=['POST'])
def register_company():
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')
    company_name = data.get('company_name')
    hr_contact = data.get('hr_contact')
    website = data.get('website', '')

    if User.query.filter_by(username=username).first():
        return jsonify({"message": "Username already exists"}), 400

    new_user = User(username=username, role='company')
    new_user.set_password(password)

    db.session.add(new_user)
    db.session.flush() # get new_user id

    company_profile = CompanyProfile(
        user_id=new_user.id,
        company_name=company_name,
        hr_contact=hr_contact,
        website=website,
        is_approved=False # Requires admin approval
    )
    db.session.add(company_profile)
    db.session.commit()

    return jsonify({"message": "Company registered successfully and pending admin approval"}), 201
