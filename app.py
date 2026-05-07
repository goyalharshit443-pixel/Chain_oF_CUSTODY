"""
Professional Evidence Blockchain Management System
Enterprise-grade Flask application with database and cloud storage support
"""

import os
import json
import logging
import logging.handlers
import random
import hashlib
from datetime import datetime
from pathlib import Path
from io import BytesIO

from flask import Flask, request, redirect, url_for, render_template, send_file, session, jsonify
from flask_talisman import Talisman

# Import custom modules
from config import get_config
from database import get_database_backend
from storage import get_storage_backend
from blockchain import Blockchain, sha256_of_file
from auth import login_required, admin_required, authenticate_user


# ============================================================================
# INITIALIZATION
# ============================================================================

# Load configuration
config = get_config()

# Create Flask app
app = Flask(__name__, template_folder='templates', static_folder='static')
app.config.from_object(config)

# Initialize security headers
Talisman(app)

# Setup logging
os.makedirs('logs', exist_ok=True)
logging.basicConfig(
    level=getattr(logging, config.LOG_LEVEL),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)

# Add file handler
file_handler = logging.handlers.RotatingFileHandler(
    config.LOG_FILE,
    maxBytes=10485760,  # 10MB
    backupCount=10
)
file_handler.setFormatter(logging.Formatter(
    '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
))
logger.addHandler(file_handler)

# Initialize database backend
db = get_database_backend(config.DATABASE_URL)
db.init_db()

# Initialize storage backend
storage = get_storage_backend(config)

# Initialize blockchain
bc = Blockchain(db_backend=db, storage_backend=storage)

logger.info("=" * 80)
logger.info("Evidence Blockchain System Started")
logger.info(f"Environment: {os.getenv('FLASK_ENV', 'development')}")
logger.info(f"Storage Type: {config.STORAGE_TYPE}")
logger.info(f"Database: {config.DATABASE_URL}")
logger.info("=" * 80)


# ============================================================================
# AUTHENTICATION ROUTES
# ============================================================================

@app.route('/login', methods=['GET', 'POST'])
def login():
    """User login route"""
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        
        if not username or not password:
            logger.warning("Login attempt with missing credentials")
            return render_template('login.html', error='Username and password required'), 400
        
        user = authenticate_user(db, username, password)
        if user:
            session.permanent = True
            session['user'] = username
            session['role'] = user['role']
            session['name'] = user['name']
            session['email'] = user['email']
            
            bc.log_activity(username, user['role'], 'LOGIN', f'Logged in from {request.remote_addr}')
            logger.info(f"User logged in: {username} ({user['role']})")
            return redirect(url_for('dashboard'))
        
        logger.warning(f"Failed login attempt: {username}")
        return render_template('login.html', error='Invalid credentials'), 401
    
    return render_template('login.html')


@app.route('/logout')
def logout():
    """User logout route"""
    user = session.get('user')
    role = session.get('role')
    if user:
        bc.log_activity(user, role, 'LOGOUT', f'Logged out from {request.remote_addr}')
        logger.info(f"User logged out: {user}")
    session.clear()
    return redirect(url_for('login'))


# ============================================================================
# MAIN APPLICATION ROUTES
# ============================================================================

@app.route('/')
@login_required
def index():
    """Home/upload page"""
    user = session['user']
    role = session['role']
    
    if request.method == 'POST':
        # Validate input
        file_obj = request.files.get('file')
        case_id = request.form.get('case', '').strip()
        officer = request.form.get('officer', '').strip()
        description = request.form.get('desc', '').strip()
        
        if not file_obj or file_obj.filename == '':
            logger.warning(f"Upload attempt by {user} with no file")
            return render_template('index.html', 
                                 message='error: No file provided',
                                 user=user, role=role), 400
        
        if not case_id or not officer:
            return render_template('index.html',
                                 message='error: Case ID and Officer required',
                                 user=user, role=role), 400
        
        if file_obj.content_length > config.MAX_CONTENT_LENGTH:
            return render_template('index.html',
                                 message='error: File too large',
                                 user=user, role=role), 413
        
        # Validate file extension
        ext = Path(file_obj.filename).suffix.lstrip('.').lower()
        if ext not in config.ALLOWED_EXTENSIONS:
            logger.warning(f"Upload attempt with disallowed extension: {ext}")
            return render_template('index.html',
                                 message=f'error: File type .{ext} not allowed',
                                 user=user, role=role), 400
        
        try:
            # Create temporary file
            tmp_dir = os.path.join('data', 'tmp_upload')
            os.makedirs(tmp_dir, exist_ok=True)
            tmp_path = os.path.join(tmp_dir, file_obj.filename)
            file_obj.save(tmp_path)
            
            # Add to blockchain
            metadata = {
                "case_id": case_id,
                "officer": officer,
                "description": description,
                "original_filename": file_obj.filename,
                "submitted_by": user,
                "uploaded_at": datetime.utcnow().isoformat()
            }
            
            block, storage_path = bc.add_evidence(tmp_path, metadata)
            bc.log_activity(user, role, 'UPLOAD_EVIDENCE',
                          f'Uploaded {file_obj.filename} for case {case_id}')
            
            logger.info(f"Evidence uploaded by {user}: {case_id}")
            return redirect(url_for('chain_view'))
        
        except Exception as e:
            bc.log_activity(user, role, 'UPLOAD_FAILED', f'Upload error: {str(e)}')
            logger.error(f"Upload failed: {str(e)}", exc_info=True)
            return render_template('index.html',
                                 message=f'error: {str(e)}',
                                 user=user, role=role), 500
    
    return render_template('index.html', user=user, role=role)


@app.route('/dashboard')
@login_required
def dashboard():
    """Dashboard view"""
    user = session['user']
    role = session['role']
    name = session['name']
    
    chain_length = len(bc.get_chain())
    activity_log = bc.get_activity_log(10)
    
    bc.log_activity(user, role, 'VIEW_DASHBOARD', 'Accessed dashboard')
    
    return render_template('dashboard.html',
                         user=user,
                         role=role,
                         name=name,
                         chain_length=chain_length,
                         activity_log=activity_log)


@app.route('/chain')
@login_required
def chain_view():
    """View blockchain"""
    user = session['user']
    role = session['role']
    
    chain = bc.get_chain()
    
    # Convert to objects for template
    class BlockObj: pass
    items = []
    for b in chain:
        obj = BlockObj()
        obj.__dict__.update(b)
        items.append(obj)
    
    bc.log_activity(user, role, 'VIEW_CHAIN', f'Viewed blockchain with {len(chain)} blocks')
    
    return render_template('chain.html', chain=items, user=user, role=role)


@app.route('/evidence/<int:index>')
@login_required
def evidence_download(index):
    """Download evidence file with integrity verification"""
    user = session['user']
    role = session['role']
    
    block = bc.get_block(index)
    if not block:
        logger.warning(f"Evidence download attempted for non-existent block {index}")
        return 'Block not found', 404
    
    # Genesis block has no evidence
    if block['evidence_hash'] == '0':
        return 'Genesis block has no evidence attached', 200
    
    try:
        # Get storage path from metadata
        storage_path = block.get('metadata', {}).get('storage_path')
        if not storage_path:
            logger.error(f"Missing storage path for block {index}")
            bc.log_activity(user, role, 'DOWNLOAD_FAILED',
                          f'Block {index}: Missing storage path')
            return 'Evidence metadata corrupted', 500
        
        # Verify integrity before download
        file_stream = storage.get_file_stream(storage_path)
        file_content = file_stream.read()
        actual_hash = hashlib.sha256(file_content).hexdigest()
        
        if actual_hash != block['evidence_hash']:
            logger.critical(f"TAMPER ALERT: Block {index} evidence hash mismatch!")
            bc.log_activity(user, role, 'TAMPER_ALERT',
                          f'Block {index}: Evidence tampering detected!')
            return 'CRITICAL: Evidence integrity verification failed - file may have been tampered!', 403
        
        # Integrity verified - log and return
        case_id = block.get('metadata', {}).get('case_id', 'N/A')
        bc.log_activity(user, role, 'DOWNLOAD_EVIDENCE',
                       f'Downloaded block {index} (case {case_id}) - integrity verified')
        logger.info(f"Evidence downloaded by {user}: block {index}")
        
        return send_file(
            BytesIO(file_content),
            as_attachment=True,
            download_name=block['metadata']['original_filename']
        )
    
    except Exception as e:
        logger.error(f"Evidence download error: {str(e)}", exc_info=True)
        bc.log_activity(user, role, 'DOWNLOAD_ERROR', str(e))
        return f'Error: {str(e)}', 500


@app.route('/activity')
@login_required
def activity_log():
    """View activity log"""
    user = session['user']
    role = session['role']
    
    activity = bc.get_activity_log(100)
    bc.log_activity(user, role, 'VIEW_ACTIVITY', 'Viewed activity log')
    
    return render_template('activity.html', activity=activity, user=user, role=role)


@app.route('/case/<case_id>')
@login_required
def case_view(case_id):
    """View specific case evidence and activity"""
    user = session['user']
    role = session['role']
    
    # Validate case_id (basic sanitization)
    if not case_id or len(case_id) > 100:
        return 'Invalid case ID', 400
    
    blocks = bc.find_by_case(case_id)
    activity = bc.get_activity_by_case(case_id)
    
    bc.log_activity(user, role, 'VIEW_CASE', f'Viewed case {case_id}')
    
    return render_template('case_view.html',
                         case_id=case_id,
                         blocks=blocks,
                         activity=activity,
                         user=user,
                         role=role)


# ============================================================================
# ADMIN ROUTES
# ============================================================================

@app.route('/admin')
@admin_required
def admin_panel():
    """Admin panel - blockchain status and management"""
    user = session['user']
    name = session['name']
    
    chain = bc.get_chain()
    activity = bc.get_activity_log(50)
    
    # Get all users
    users_data = []
    for username, user_info in db._read_json(db.users_file).items():
        users_data.append({
            'username': username,
            'name': user_info['name'],
            'role': user_info['role'],
            'email': user_info['email']
        })
    
    # Verify chain integrity
    chain_valid, chain_msg = bc.verify_chain()
    
    bc.log_activity(user, 'admin', 'VIEW_ADMIN', 'Accessed admin panel')
    
    return render_template('admin.html',
                         user=user,
                         name=name,
                         chain_length=len(chain),
                         evidence_count=len(chain) - 1,
                         activity=activity,
                         users=users_data,
                         chain_valid=chain_valid,
                         chain_message=chain_msg)


@app.route('/admin/verify', methods=['POST'])
@admin_required
def verify_blockchain():
    """API endpoint to verify blockchain integrity"""
    try:
        is_valid, message = bc.verify_chain()
        logger.info(f"Blockchain verification: {message}")
        return jsonify({
            'valid': is_valid,
            'message': message,
            'chain_length': len(bc.get_chain())
        })
    except Exception as e:
        logger.error(f"Verification error: {str(e)}")
        return jsonify({'error': str(e)}), 500


@app.route('/simulation')
@login_required
def simulation():
    """Simulation interface"""
    user = session['user']
    role = session['role']
    
    if role != 'admin':
        return redirect(url_for('dashboard'))
    
    return render_template('simulation.html', user=user, role=role)


@app.route('/simulation/run', methods=['POST'])
@admin_required
def run_simulation():
    """Run simulation - add multiple test evidence items"""
    user = session['user']
    role = session['role']
    sim_type = request.form.get('sim_type', 'basic')
    
    test_cases = [
        'CASE-2026-001-THEFT',
        'CASE-2026-002-ASSAULT',
        'CASE-2026-003-BURGLARY',
        'CASE-2026-004-FRAUD',
        'CASE-2026-005-ARSON'
    ]
    
    officers = [
        'Officer Smith', 'Officer Johnson',
        'Officer Williams', 'Officer Brown'
    ]
    
    descriptions = [
        'Crime scene photograph',
        'Forensic evidence sample',
        'DNA extraction report',
        'Blood sample analysis',
        'Fingerprint comparison',
        'Digital evidence extraction',
        'Witness statement document',
        'Surveillance footage excerpt'
    ]
    
    num_items = 5 if sim_type == 'basic' else 15
    results = []
    
    try:
        for i in range(num_items):
            case_id = random.choice(test_cases)
            officer = random.choice(officers)
            desc = random.choice(descriptions)
            
            # Create test file
            tmp_dir = os.path.join('data', 'tmp_upload')
            os.makedirs(tmp_dir, exist_ok=True)
            filename = f'sim_evidence_{i}_{datetime.now().timestamp()}.txt'
            tmp_path = os.path.join(tmp_dir, filename)
            
            with open(tmp_path, 'w') as f:
                f.write(f"SIMULATION TEST FILE {i}\n")
                f.write(f"Case: {case_id}\n")
                f.write(f"Officer: {officer}\n")
                f.write(f"Description: {desc}\n")
                f.write(f"Generated: {datetime.utcnow().isoformat()}\n")
            
            metadata = {
                "case_id": case_id,
                "officer": officer,
                "description": desc,
                "original_filename": filename,
                "submitted_by": user,
                "simulation": True
            }
            
            try:
                block, _ = bc.add_evidence(tmp_path, metadata)
                results.append({
                    'status': 'success',
                    'case': case_id,
                    'block_index': block['index']
                })
                bc.log_activity(user, role, 'SIMULATION_UPLOAD',
                              f'Simulation: Added evidence for {case_id}')
            except Exception as e:
                results.append({
                    'status': 'failed',
                    'case': case_id,
                    'error': str(e)
                })
        
        successful = sum(1 for r in results if r['status'] == 'success')
        bc.log_activity(user, role, 'SIMULATION_RUN',
                       f'Simulation complete: {successful}/{num_items} successful')
        logger.info(f"Simulation run completed: {successful}/{num_items} items")
        
        return render_template('simulation_results.html',
                             results=results,
                             total=len(results),
                             successful=successful,
                             user=user,
                             role=role)
    
    except Exception as e:
        logger.error(f"Simulation error: {str(e)}", exc_info=True)
        bc.log_activity(user, role, 'SIMULATION_ERROR', str(e))
        return render_template('simulation_results.html',
                             results=[],
                             total=0,
                             successful=0,
                             error=str(e),
                             user=user,
                             role=role), 500


# ============================================================================
# ERROR HANDLERS
# ============================================================================

@app.errorhandler(404)
def not_found(e):
    """404 error handler"""
    return render_template('error.html',
                         error_code=404,
                         error_message='Page not found'), 404


@app.errorhandler(500)
def server_error(e):
    """500 error handler"""
    logger.error(f"Server error: {str(e)}", exc_info=True)
    return render_template('error.html',
                         error_code=500,
                         error_message='Internal server error'), 500


# ============================================================================
# HEALTH CHECK (for monitoring)
# ============================================================================

@app.route('/health')
def health_check():
    """Health check endpoint for monitoring"""
    try:
        chain = bc.get_chain()
        return jsonify({
            'status': 'healthy',
            'chain_length': len(chain),
            'timestamp': datetime.utcnow().isoformat()
        })
    except Exception as e:
        logger.error(f"Health check failed: {str(e)}")
        return jsonify({'status': 'unhealthy', 'error': str(e)}), 500


# ============================================================================
# APPLICATION ENTRY POINT
# ============================================================================

if __name__ == '__main__':
    # Use production server in production
    debug = config.DEBUG and os.getenv('FLASK_ENV', 'development') == 'development'
    app.run(
        host='0.0.0.0',
        port=int(os.getenv('PORT', 5000)),
        debug=debug
    )
