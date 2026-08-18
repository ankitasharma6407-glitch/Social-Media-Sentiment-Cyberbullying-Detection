import os
from flask import Flask, render_template, request, send_file, session, redirect, url_for
from pdf_extractor import extract_text_from_pdf
from youtube_fetch import fetch_youtube_comments
from database import init_db, save_analysis, get_all_analyses, get_analysis_by_id, delete_analysis
from auth import init_auth_db, register_user, login_user, get_user_by_id, delete_user, update_user
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib import colors
import csv
import io
from datetime import datetime
import json

from model import predict, get_toxic_words

app = Flask(__name__)
app.secret_key = 'social_media_analyzer_secret_key_2025'

# Initialize databases
init_db()
init_auth_db()

# Context processor to make user info available to all templates
@app.context_processor
def inject_user():
    return {
        'current_user': {
            'id': session.get('user_id'),
            'username': session.get('username'),
            'email': session.get('email'),
            'is_logged_in': session.get('user_id') is not None
        }
    }

# ==== AUTHENTICATION ROUTES ====

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        email = request.form.get('email')
        username = request.form.get('username')
        password = request.form.get('password')
        
        if len(password) < 6:
            return render_template('register.html', error='Password must be at least 6 characters')
        
        success, message = register_user(email, username, password)
        if success:
            return redirect(url_for('login'))
        else:
            return render_template('register.html', error=message)
    
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        
        success, user_data = login_user(email, password)
        if success:
            session['user_id'] = user_data['id']
            session['username'] = user_data['username']
            session['email'] = user_data['email']
            return redirect(url_for('home'))
        else:
            return render_template('login.html', error=user_data)
    
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('home'))

@app.route('/profile')
def profile():
    if not session.get('user_id'):
        return redirect(url_for('login'))
    
    user = get_user_by_id(session.get('user_id'))
    if not user:
        session.clear()
        return redirect(url_for('login'))
    
    return render_template('profile.html', user=user)

@app.route('/profile/update', methods=['POST'])
def profile_update():
    if not session.get('user_id'):
        return redirect(url_for('login'))
    
    username = request.form.get('username')
    password = request.form.get('password')
    
    if not username:
        return render_template('profile.html', user=get_user_by_id(session.get('user_id')), error='Username is required')
    
    success, message = update_user(session.get('user_id'), username=username, password=password)
    
    if success:
        session['username'] = username
        user = get_user_by_id(session.get('user_id'))
        return render_template('profile.html', user=user, success='Profile updated successfully!')
    else:
        return render_template('profile.html', user=get_user_by_id(session.get('user_id')), error=message)

@app.route('/profile/delete', methods=['POST'])
def profile_delete():
    if not session.get('user_id'):
        return redirect(url_for('login'))
    
    success, message = delete_user(session.get('user_id'))
    if success:
        session.clear()
        return redirect(url_for('home'))
    else:
        return render_template('profile.html', user=get_user_by_id(session.get('user_id')), error=message)

# ==== MAIN ROUTES ====
@app.route('/')
def home():
    return render_template('index.html')

# Text analysis
@app.route('/analyze', methods=['POST'])
def analyze():
    text = request.form.get('text')

    sentiment, bullying, s_prob, b_prob = predict(text)
    toxic = get_toxic_words(text)
    
    # Store in session for export
    session['analysis_type'] = 'text'
    session['analysis_data'] = {
        'text': text,
        'sentiment': sentiment,
        'bullying': bullying,
        's_prob': round(s_prob*100, 2),
        'b_prob': round(b_prob*100, 2),
        'toxic': toxic,
        'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    }
    
    # Chart data for confidence scores
    chart_data = {
        'sentiment_confidence': round(s_prob*100, 2),
        'bullying_confidence': round(b_prob*100, 2)
    }
    
    # Save to database (with user_id if logged in)
    user_id = session.get('user_id')
    save_analysis('text', session['analysis_data'], user_id)

    return render_template('result.html',
                           text=text,
                           sentiment=sentiment,
                           bullying=bullying,
                           s_prob=round(s_prob*100,2),
                           b_prob=round(b_prob*100,2),
                           toxic=toxic,
                           analysis_type='text',
                           chart_data=chart_data)

# PDF upload
@app.route('/upload', methods=['POST'])
def upload():
    file = request.files['file']
    text = extract_text_from_pdf(file)

    sentiment, bullying, s_prob, b_prob = predict(text)
    toxic = get_toxic_words(text)
    
    # Store in session for export
    session['analysis_type'] = 'pdf'
    session['analysis_data'] = {
        'text': text,
        'filename': file.filename,
        'sentiment': sentiment,
        'bullying': bullying,
        's_prob': round(s_prob*100, 2),
        'b_prob': round(b_prob*100, 2),
        'toxic': toxic,
        'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    }
    
    # Chart data for confidence scores
    chart_data = {
        'sentiment_confidence': round(s_prob*100, 2),
        'bullying_confidence': round(b_prob*100, 2)
    }
    
    # Save to database (with user_id if logged in)
    user_id = session.get('user_id')
    save_analysis('pdf', session['analysis_data'], user_id)

    return render_template('result.html',
                           text=text,
                           sentiment=sentiment,
                           bullying=bullying,
                           s_prob=round(s_prob*100,2),
                           b_prob=round(b_prob*100,2),
                           toxic=toxic,
                           analysis_type='pdf',
                           chart_data=chart_data)

#youtube fetch
@app.route('/youtube', methods=['POST'])
def youtube():
    url = request.form.get('url')
    comments = fetch_youtube_comments(url)

    results = []
    sentiment_dist = {'positive': 0, 'negative': 0, 'neutral': 0}
    bullying_dist = {'yes': 0, 'no': 0}

    for comment in comments:
        sentiment, bullying, _, _ = predict(comment)
        results.append((comment, sentiment, bullying))
        
        # Track distribution
        sentiment_lower = sentiment.lower()
        if sentiment_lower in sentiment_dist:
            sentiment_dist[sentiment_lower] += 1
        
        bullying_lower = bullying.lower()
        if bullying_lower in bullying_dist:
            bullying_dist[bullying_lower] += 1

    # Store in session for export
    session['analysis_type'] = 'youtube'
    session['analysis_data'] = {
        'url': url,
        'comments': results,
        'sentiment_dist': sentiment_dist,
        'bullying_dist': bullying_dist,
        'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    }
    
    # Save to database (with user_id if logged in)
    user_id = session.get('user_id')
    save_analysis('youtube', session['analysis_data'], user_id)

    # 🔥 IMPORTANT: Always send results
    return render_template('result.html', 
                           posts=results if results else [("No data", "N/A", "N/A")], 
                           analysis_type='youtube',
                           sentiment_dist=sentiment_dist,
                           bullying_dist=bullying_dist,
                           total_comments=len(results))

# History page
@app.route('/history')
def history():
    user_id = session.get('user_id')
    
    # Require login to view history
    if not user_id:
        return redirect(url_for('login'))
    
    analyses = get_all_analyses(user_id)
    return render_template('history.html', analyses=analyses, is_logged_in=True)

# View specific analysis
@app.route('/analysis/<int:analysis_id>')
def view_analysis(analysis_id):
    user_id = session.get('user_id')
    
    # Require login to view analysis details
    if not user_id:
        return redirect(url_for('login'))
    
    analysis = get_analysis_by_id(analysis_id)
    if not analysis:
        return "Analysis not found", 404
    return render_template('analysis_detail.html', analysis=analysis)

# Delete analysis
@app.route('/delete/<int:analysis_id>')
def delete_analysis_route(analysis_id):
    user_id = session.get('user_id')
    
    # Require login to delete analysis
    if not user_id:
        return redirect(url_for('login'))
    
    delete_analysis(analysis_id, user_id)
    analyses = get_all_analyses(user_id)
    return render_template('history.html', analyses=analyses, is_logged_in=True)

# Export to PDF
@app.route('/export/pdf')
def export_pdf():
    if 'analysis_data' not in session:
        return "No data to export", 400
    
    data = session['analysis_data']
    analysis_type = session.get('analysis_type', 'unknown')
    
    # Create PDF in memory
    pdf_buffer = io.BytesIO()
    doc = SimpleDocTemplate(pdf_buffer, pagesize=letter)
    elements = []
    styles = getSampleStyleSheet()
    
    # Title
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        textColor=colors.HexColor('#6200ea'),
        spaceAfter=30,
        alignment=1
    )
    elements.append(Paragraph("AI Social Media Analysis Report", title_style))
    elements.append(Spacer(1, 0.3 * 6.28))
    
    # Timestamp
    elements.append(Paragraph(f"<b>Generated:</b> {data.get('timestamp', 'N/A')}", styles['Normal']))
    elements.append(Spacer(1, 0.2 * 6.28))
    
    if analysis_type == 'text' or analysis_type == 'pdf':
        # Text content
        elements.append(Paragraph("<b>Analyzed Text:</b>", styles['Heading2']))
        elements.append(Paragraph(data.get('text', 'N/A')[:500], styles['Normal']))
        elements.append(Spacer(1, 0.2 * 6.28))
        
        # Sentiment
        elements.append(Paragraph(f"<b>Sentiment:</b> {data.get('sentiment', 'N/A')} ({data.get('s_prob', 0)}%)", styles['Normal']))
        elements.append(Spacer(1, 0.1 * 6.28))
        
        # Bullying
        elements.append(Paragraph(f"<b>Cyberbullying:</b> {data.get('bullying', 'N/A')} ({data.get('b_prob', 0)}%)", styles['Normal']))
        elements.append(Spacer(1, 0.1 * 6.28))
        
        # Toxic words
        toxic_list = ', '.join(data.get('toxic', [])) if data.get('toxic') else 'None detected'
        elements.append(Paragraph(f"<b>Toxic Words:</b> {toxic_list}", styles['Normal']))
    
    elif analysis_type == 'youtube':
        elements.append(Paragraph(f"<b>YouTube URL:</b> {data.get('url', 'N/A')}", styles['Normal']))
        elements.append(Spacer(1, 0.2 * 6.28))
        elements.append(Paragraph("<b>Comment Analysis:</b>", styles['Heading2']))
        elements.append(Spacer(1, 0.1 * 6.28))
        
        # Comments table
        table_data = [['Comment', 'Sentiment', 'Bullying']]
        for comment, sentiment, bullying in data.get('comments', []):
            table_data.append([comment[:50], sentiment, bullying])
        
        table = Table(table_data, colWidths=[300, 80, 80])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#6200ea')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        elements.append(table)
    
    doc.build(elements)
    pdf_buffer.seek(0)
    
    return send_file(
        pdf_buffer,
        mimetype='application/pdf',
        as_attachment=True,
        download_name=f'analysis_{datetime.now().strftime("%Y%m%d_%H%M%S")}.pdf'
    )

# Export to CSV
@app.route('/export/csv')
def export_csv():
    if 'analysis_data' not in session:
        return "No data to export", 400
    
    data = session['analysis_data']
    analysis_type = session.get('analysis_type', 'unknown')
    
    csv_buffer = io.StringIO()
    csv_writer = csv.writer(csv_buffer)
    
    if analysis_type == 'text' or analysis_type == 'pdf':
        csv_writer.writerow(['Analysis Type', analysis_type.upper()])
        csv_writer.writerow(['Timestamp', data.get('timestamp', 'N/A')])
        csv_writer.writerow([])
        csv_writer.writerow(['Analyzed Text', data.get('text', 'N/A')])
        csv_writer.writerow(['Sentiment', data.get('sentiment', 'N/A')])
        csv_writer.writerow(['Sentiment Confidence', f"{data.get('s_prob', 0)}%"])
        csv_writer.writerow(['Cyberbullying', data.get('bullying', 'N/A')])
        csv_writer.writerow(['Cyberbullying Confidence', f"{data.get('b_prob', 0)}%"])
        csv_writer.writerow(['Toxic Words', ', '.join(data.get('toxic', []))])
    
    elif analysis_type == 'youtube':
        csv_writer.writerow(['Analysis Type', 'YOUTUBE'])
        csv_writer.writerow(['YouTube URL', data.get('url', 'N/A')])
        csv_writer.writerow(['Timestamp', data.get('timestamp', 'N/A')])
        csv_writer.writerow([])
        csv_writer.writerow(['Comment', 'Sentiment', 'Cyberbullying'])
        
        for comment, sentiment, bullying in data.get('comments', []):
            csv_writer.writerow([comment, sentiment, bullying])
    
    csv_buffer.seek(0)
    
    return send_file(
        io.BytesIO(csv_buffer.getvalue().encode('utf-8')),
        mimetype='text/csv',
        as_attachment=True,
        download_name=f'analysis_{datetime.now().strftime("%Y%m%d_%H%M%S")}.csv'
    )

if __name__ == '__main__':
    app.run(debug=True)