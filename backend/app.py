from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
import os
import tempfile
import atexit
import warnings
import librosa
import numpy as np
from werkzeug.utils import secure_filename
from cue_point_generator import CuePointGenerator
from export_handler import ExportHandler
import json

# Suppress pkg_resources deprecation warnings from librosa dependencies
warnings.filterwarnings('ignore', category=UserWarning, message='.*pkg_resources.*')

app = Flask(__name__)
CORS(app)

# Configuration - using temporary directory for processing
TEMP_DIR = tempfile.mkdtemp(prefix='dj_assistant_')
ALLOWED_EXTENSIONS = {'mp3', 'wav', 'flac', 'm4a', 'aac', 'ogg'}

app.config['MAX_CONTENT_LENGTH'] = 500 * 1024 * 1024  # 500MB max file size

# Cleanup function to remove temp directory on exit
def cleanup_temp_dir():
    """Remove temporary directory on application exit"""
    import shutil
    try:
        if os.path.exists(TEMP_DIR):
            shutil.rmtree(TEMP_DIR)
    except Exception:
        pass  # Ignore errors during cleanup

atexit.register(cleanup_temp_dir)

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/', methods=['GET'])
def root():
    return jsonify({
        'message': 'DJ Assistant API',
        'version': '1.0.0',
        'endpoints': {
            'health': '/api/health',
            'analyze': '/api/analyze',
            'analyze_batch': '/api/analyze/batch',
            'export': '/api/export'
        }
    })

@app.route('/health', methods=['GET'])
def health_check_short():
    """Short health check endpoint"""
    return jsonify({'status': 'healthy'})

@app.route('/api/health', methods=['GET'])
def health_check():
    return jsonify({'status': 'healthy'})

@app.route('/api/analyze', methods=['POST'])
def analyze_track():
    """Analyze a single track and generate cue points - no storage, returns data immediately"""
    if 'file' not in request.files:
        return jsonify({'error': 'No file provided'}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400
    
    if not allowed_file(file.filename):
        return jsonify({'error': 'File type not allowed'}), 400
    
    # Use temporary file for processing
    temp_file = None
    try:
        # Save to temporary file
        filename = secure_filename(file.filename)
        file_extension = os.path.splitext(filename)[1]
        temp_file = tempfile.NamedTemporaryFile(
            dir=TEMP_DIR,
            suffix=file_extension,
            delete=False
        )
        file.save(temp_file.name)
        temp_file.close()
        
        # Generate cue points
        generator = CuePointGenerator()
        cue_points = generator.generate_cue_points(temp_file.name)
        
        # Get track metadata
        y, sr = librosa.load(temp_file.name)
        duration = librosa.get_duration(y=y, sr=sr)
        
        result = {
            'filename': filename,
            'duration': duration,
            'cue_points': cue_points,
            'bpm': generator.tempo if hasattr(generator, 'tempo') else None
        }
        
        # Clean up temporary file
        if os.path.exists(temp_file.name):
            os.unlink(temp_file.name)
        
        return jsonify(result)
    
    except Exception as e:
        # Clean up on error too
        if temp_file and os.path.exists(temp_file.name):
            try:
                os.unlink(temp_file.name)
            except:
                pass
        return jsonify({'error': str(e)}), 500

@app.route('/api/analyze/batch', methods=['POST'])
def analyze_batch():
    """Analyze multiple tracks and generate cue points - no storage, returns data immediately"""
    if 'files' not in request.files:
        return jsonify({'error': 'No files provided'}), 400
    
    files = request.files.getlist('files')
    if len(files) == 0:
        return jsonify({'error': 'No files selected'}), 400
    
    results = []
    errors = []
    temp_files = []  # Track temp files for cleanup
    
    generator = CuePointGenerator()
    
    try:
        for file in files:
            temp_file = None
            if file.filename == '' or not allowed_file(file.filename):
                errors.append({'filename': file.filename, 'error': 'Invalid file'})
                continue
            
            try:
                filename = secure_filename(file.filename)
                file_extension = os.path.splitext(filename)[1]
                
                # Save to temporary file
                temp_file = tempfile.NamedTemporaryFile(
                    dir=TEMP_DIR,
                    suffix=file_extension,
                    delete=False
                )
                file.save(temp_file.name)
                temp_file.close()
                temp_files.append(temp_file.name)
                
                # Generate cue points
                cue_points = generator.generate_cue_points(temp_file.name)
                y, sr = librosa.load(temp_file.name)
                duration = librosa.get_duration(y=y, sr=sr)
                
                results.append({
                    'filename': filename,
                    'duration': duration,
                    'cue_points': cue_points,
                    'bpm': generator.tempo if hasattr(generator, 'tempo') else None
                })
            
            except Exception as e:
                errors.append({'filename': file.filename, 'error': str(e)})
                if temp_file and os.path.exists(temp_file.name):
                    temp_files.append(temp_file.name)
    
    finally:
        # Clean up all temporary files
        for temp_path in temp_files:
            try:
                if os.path.exists(temp_path):
                    os.unlink(temp_path)
            except:
                pass
    
    return jsonify({
        'results': results,
        'errors': errors,
        'total_processed': len(results),
        'total_errors': len(errors)
    })

@app.route('/api/embed', methods=['POST'])
def embed_cue_points():
    """Embed cue points directly into an MP3 file and return it for download"""
    if 'file' not in request.files:
        return jsonify({'error': 'No file provided'}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400
    
    if not allowed_file(file.filename):
        return jsonify({'error': 'File type not allowed. Only MP3 files supported for embedding.'}), 400
    
    # Get cue points from form data or JSON
    cue_points_json = request.form.get('cue_points')
    if not cue_points_json:
        return jsonify({'error': 'No cue points provided'}), 400
    
    try:
        import json
        cue_points = json.loads(cue_points_json)
    except json.JSONDecodeError:
        return jsonify({'error': 'Invalid cue points JSON'}), 400
    
    temp_file = None
    embedded_file = None
    try:
        # Save uploaded file temporarily
        filename = secure_filename(file.filename)
        file_extension = os.path.splitext(filename)[1]
        
        # Only allow MP3 for embedding
        if file_extension.lower() != '.mp3':
            return jsonify({'error': 'Only MP3 files can have embedded cue points'}), 400
        
        temp_file = tempfile.NamedTemporaryFile(
            dir=TEMP_DIR,
            suffix=file_extension,
            delete=False
        )
        file.save(temp_file.name)
        temp_file.close()
        
        # Embed cue points
        export_handler = ExportHandler()
        embedded_file = export_handler.embed_cue_points_in_mp3(
            temp_file.name,
            cue_points,
            TEMP_DIR
        )
        
        # Determine download filename
        base_filename = os.path.splitext(filename)[0]
        download_filename = f"{base_filename}_with_cues.mp3"
        
        # Send file and schedule cleanup after download
        response = send_file(
            embedded_file,
            as_attachment=True,
            download_name=download_filename,
            mimetype='audio/mpeg'
        )
        
        # Schedule cleanup after file is sent
        def remove_files():
            try:
                if temp_file and os.path.exists(temp_file.name):
                    os.unlink(temp_file.name)
                if embedded_file and os.path.exists(embedded_file):
                    os.unlink(embedded_file)
            except:
                pass
        
        response.call_on_close(remove_files)
        return response
    
    except Exception as e:
        # Clean up on error
        if temp_file and os.path.exists(temp_file.name):
            try:
                os.unlink(temp_file.name)
            except:
                pass
        if embedded_file and os.path.exists(embedded_file):
            try:
                os.unlink(embedded_file)
            except:
                pass
        return jsonify({'error': str(e)}), 500

@app.route('/api/export', methods=['POST'])
def export_cue_points():
    """Export cue points to various DJ software formats - generates file on-demand, no storage"""
    data = request.json
    
    if 'cue_points' not in data or 'filename' not in data:
        return jsonify({'error': 'Missing required data'}), 400
    
    file_path = None
    try:
        export_handler = ExportHandler()
        format_type = data.get('format', 'cue')  # cue, serato, rekordbox
        
        # Generate export file in temp directory
        if format_type == 'serato':
            file_path = export_handler.export_to_serato(
                data['filename'],
                data['cue_points'],
                TEMP_DIR
            )
        elif format_type == 'rekordbox':
            file_path = export_handler.export_to_rekordbox(
                data['filename'],
                data['cue_points'],
                TEMP_DIR
            )
        else:  # CUE file
            file_path = export_handler.export_to_cue(
                data['filename'],
                data['cue_points'],
                TEMP_DIR
            )
        
        # Determine download filename
        base_filename = os.path.splitext(data['filename'])[0]
        extensions = {'cue': 'cue', 'serato': 'csv', 'rekordbox': 'xml'}
        file_extension = extensions.get(format_type, 'txt')
        download_filename = f"{base_filename}_cues.{file_extension}"
        
        # Send file and schedule cleanup after download
        response = send_file(
            file_path,
            as_attachment=True,
            download_name=download_filename
        )
        
        # Schedule cleanup after file is sent
        def remove_file():
            try:
                if file_path and os.path.exists(file_path):
                    os.unlink(file_path)
            except:
                pass
        
        response.call_on_close(remove_file)
        return response
    
    except Exception as e:
        # Clean up on error
        if file_path and os.path.exists(file_path):
            try:
                os.unlink(file_path)
            except:
                pass
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, port=5001)

