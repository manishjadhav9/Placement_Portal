from flask import Blueprint, jsonify, request
from extensions import db
from models import User, CompanyProfile, PlacementDrive, Application
from flask_jwt_extended import jwt_required, get_jwt_identity, get_jwt
from datetime import datetime

company_bp = Blueprint('company', __name__, url_prefix='/api/company')

def company_required():
    claims = get_jwt()
    if claims.get('role') != 'company':
        return jsonify({"message": "Company access required"}), 403
    return None

@company_bp.before_request
@jwt_required()
def before_request():
    return company_required()

@company_bp.route('/profile', methods=['GET', 'PUT'])
def profile():
    user_id = get_jwt_identity()
    profile = CompanyProfile.query.filter_by(user_id=user_id).first()
    
    if request.method == 'GET':
        if not profile:
            return jsonify({"message": "Profile not found"}), 404
        return jsonify({
            "company_name": profile.company_name,
            "hr_contact": profile.hr_contact,
            "website": profile.website,
            "is_approved": profile.is_approved
        }), 200
        
    if request.method == 'PUT':
        data = request.get_json()
        if profile:
            profile.company_name = data.get('company_name', profile.company_name)
            profile.hr_contact = data.get('hr_contact', profile.hr_contact)
            profile.website = data.get('website', profile.website)
            db.session.commit()
            return jsonify({"message": "Profile updated successfully"}), 200

@company_bp.route('/drives', methods=['GET', 'POST'])
def drives():
    user_id = get_jwt_identity()
    profile = CompanyProfile.query.filter_by(user_id=user_id).first()
    
    if not profile.is_approved:
        return jsonify({"message": "Your profile is pending admin approval"}), 403

    if request.method == 'GET':
        drives = PlacementDrive.query.filter_by(company_id=profile.id).all()
        result = []
        for d in drives:
            result.append({
                "id": d.id,
                "job_title": d.job_title,
                "job_description": d.job_description,
                "eligibility_branch": d.eligibility_branch,
                "eligibility_cgpa": d.eligibility_cgpa,
                "application_deadline": d.application_deadline.isoformat() if d.application_deadline else None,
                "status": d.status
            })
        return jsonify(result), 200

    if request.method == 'POST':
        data = request.get_json()
        deadline_str = data.get('application_deadline')
        deadline = datetime.fromisoformat(deadline_str.replace('Z', '+00:00')) if deadline_str else datetime.utcnow()
        
        new_drive = PlacementDrive(
            company_id=profile.id,
            job_title=data.get('job_title'),
            job_description=data.get('job_description'),
            eligibility_branch=data.get('eligibility_branch'),
            eligibility_cgpa=float(data.get('eligibility_cgpa')),
            application_deadline=deadline
        )
        db.session.add(new_drive)
        db.session.commit()
        return jsonify({"message": "Placement drive created and pending admin approval"}), 201

@company_bp.route('/drives/<int:drive_id>/applications', methods=['GET'])
def get_applications(drive_id):
    user_id = get_jwt_identity()
    profile = CompanyProfile.query.filter_by(user_id=user_id).first()
    
    drive = PlacementDrive.query.get_or_404(drive_id)
    if drive.company_id != profile.id:
        return jsonify({"message": "Unauthorized"}), 403

    applications = Application.query.filter_by(drive_id=drive_id).all()
    result = []
    for app in applications:
        result.append({
            "id": app.id,
            "student_name": app.student.full_name,
            "branch": app.student.branch,
            "cgpa": app.student.cgpa,
            "status": app.status,
            "applied_on": app.applied_on.isoformat()
        })
    return jsonify(result), 200

@company_bp.route('/applications/<int:app_id>/status', methods=['PUT'])
def update_application_status(app_id):
    user_id = get_jwt_identity()
    profile = CompanyProfile.query.filter_by(user_id=user_id).first()
    
    app = Application.query.get_or_404(app_id)
    if app.drive.company_id != profile.id:
        return jsonify({"message": "Unauthorized"}), 403

    data = request.get_json()
    new_status = data.get('status')
    if new_status in ['Shortlisted', 'Selected', 'Rejected']:
        app.status = new_status
        db.session.commit()
        return jsonify({"message": f"Application status updated to {new_status}"}), 200
    
    return jsonify({"message": "Invalid status"}), 400
