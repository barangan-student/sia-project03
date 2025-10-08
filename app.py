from flask import Flask, render_template, request
import sqlite3
import re

app = Flask(__name__)

@app.template_filter('highlight')
def highlight(text, query):
    if query:
        text = re.sub(f'({re.escape(query)})', r'<span class="highlight">\1</span>', text, flags=re.IGNORECASE)
    return text

def search_database(db_name, table_name, column_name, query):
    conn = sqlite3.connect(db_name)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    # Construct the query dynamically. Be careful with SQL injection if table/column names were from user input.
    # In this case, they are hardcoded, so it is safe.
    sql_query = f"SELECT * FROM {table_name} WHERE {column_name} MATCH ?"
    
    search_term = query
    if db_name == 'kjv.db':
        search_term = query + '*'

    c.execute(sql_query, (search_term,))
    results = c.fetchall()
    conn.close()
    return results

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/search')
def search():
    query = request.args.get('q')
    egw_results = []
    kjv_results = []
    if query:
        egw_results = search_database('egw.db', 'Barangan_egw', 'paragraph_text', query)
        kjv_results = search_database('kjv.db', 'Barangan_kjv', 'verse_text', query)

    return render_template('results.html', query=query, egw_results=egw_results, kjv_results=kjv_results)

if __name__ == '__main__':
    app.run(debug=True)