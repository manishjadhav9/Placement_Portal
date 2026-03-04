from flask import Blueprint, jsonify, request
from extensions import db
from models import User, CompanyProfile, PlacementDrive, StudentProfile, Application
from flask_jwt_extended import jwt_required, get_jwt
from redis_cache import cache_get, cache_set

admin_bp = Blueprint('admin', __name__, url_prefix='/api/admin')

def admin_required():
    claims = get_jwt()
    if claims.get('role') != 'admin':
        return jsonify({"message": "Admin access required"}), 403
    return None

@admin_bp.before_request
@jwt_required()
def before_request():
    return admin_required()

@admin_bp.route('/dashboard', methods=['GET'])
def get_dashboard_stats():
    cache_key = 'admin_dashboard_stats'
    cached_stats = cache_get(cache_key)
    if cached_stats:
        return jsonify(cached_stats), 200

    total_students = User.query.filter_by(role='student').count()
    total_companies = User.query.filter_by(role='company').count()
    total_drives = PlacementDrive.query.count()
    
    stats = {
        "total_students": total_students,
        "total_companies": total_companies,
        "total_drives": total_drives
    }
    cache_set(cache_key, stats, ex=60) # Cache for 60s
    return jsonify(stats), 200

@admin_bp.route('/companies', methods=['GET'])
def get_companies():
    companies = CompanyProfile.query.all()
    result = []
    for c in companies:
        result.append({
            "id": c.id,
            "company_name": c.company_name,
            "hr_contact": c.hr_contact,
            "website": c.website,
            "is_approved": c.is_approved,
            "user_id": c.user_id,
            "is_blacklisted": c.user.is_blacklisted
        })
    return jsonify(result), 200

@admin_bp.route('/companies/<int:id>/approve', methods=['POST'])
def approve_company(id):
    company = CompanyProfile.query.get_or_404(id)
    company.is_approved = True
    db.session.commit()
    return jsonify({"message": "Company approved successfully"}), 200

@admin_bp.route('/drives', methods=['GET'])
def get_drives():
    drives = PlacementDrive.query.all()
    result = []
    for d in drives:
        result.append({
            "id": d.id,
            "company_name": d.company.company_name,
            "job_title": d.job_title,
            "status": d.status,
            "application_deadline": d.application_deadline.isoformat() if d.application_deadline else None
        })
    return jsonify(result), 200

@admin_bp.route('/drives/<int:id>/approve', methods=['POST'])
def approve_drive(id):
    drive = PlacementDrive.query.get_or_404(id)
    drive.status = 'Approved'
    db.session.commit()
    return jsonify({"message": "Drive approved successfully"}), 200

@admin_bp.route('/users/<int:user_id>/blacklist', methods=['POST'])
def toggle_blacklist_user(user_id):
    user = User.query.get_or_404(user_id)
    if user.role == 'admin':
        return jsonify({"message": "Cannot blacklist admin"}), 400
    user.is_blacklisted = not user.is_blacklisted
    db.session.commit()
    status = "blacklisted" if user.is_blacklisted else "whitelisted"
    return jsonify({"message": f"User {status} successfully"}), 200

@admin_bp.route('/students', methods=['GET'])
def get_students():
    students = StudentProfile.query.all()
    result = []
    for s in students:
        result.append({
            "id": s.id,
            "full_name": s.full_name,
            "branch": s.branch,
            "cgpa": s.cgpa,
            "graduation_year": s.graduation_year,
            "user_id": s.user_id,
            "is_blacklisted": s.user.is_blacklisted
        })
    return jsonify(result), 200
