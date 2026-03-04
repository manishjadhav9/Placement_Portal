from flask import Blueprint, jsonify, request
from extensions import db
from models import User, StudentProfile, PlacementDrive, Application
from flask_jwt_extended import jwt_required, get_jwt_identity, get_jwt
from celery_tasks import export_student_applications_csv

student_bp = Blueprint('student', __name__, url_prefix='/api/student')

def student_required():
    claims = get_jwt()
    if claims.get('role') != 'student':
        return jsonify({"message": "Student access required"}), 403
    return None

@student_bp.before_request
@jwt_required()
def before_request():
    return student_required()

@student_bp.route('/profile', methods=['GET', 'PUT'])
def profile():
    user_id = get_jwt_identity()
    profile = StudentProfile.query.filter_by(user_id=user_id).first()
    
    if request.method == 'GET':
        if not profile:
            return jsonify({"message": "Profile not found"}), 404
        return jsonify({
            "full_name": profile.full_name,
            "branch": profile.branch,
            "cgpa": profile.cgpa,
            "graduation_year": profile.graduation_year,
            "resume_path": profile.resume_path
        }), 200
        
    if request.method == 'PUT':
        data = request.get_json()
        if profile:
            profile.full_name = data.get('full_name', profile.full_name)
            profile.branch = data.get('branch', profile.branch)
            profile.cgpa = data.get('cgpa', profile.cgpa)
            profile.graduation_year = data.get('graduation_year', profile.graduation_year)
            # resume_path upload could be handled separately, just updating path info here
            profile.resume_path = data.get('resume_path', profile.resume_path)
            db.session.commit()
            return jsonify({"message": "Profile updated successfully"}), 200

@student_bp.route('/drives', methods=['GET'])
def drives():
    # Only show approved drives
    drives = PlacementDrive.query.filter_by(status='Approved').all()
    result = []
    for d in drives:
        result.append({
            "id": d.id,
            "company_name": d.company.company_name,
            "job_title": d.job_title,
            "job_description": d.job_description,
            "eligibility_branch": d.eligibility_branch,
            "eligibility_cgpa": d.eligibility_cgpa,
            "application_deadline": d.application_deadline.isoformat() if d.application_deadline else None
        })
    return jsonify(result), 200

@student_bp.route('/drives/<int:drive_id>/apply', methods=['POST'])
def apply_to_drive(drive_id):
    user_id = get_jwt_identity()
    profile = StudentProfile.query.filter_by(user_id=user_id).first()
    
    drive = PlacementDrive.query.get_or_404(drive_id)
    if drive.status != 'Approved':
        return jsonify({"message": "Cannot apply to unapproved drive"}), 400

    # Check eligibility (simplified for now)
    if profile.cgpa < drive.eligibility_cgpa or profile.branch not in drive.eligibility_branch:
        return jsonify({"message": "Not eligible for this drive"}), 400
        
    # Check if already applied
    existing_app = Application.query.filter_by(student_id=profile.id, drive_id=drive_id).first()
    if existing_app:
        return jsonify({"message": "Already applied to this drive"}), 400

    new_app = Application(
        student_id=profile.id,
        drive_id=drive_id
    )
    db.session.add(new_app)
    db.session.commit()
    return jsonify({"message": "Successfully applied to the drive"}), 201

@student_bp.route('/applications', methods=['GET'])
def get_applications():
    user_id = get_jwt_identity()
    profile = StudentProfile.query.filter_by(user_id=user_id).first()
    
    applications = Application.query.filter_by(student_id=profile.id).all()
    result = []
    for app in applications:
        result.append({
            "id": app.id,
            "company_name": app.drive.company.company_name,
            "job_title": app.drive.job_title,
            "status": app.status,
            "applied_on": app.applied_on.isoformat()
        })
    return jsonify(result), 200

@student_bp.route('/export', methods=['POST'])
def export_applications_csv():
    user_id = get_jwt_identity()
    profile = StudentProfile.query.filter_by(user_id=user_id).first()
    
    task = export_student_applications_csv.delay(profile.id)
    return jsonify({"message": "Export batch job initiated! We will alert you when it's done.", "task_id": task.id}), 202

