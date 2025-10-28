from flask import Flask, request, send_file, render_template, jsonify
from docxtpl import DocxTemplate
from io import BytesIO

app = Flask(__name__)

# Utility function for date formatting (DD/MM/YY)
def format_date(date_str):
    if not date_str:
        return '---'
    try:
        # Assuming input format is YYYY-MM-DD
        parts = date_str.split('-')
        return f"{parts[2]}/{parts[1]}/{parts[0][2:]}"
    except:
        return '---'

@app.route('/', methods=['GET'])
def index():
    # Renders index.html from the 'templates' folder
    return render_template('index.html')


@app.route('/generate-word', methods=['POST'])
def generate_word_file():
    # 1. Get data from the client (JSON payload)
    data = request.json
    
    if not data:
        return jsonify({"error": "No data received"}), 400

    # 2. Prepare the context (Docxtpl template tags ke liye data)
    # Formatted Dates are prepared in client-side for the template, use raw for filename
    context = data
    
    # Add a date field suitable for filename (DDMMYY)
    declaration_date_formatted = format_date(data.get('Declaration_Date_Raw')).replace('/', '')

    # 3. Load the template and render
    try:
        # Load your template file
        doc = DocxTemplate("template.docx")
    except Exception as e:
        # Check if template.docx is missing or corrupt
        return jsonify({"error": f"❌ Template file 'template.docx' not found or corrupt in the root folder: {e}"}), 500

    try:
        doc.render(context)
    except Exception as e:
        # Check for errors in Jinja2 tags (e.g., if loop syntax is wrong)
        return jsonify({"error": f"❌ Template rendering failed (Jinja2 syntax error). Check tags like {{...}} and {{% for ... %}} in template.docx: {e}"}), 500
        
    # 4. Save the document to a buffer and send it
    file_stream = BytesIO()
    doc.save(file_stream)
    file_stream.seek(0)
    
    # Create a dynamic filename
    file_name = f"DECLARATION_{data.get('BL_Number', 'NODATE')}_{declaration_date_formatted}.docx"
    
    return send_file(
        file_stream,
        mimetype='application/vnd.openxmlformats-officedocument.wordprocessingml.document',
        as_attachment=True,
        download_name=file_name
    )

if __name__ == '__main__':
    # Isko sirf development ke liye rakha gaya hai
    # Server ko `py -m flask --app app run` se hi chalaana hai
    pass