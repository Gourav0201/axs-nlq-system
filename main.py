from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
from pipeline import run_query
import uvicorn

app = FastAPI(title="AXS Natural Language Query System")

class QuestionRequest(BaseModel):
    question: str

@app.post("/ask")
async def ask_question(request: QuestionRequest):
    try:
        result = run_query(request.question)
        return result
    except Exception as e:
        return {
            "question": request.question,
            "answer": f"Error processing your question: {str(e)}",
            "intermediate_steps": {}
        }

@app.get("/", response_class=HTMLResponse)
async def home():
    return """
<!DOCTYPE html>
<html>
<head>
    <title>AXS Query System</title>
    <style>
        body { font-family: Arial; max-width: 800px; margin: 50px auto; padding: 20px; }
        h1 { color: #333; }
        textarea { width: 100%; height: 80px; padding: 10px; font-size: 16px; }
        button { background: #007bff; color: white; padding: 10px 30px; border: none; cursor: pointer; font-size: 16px; margin-top: 10px; }
        button:hover { background: #0056b3; }
        #answer { margin-top: 20px; padding: 15px; background: #f0f8ff; border-radius: 5px; }
        #sql { margin-top: 10px; padding: 15px; background: #f5f5f5; border-radius: 5px; font-family: monospace; }
        .label { font-weight: bold; color: #555; margin-top: 15px; }
    </style>
</head>
<body>
    <h1>🔍 AXS Natural Language Query System</h1>
    <p>Ask questions about customers, employees, sales, and projects in plain English.</p>
    
    <textarea id="question" placeholder="Example: What were total sales in 2023? How many customers are from Mumbai?"></textarea>
    <br>
    <button onclick="askQuestion()">Ask Question</button>
    
    <div id="loading" style="display:none; margin-top:10px;">Processing...</div>
    
    <div id="result" style="display:none;">
        <div class="label">Answer:</div>
        <div id="answer"></div>
        <div class="label">SQL Query Used:</div>
        <div id="sql"></div>
    </div>

    <script>
        async function askQuestion() {
            const question = document.getElementById('question').value;
            if (!question) return alert('Please enter a question');
            
            document.getElementById('loading').style.display = 'block';
            document.getElementById('result').style.display = 'none';
            
            const response = await fetch('/ask', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({question: question})
            });
            
            const data = await response.json();
            
            document.getElementById('loading').style.display = 'none';
            document.getElementById('result').style.display = 'block';
            document.getElementById('answer').innerText = data.answer;
            document.getElementById('sql').innerText = data.intermediate_steps?.sql_query || 'N/A';
        }
    </script>
</body>
</html>
"""

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)