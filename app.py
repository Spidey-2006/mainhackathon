from flask import Flask, render_template, request, redirect, url_for
from pymongo import MongoClient
from bson.objectid import ObjectId

app = Flask(__name__)

# Connect to MongoDB Atlas or local MongoDB
client = MongoClient("mongodb+srv://Sanjay:Spidey123@sanjay.fo3ojnp.mongodb.net/")  # Replace with your connection string
db = client.qa_forum

# Home page - list all questions
@app.route('/')
def home():
    questions = list(db.questions.find().sort('upvotes', -1))
    return render_template('home.html', questions=questions)

# Ask question page
@app.route('/ask', methods=['GET', 'POST'])
def ask():
    if request.method == 'POST':
        title = request.form.get('title')
        content = request.form.get('content')
        user = request.form.get('user') or "Anonymous"
        if title and content:
            question = {
                "title": title,
                "content": content,
                "user": user,
                "upvotes": 0,
                "answers": [],
                "best_answer": None
            }
            db.questions.insert_one(question)
            return redirect(url_for('home'))
    return render_template('ask.html')

# View question and answers
@app.route('/question/<question_id>', methods=['GET', 'POST'])
def question_page(question_id):
    question = db.questions.find_one({"_id": ObjectId(question_id)})
    if not question:
        return "Question not found", 404

    if request.method == 'POST':
        # Post new answer
        answer_content = request.form.get('answer')
        user = request.form.get('user') or "Anonymous"
        if answer_content:
            answer = {
                "_id": ObjectId(),
                "content": answer_content,
                "user": user,
                "upvotes": 0
            }
            db.questions.update_one(
                {"_id": ObjectId(question_id)},
                {"$push": {"answers": answer}}
            )
            return redirect(url_for('question_page', question_id=question_id))

    return render_template('question.html', question=question)

# Upvote question
@app.route('/upvote/question/<question_id>')
def upvote_question(question_id):
    db.questions.update_one({"_id": ObjectId(question_id)}, {"$inc": {"upvotes": 1}})
    return redirect(url_for('question_page', question_id=question_id))

# Upvote answer
@app.route('/upvote/answer/<question_id>/<answer_id>')
def upvote_answer(question_id, answer_id):
    question = db.questions.find_one({"_id": ObjectId(question_id)})
    if not question:
        return "Question not found", 404

    for answer in question['answers']:
        if str(answer['_id']) == answer_id:
            answer['upvotes'] += 1
            break

    db.questions.update_one({"_id": ObjectId(question_id)}, {"$set": {"answers": question['answers']}})
    return redirect(url_for('question_page', question_id=question_id))

# Mark best answer
@app.route('/best_answer/<question_id>/<answer_id>')
def best_answer(question_id, answer_id):
    db.questions.update_one({"_id": ObjectId(question_id)}, {"$set": {"best_answer": ObjectId(answer_id)}})
    return redirect(url_for('question_page', question_id=question_id))

if __name__ == '__main__':
    app.run(debug=True)
